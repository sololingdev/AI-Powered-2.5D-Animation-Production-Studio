import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from studio.production import run_series,FILES,valid_episode
from studio.director import dump
class ProductionTests(unittest.TestCase):
    def test_resume_and_repair(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);f=root/'film.json';dump(f,{'shots':[{}]});m=root/'series.json';dump(m,{'title':'Series','episodes':[{'id':'one','film':'film.json'},{'id':'two','film':'film.json'}]})
            built=root/'built';built.mkdir()
            for name in FILES:(built/name).write_bytes(name.encode())
            dump(built/'plan.json',{'shots':[{}]})
            with patch('may.pipeline',return_value=built) as mocked:
                p=run_series(m,root/'out',notify=lambda _:None);self.assertEqual(p['status'],'complete');self.assertEqual(mocked.call_count,2)
                p=run_series(m,root/'out',notify=lambda _:None);self.assertEqual([x['status'] for x in p['episodes']],['skipped','skipped'])
                (root/'out'/'one'/'video.mp4').write_bytes(b'corrupt')
                p=run_series(m,root/'out',notify=lambda _:None);self.assertEqual([x['status'] for x in p['episodes']],['complete','skipped'])
                self.assertEqual(mocked.call_count,3)
    def test_media_receipt_detects_corruption(self):
        from studio.production import sha
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d);media=folder/'media/phonemes.json';media.parent.mkdir();media.write_text('[]')
            for name in FILES:(folder/name).write_bytes(b'valid')
            receipt={'key':'a','files':{n:sha(folder/n) for n in (*FILES,'media/phonemes.json')}}
            self.assertTrue(valid_episode(folder,'a',receipt));media.write_text('bad');self.assertFalse(valid_episode(folder,'a',receipt))
    def test_cancel_and_validation(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);dump(root/'film.json',{'shots':[{}]});m=root/'series.json'
            dump(m,{'title':'X','episodes':[{'id':'one','film':'film.json'}]})
            self.assertEqual(run_series(m,root/'out',cancel=lambda:True)['status'],'cancelled')
            dump(m,{'title':'X','episodes':[{'id':'../bad','film':'film.json'}]})
            with self.assertRaises(ValueError):run_series(m,root/'out')
