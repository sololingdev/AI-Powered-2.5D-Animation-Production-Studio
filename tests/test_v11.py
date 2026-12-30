import tempfile,unittest
from pathlib import Path
from studio.projects import Projects
from studio.cache import locked
class StabilityTests(unittest.TestCase):
    def test_project_save_load_and_replace(self):
        with tempfile.TemporaryDirectory() as d:
            store=Projects(d);f={'title':'Mây','shots':[{}]}
            id=store.save(f);self.assertEqual(store.load(id),f)
            f['title']='Mây 2';store.save(f,id);self.assertEqual(store.list()[0]['title'],'Mây 2')
            with self.assertRaises(ValueError):store.save({'shots':[]},id)
            self.assertEqual(store.load(id),f)
    def test_project_traversal(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):Projects(d).load('../bad')
    def test_lock_released(self):
        with tempfile.TemporaryDirectory() as d:
            with locked(d):
                with self.assertRaises(RuntimeError):
                    with locked(d):pass
            with locked(d):pass
