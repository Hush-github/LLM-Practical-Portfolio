"""Reproducible page-level retrieval benchmark and manual answer scoring template."""
import argparse,csv,json,platform,sys,statistics
from datetime import datetime,timezone
from pathlib import Path
from config import ROOT, RESULTS, METHODS, LLM, TOP_K
from ingest import extract, read_files, collection_for
from rag_pipeline import ask, model_for
from ollama_client import models

def score(hits, source, page):
    ranks=[i for i,h in enumerate(hits,1) if h['source']==source and int(h['page'])==int(page)]
    return (int(bool(ranks)),1/ranks[0] if ranks else 0.0)

def save(path, rows, fields):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)

def summary(rows):
    output=[]
    for method in METHODS:
        for lang in ['en','si','ta','all']:
            group=[r for r in rows if r['method']==method and (lang=='all' or r['language']==lang)]
            if not group: continue
            ok=[r for r in group if not r['error']]
            scored=[r for r in ok if str(r.get('correctness','')) in {'0','0.5','1'}]
            avg=lambda key,arr: round(statistics.mean(float(r[key]) for r in arr),4) if arr else ''
            output.append(dict(method=method,language=lang,attempted=len(group),successful=len(ok),errors=len(group)-len(ok),recall_at_5=avg('recall_at_5',ok),mrr_at_5=avg('mrr_at_5',ok),mean_total_s=avg('total_s',ok),answers_scored=len(scored),mean_correctness=avg('correctness',scored),mean_faithfulness=avg('faithfulness',[r for r in ok if str(r.get('faithfulness','')) in {'0','0.5','1'}]),mean_language_quality=avg('language_quality',[r for r in ok if str(r.get('language_quality','')) in {'0','0.5','1'}])))
    return output

def main():
    p=argparse.ArgumentParser(); p.add_argument('--limit',type=int,help='Number of concepts (three languages each)'); p.add_argument('--retrieval-only',action='store_true'); p.add_argument('--llm',default=LLM); p.add_argument('--summarise',type=Path,help='Recompute summary after manual scoring'); a=p.parse_args()
    if a.summarise:
        rows=list(csv.DictReader(a.summarise.open(encoding='utf-8-sig'))); s=summary(rows)
        if s: save(a.summarise.with_name('summary_scored.csv'),s,list(s[0])); return
    items=list(csv.DictReader((ROOT/'evaluation/questions.csv').open(encoding='utf-8-sig')))
    if a.limit is not None:
        if a.limit<1: p.error('--limit must be positive')
        selected=set(list(dict.fromkeys(r['concept'] for r in items))[:a.limit]); items=[r for r in items if r['concept'] in selected]
    files=read_files(); expected={r['source'] for r in items}
    # Freeze benchmark corpus: unrelated user uploads must not change the experiment.
    files=[(n,b) for n,b in files if n in expected or n in {'Demo_Admissions.pdf','Demo_Academic.pdf','Demo_Services.pdf'}]
    if not expected.issubset({n for n,_ in files}): raise RuntimeError('Benchmark PDFs missing.')
    chunks,warnings=extract(files); installed=models()
    for r in items:
        if not any(c.source==r['source'] and c.page==int(r['page']) and r['evidence'] in c.text for c in chunks): raise RuntimeError(f'Gold evidence missing: {r["id"]}')
    run=RESULTS/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'); run.mkdir(parents=True)
    import hashlib
    manifest=dict(python=sys.version,platform=platform.platform(),models=installed,llm=a.llm,top_k=TOP_K,retrieval_only=a.retrieval_only,concepts=len(set(r['concept'] for r in items)),files={n:hashlib.sha256(b).hexdigest() for n,b in files},warnings=warnings)
    (run/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    fields=list(items[0])+['method','query_used','answer','retrieved','recall_at_5','mrr_at_5','translation_s','retrieval_s','generation_s','total_s','correctness','faithfulness','language_quality','review_notes','error']
    rows=[]
    for method in METHODS:
        try: col=collection_for(chunks,model_for(method)); problem=''
        except Exception as e: problem=str(e)
        for item in items:
            row={**item,'method':method,'error':''}
            try:
                if problem: raise RuntimeError(problem)
                result=ask(col,item['question'],item['language'],method,a.llm,a.retrieval_only)
                recall,mrr=score(result['hits'],item['source'],item['page'])
                row.update({k:v for k,v in result.items() if k!='hits'},retrieved=json.dumps(result['hits'],ensure_ascii=False),recall_at_5=recall,mrr_at_5=mrr)
            except Exception as e: row['error']=str(e)
            rows.append(row); save(run/'runs.csv',rows,fields)
            print(f'{len(rows)}/{len(items)*3} {method} {item["id"]}: {"ERROR "+row["error"] if row["error"] else "OK"}',flush=True)
        s=summary(rows); save(run/'summary.csv',s,list(s[0]))
    print('Results:',run)
if __name__=='__main__': main()
