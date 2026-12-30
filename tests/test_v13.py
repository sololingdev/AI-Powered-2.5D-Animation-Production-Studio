import unittest
from studio.director import plan,read,ROOT
class EnsembleTests(unittest.TestCase):
    def test_ensemble(self):
        p=plan(read(ROOT/'projects/ensemble/film.json'));self.assertEqual(p['shots'][0]['companions'][0]['actor'],'Linh');self.assertEqual(p['shots'][1]['speaker'],'Linh')
    def test_no_duplicate(self):
        with self.assertRaises(ValueError):plan({'shots':[{'companions':[{'actor':'main'}]}]})
    def test_speaker_present(self):
        with self.assertRaises(ValueError):plan({'actors':{'X':{}},'shots':[{'speaker':'X'}]})
