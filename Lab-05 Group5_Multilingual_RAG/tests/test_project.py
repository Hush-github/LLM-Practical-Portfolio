import csv, unittest
from unittest.mock import patch, MagicMock
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import fitz
from config import ROOT, BASE_MODEL, MULTI_MODEL
from evaluate import score, summary
from ingest import Chunk,index_key
from rag_pipeline import ask,model_for,answer
from translator import to_english

class ProjectTests(unittest.TestCase):
    def test_dataset_and_pdf_evidence(self):
        with (ROOT/'evaluation/questions.csv').open(encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),90)
        self.assertEqual(len({r['id'] for r in rows}),90)
        for concept in {r['concept'] for r in rows}:
            self.assertEqual({r['language'] for r in rows if r['concept']==concept},{'en','si','ta'})
        for r in rows:
            with fitz.open(ROOT/'documents'/r['source']) as doc:
                text=' '.join(doc[int(r['page'])-1].get_text().split())
                self.assertIn(r['evidence'],text)
    def test_model_routing(self):
        self.assertEqual(model_for('baseline'),BASE_MODEL); self.assertEqual(model_for('translated'),BASE_MODEL); self.assertEqual(model_for('multilingual'),MULTI_MODEL)
        with self.assertRaises(ValueError): model_for('bad')
    def test_cache_identity(self):
        chunks=[Chunk('id','some text','a.pdf',1)]
        self.assertNotEqual(index_key(chunks,BASE_MODEL,'a'),index_key(chunks,MULTI_MODEL,'a'))
        self.assertNotEqual(index_key(chunks,BASE_MODEL,'a'),index_key(chunks,BASE_MODEL,'b'))
    def test_metrics(self):
        hits=[{'source':'x','page':1},{'source':'a','page':2}]
        self.assertEqual(score(hits,'a',2),(1,.5)); self.assertEqual(score(hits,'a',1),(0,0))
    def test_summary_missing_and_errors(self):
        s=summary([dict(method='baseline',language='en',error='',recall_at_5=1,mrr_at_5=.5,total_s=2),dict(method='baseline',language='en',error='fail')])[0]
        self.assertEqual(s['successful'],1);self.assertEqual(s['errors'],1);self.assertEqual(s['mean_correctness'],'')
    @patch('translator.generate',return_value='What is the fee?')
    def test_translation(self,g):
        self.assertEqual(to_english('test','en','model'),'test');g.assert_not_called()
        self.assertEqual(to_english('test','ta','model'),'What is the fee?');g.assert_called_once()
    @patch('rag_pipeline.generate',return_value='Answer [1]')
    @patch('rag_pipeline.embed',return_value=[[.1,.2]])
    @patch('rag_pipeline.to_english',return_value='English query')
    def test_pipeline_mocked(self,t,e,g):
        col=MagicMock();col.count.return_value=1;col.query.return_value={'ids':[['id']],'documents':[['Evidence']],'metadatas':[[{'source':'a.pdf','page':1}]],'distances':[[.1]]}
        r=ask(col,'original','si','translated','model');self.assertEqual(r['answer'],'Answer [1]');self.assertEqual(r['query_used'],'English query');self.assertEqual(r['hits'][0]['page'],1)
        self.assertIn('Sinhala',g.call_args.args[2]); self.assertIn('original',g.call_args.args[1]); e.assert_called_with(BASE_MODEL,['English query'])
    @patch('rag_pipeline.generate')
    def test_no_hits(self,g):
        self.assertIn('Not found',answer('q','en',[],'model'));g.assert_not_called()
if __name__=='__main__': unittest.main()
