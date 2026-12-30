import unittest
from studio.motion import sample,position,ACTIONS
from studio.director import plan,read,ROOT
class MotionTests(unittest.TestCase):
    def test_positions_and_continuity(self):
        d=plan(read(ROOT/'projects/actions/film.json'));a,b=d['shots'][:2]
        self.assertEqual(position(a,0),-.65);self.assertEqual(position(a,1),.65);self.assertEqual(b['x'],.65)
    def test_jump(self):
        self.assertAlmostEqual(sample('jump',0,0)['lift'],0)
        self.assertGreater(sample('jump',.5,.5)['lift'],.7)
        self.assertAlmostEqual(sample('jump',1,1)['lift'],0)
    def test_invalid_action(self):
        with self.assertRaises(ValueError):plan({'shots':[{'action':'unknown'}]})
    def test_distinct_motion(self):
        self.assertNotEqual(sample('walk',.2,.3),sample('run',.2,.3))
