import unittest,tempfile
from unittest.mock import patch
from pathlib import Path
from studio import web
from studio.projects import Projects
class EditorTests(unittest.TestCase):
    def test_sandbox_media(self):
        with tempfile.TemporaryDirectory() as d,patch.object(web,'store',lambda:Projects(d)):
            p=Projects(d);film={'shots':[{}]};pid=p.save(film)
            with self.assertRaises(ValueError):web.safe_project({**film,'voice':'../../secret'},pid)
            with self.assertRaises(ValueError):web.safe_project({**film,'voice':'media/voice.wav'},pid)
            f=p.path(pid).parent/'media/voice.wav';f.parent.mkdir();f.write_bytes(b'a')
            self.assertEqual(web.safe_project({**film,'voice':'media/voice.wav'},pid)['voice'],str(f.resolve()))
