import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from lab6 import config, local_tools, memory, rag, google_tools, agent


class ProjectTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.patch = patch.multiple(config, DB=self.root/'memory.sqlite3', WORKSPACE=self.root)
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def test_calculator(self):
        self.assertEqual(local_tools.evaluate('25 × 4'), 100)
        self.assertEqual(local_tools.evaluate('(2 + 3) * 4'), 20)
        self.assertEqual(local_tools.evaluate('-3 + 4 / 2'), -1)

    def test_calculator_rejects_code(self):
        for value in ('__import__("os")', '2**10', '5//2'):
            with self.assertRaises(ValueError):
                local_tools.evaluate(value)

    def test_calculator_zero_division(self):
        with self.assertRaises(ZeroDivisionError):
            local_tools.evaluate('1/0')

    def test_file_operations(self):
        local_tools.create_text_file('.', 'test.txt', 'Hello World')
        self.assertEqual((self.root/'test.txt').read_text(), 'Hello World')
        (self.root/'handbook.pdf').touch()
        self.assertIn('handbook.pdf', local_tools.search_files('.', '*.pdf'))
        with self.assertRaises(FileExistsError):
            local_tools.create_text_file('.', 'test.txt', 'Other')

    def test_path_traversal(self):
        with self.assertRaises(ValueError):
            local_tools.safe_path('..')

    def test_memory(self):
        memory.remember('one', 'My name is Alex.')
        self.assertEqual(memory.facts('one', 'What is my name?'), 'name: Alex')
        self.assertEqual(memory.facts('two', 'name'), 'No stored information.')
        memory.remember('one', 'My name is Jordan.')
        self.assertEqual(memory.facts('one', 'name'), 'name: Jordan')
        memory.save_turn('one', 'Hello', 'Hi')
        self.assertEqual(memory.history('one'), [('user', 'Hello'), ('assistant', 'Hi')])

    def test_approval(self):
        payload = {'title':'Meeting','start':'2030-01-01T09:00','end':'2030-01-01T10:00','description':''}
        text = memory.propose('one', 'calendar event', payload)
        code = text.split('APPROVE ')[1][:8]
        with self.assertRaises(ValueError):
            memory.claim('two', code)
        with patch.dict(agent.WRITES, {'calendar event': lambda **kw: 'Created '+kw['title']}):
            self.assertEqual(agent.approval_command('one', 'APPROVE '+code), 'Created Meeting')
            self.assertIn('No pending', agent.approval_command('one', 'APPROVE '+code))

    def test_cancel(self):
        code = memory.propose('one', 'document', {'title':'Test','content':'Content'}).split('APPROVE ')[1][:8]
        self.assertEqual(agent.approval_command('one', 'CANCEL '+code), 'Action cancelled.')
        self.assertIn('No pending', agent.approval_command('one', 'APPROVE '+code))

    def test_only_proposals_exposed(self):
        names = {fn.__name__ for fn in agent.tools_for('university', 'one')}
        for name in ('create_event', 'update_student', 'generate_document', 'send_notification'):
            self.assertNotIn(name, names)
        self.assertIn('propose_event', names)
        self.assertIn('search_university_knowledge', names)

    def test_rag_chunks(self):
        self.assertEqual(list(rag.chunks('abcdefghij', 6, 2)), ['abcdef','efghij'])
        self.assertAlmostEqual(float(rag.unit_vectors([[3,4]])[0,0]), .6, places=5)

    def test_rag_missing_index(self):
        with patch.multiple(rag, INDEX=self.root/'missing.npz', METADATA=self.root/'missing.json'):
            self.assertIn('unavailable', rag.search_university_knowledge('degree'))

    def test_rag_retrieval(self):
        class FakeEmbeddings:
            def embed_documents(self, texts):
                return [[1,0] if 'computing' in t else [0,1] for t in texts]
            def embed_query(self, query):
                return [1,0]
        (self.root/'a.txt').write_text('computing')
        (self.root/'b.txt').write_text('biology')
        with patch.object(config,'DATA',self.root), patch.multiple(rag, INDEX=self.root/'index.npz', METADATA=self.root/'meta.json'), patch.object(rag,'embeddings',return_value=FakeEmbeddings()):
            self.assertEqual(rag.build_index(),2)
            self.assertTrue(rag.search_university_knowledge('computing').startswith('Source: a.txt'))

    def test_time_interval(self):
        start,end = google_tools.interval('2030-01-01T09:00','2030-01-01T10:00')
        self.assertTrue(start.endswith('+05:30'))
        with self.assertRaises(ValueError):
            google_tools.interval(end,start)

    def test_availability(self):
        with patch.object(google_tools,'busy_periods',return_value=[{'start':'2030-01-01T10:00:00+05:30','end':'2030-01-01T11:00:00+05:30'}]):
            result = json.loads(google_tools.check_availability('2030-01-01T09:00','2030-01-01T12:00'))
        self.assertEqual(len(result['free']),2)
        self.assertEqual(result['free'][1]['start'],'2030-01-01T11:00:00+05:30')

    def test_event_conflict(self):
        with patch.object(google_tools,'busy_periods',return_value=[{}]):
            with self.assertRaisesRegex(ValueError,'busy'):
                google_tools.create_event('Meeting','2030-01-01T09:00','2030-01-01T10:00')

    def test_workflow_connections(self):
        for file in (config.ROOT/'workflows').glob('*.json'):
            data = json.loads(file.read_text())
            names = {node['name'] for node in data['nodes']}
            self.assertFalse(data['active'])
            for source, kinds in data['connections'].items():
                self.assertIn(source,names)
                for outputs in kinds.values():
                    for links in outputs:
                        for link in links:
                            self.assertIn(link['node'],names)


if __name__ == '__main__':
    unittest.main()
