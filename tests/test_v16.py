import unittest
from studio.screenplay import screenplay
from studio.director import plan
class DirectorTests(unittest.TestCase):
    def test_context_and_roles(self):
        p=plan(screenplay('# Rừng\nMây: Xin chào!\nLinh: [gật đầu] Tớ có hộp quà.\n# Vũ trụ\nMây: Trăng đẹp.'))
        a,b,c=p['shots'];self.assertEqual(a['set'],'forest');self.assertEqual(b['set'],'forest')
        self.assertEqual(b['speaker'],'Role2');self.assertEqual(b['companions'][0]['actor'],'main')
        self.assertEqual(b['props'][0]['kind'],'gift');self.assertEqual(b['action'],'nod');self.assertEqual(c['set'],'space')
        self.assertNotIn('[gật đầu]',b['text'])
    def test_no_text(self):
        with self.assertRaises(ValueError):screenplay('# Rừng')
    def test_bad_heading(self):
        with self.assertRaises(ValueError):screenplay('# unknown\nMây: Xin chào.')
