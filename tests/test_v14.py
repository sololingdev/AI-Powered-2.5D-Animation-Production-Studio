import unittest
from studio.director import plan,direct,read,ROOT
from studio.world import WORLD,PROPS
class WorldTests(unittest.TestCase):
    def test_world_catalog(self):
        p=plan(read(ROOT/'projects/worlds/film.json'));self.assertEqual({s['set'] for s in p['shots']},set(WORLD));self.assertEqual({s['props'][0]['kind'] for s in p['shots']},set(PROPS))
    def test_bad_prop(self):
        for pr in [{'kind':'secret'},{'kind':'book','x':100}]:
            with self.assertRaises(ValueError):plan({'shots':[{'props':[pr]}]})
    def test_direct_world(self):
        self.assertEqual(direct('Tớ đến lớp học.')['shots'][0]['set'],'classroom')
