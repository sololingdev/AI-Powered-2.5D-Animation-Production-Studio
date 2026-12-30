import os,unittest,tempfile,json,sys
from pathlib import Path
from unittest.mock import patch
from PIL import Image,ImageChops
import numpy as np
from studio.director import plan,read,direct,ROOT,ai,dump
from studio.catalog import *
from studio import audio,post,classic
import may
class StudioTest(unittest.TestCase):
    def test_demo(self):
        p=plan(read(may.DEMO));self.assertEqual((p['frames'],p['seconds']),(240,16))
        self.assertEqual([s['start'] for s in p['shots']],list(range(0,240,30)))
    def test_legacy(self):
        table=classic.shot_table(); self.assertEqual(len(table),20);self.assertEqual(table[-1][2],34.1)
    def test_plaintext(self):
        shots=plan(direct('Tớ vui quá!\nTớ sợ cá.'))['shots']
        self.assertEqual(shots[0]['emotion'],'joy');self.assertEqual(shots[1]['emotion'],'fear');self.assertEqual(shots[1]['set'],'reef')
    def test_catalog(self):
        a=plan(read(ROOT/'projects/emotions/film.json'))
        self.assertEqual(set(s['emotion'] for s in a['shots']),set(MOODS))
        self.assertEqual(len(a['cast']),3)
        self.assertTrue(all(s['pose'] in POSES for s in a['shots']))
    def test_invalid(self):
        for s in [dict(roll=91),dict(camera='bad'),dict(mode='bad'),dict(duration=-1),dict(zoom=float('nan')),dict(actor='../secret'),dict(lead=.41)]:
            with self.assertRaises(ValueError):plan({'shots':[s]})
    def test_transition(self):
        a=Image.new('RGB',(120,120),'blue');b=Image.new('RGB',a.size,'red')
        for name in CUTS:
            self.assertIsNone(ImageChops.difference(post.transition(a,b,1,name),b).getbbox())
            if name!='cut':self.assertIsNotNone(ImageChops.difference(post.transition(a,b,.5,name),b).getbbox())
    def test_beat(self):
        p=plan({'bpm':90,'fps':24,'shots':[{'duration':1.3} for _ in range(20)]})
        self.assertEqual(p['frames'],624)
        self.assertTrue(all(s['start']%16==0 for s in p['shots']))
    def test_voice_mappings(self):
        cfg=plan(dict(shots=[{}],voice='speech.wav',words='words.json',phonemes='cue.json'))
        with tempfile.TemporaryDirectory() as d:
            b=Path(d)
            dump(b/'words.json',{'segments':[{'words':[dict(start=0,end=.3,word='mây')]}]})
            dump(b/'cue.json',[dict(start=.4,end=.6,shape='F')])
            seq,rms=audio.lips(cfg,np.ones((audio.SR,2))*.12,b)
            self.assertEqual((seq[0],seq[1],seq[6],seq[-1]),('M','A','F',''))
    def test_duck(self):
        with tempfile.TemporaryDirectory() as d:
            b=Path(d);p=plan(dict(voice='signal.wav',shots=[dict(cue='none')],voice_level=0))
            signal=np.zeros((96000,2));signal[24000:72000]=.12;audio.save(b/'signal.wav',signal)
            audio.mix(p,b,b);v=audio.decode(b/'mix.wav');p.pop('voice')
            audio.mix(p,b,b);raw=audio.decode(b/'mix.wav')
            self.assertLess(abs(v[40000:56000]).mean(),.29*abs(raw[40000:56000]).mean())
    def test_ai_response_mock(self):
        import io
        sample={'title':'Một ngày','shots':[{'text':'Vui','emotion':'joy','filename':'bad'}]}
        with patch.dict(os.environ,MAY_AI_URL='http://localhost:9999/api',MAY_AI_MODEL='local'),patch('urllib.request.urlopen',return_value=io.BytesIO(json.dumps({'choices':[{'message':{'content':json.dumps(sample)}}]}).encode())):
            f=ai('Vui');self.assertNotIn('filename',f['shots'][0]);plan(f)
    def test_cache_identity(self):
        f=may.resolve(may.DEMO);k=may.build_id(f,may.DEMO);f['shots'][0]['zoom']=1.33
        self.assertNotEqual(k,may.build_id(f,may.DEMO))
    def test_editor_backend(self):
        import studio.web as ui
        with tempfile.TemporaryDirectory() as d,patch('may.pipeline',return_value=Path(d)) as worker,patch.object(ui,'ROOT',Path(d)):
            ui.launch({'shots':[{}]},'preview','draft')
            worker.assert_called_once()
            self.assertFalse(ui.state['busy']); self.assertIn('Đã xuất',ui.state['message'])
if __name__=='__main__':unittest.main()
