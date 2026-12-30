import base64
import copy
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import numpy as np
from studio.audio import save, SR, lips, decode
from studio.dialogue import compile_track
from studio.director import ROOT,plan,read
from studio.narration import ID,DEFAULT
from studio.post import subs
from studio.projects import Projects,atomic_json
from studio.production import run_series
from studio.registry import Registry
from studio.screenplay import screenplay
from studio.series import prepare,write_series
from studio import web,booth

STORY='Lời dẫn: [Mây] Trời vừa tối.\nLinh: Hay quá!\nNgười dẫn truyện: Một ngôi sao hiện ra.'


class Narration(TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.d=Path(self.tmp.name)
        self.f=screenplay(STORY)
        self.f.update(fps=15,beat=False)
        self.cue=dict(actor=ID,text='Trời vừa tối.',voice='narrator',file='line.wav')

    def makeclip(self):
        # A non-speech pulse used only to measure timing and mouth isolation.
        x=np.zeros((2*SR,2),np.float32)
        x[2000:8000]=.2;x[-6000:-2000]=-.1
        save(self.d/'line.wav',x)

    def test_frozen_cast(self):
        r=Registry(read(ROOT/'projects/star/registry.json'),True)
        f=screenplay(STORY,registry=r)
        self.assertEqual(set(f['identities']),{'main','Role2'})
        self.assertEqual([s['speaker'] for s in f['shots']],[ID,'Role2',ID])
        self.assertEqual(f['shots'][2]['actor'],'Role2')
        self.assertNotIn(ID,plan(f)['cast'])

    def test_caption(self):
        cfg=plan(self.f)
        self.assertEqual(subs(cfg,self.d)[0][2],'Lời dẫn • Trời vừa tối.')
        cfg['speaker_labels']=False
        self.assertEqual(subs(cfg,self.d)[0][2],'Trời vừa tối.')

    def test_alias_and_actor(self):
        f=screenplay('NARRATOR: [Mèo Mun] Trời tối rồi.')
        self.assertEqual(f['shots'][0]['speaker'],ID)
        for bad in ['Lời dẫn: Trời tối.','Lời dẫn: [Mây]', 'Mây: A\n# Hội đèn\nDẫn: B']:
            with self.assertRaises(ValueError):screenplay(bad)

    def test_reserved(self):
        f=screenplay('Linh: Xin chào!')
        f['shots'][0]['speaker']='ghost'
        with self.assertRaises(ValueError):plan(f)
        for value in [None,{},dict(name='Linh',voice='a'),dict(name='A',voice='main'),dict(name='A',voice=' ')]:
            with self.assertRaises(ValueError):plan(dict(self.f,narrator=value))

    def test_split(self):
        r,eps=prepare('Dẫn: [Mèo Mun] Một. Hai. Ba.','C',limit=1)
        self.assertEqual(len(eps),3)
        self.assertEqual(len(r.records),1)
        self.assertTrue(all(f['shots'][0]['speaker']==ID for _,f,_ in eps))

    def test_voice_drift(self):
        story='## Tập 1\n'+STORY+'\n## Tập 2\n'+STORY
        with self.assertRaises(ValueError):
            prepare(story,'C',directions={'tap-02':{'narrator':dict(DEFAULT,voice='new')}})
        manifest=write_series(story,self.d)
        file=self.d/'tap-02/film.json'
        bad=read(file);bad['narrator']['voice']='new';atomic_json(file,bad)
        with self.assertRaisesRegex(ValueError,'Người dẫn thay đổi'):
            run_series(manifest,self.d/'out','draft')

    def test_clip_and_lips(self):
        self.makeclip()
        film=compile_track(self.f,self.d,{'1':self.cue},self.d,allow_silent=True)
        cfg=plan(film)
        self.assertGreater(cfg['shots'][0]['duration'],2)
        self.assertEqual([s['silent'] for s in film['shots']],[False,True,True])
        track=decode(self.d/'dialogue.wav')
        self.assertTrue(abs(track[:2*SR]).max()>.1)
        self.assertFalse(track[2*SR:].any())
        seq,meter=lips(cfg,track,self.d)
        self.assertFalse(any(seq));self.assertTrue(meter.any())
        self.assertNotIn('voice',self.f)

    def test_dialogue_and_narrator(self):
        self.makeclip()
        rows={'1':self.cue,'2':dict(self.cue,actor='Role2',voice='Role2',text='Hay quá!'),'3':dict(self.cue,text='Một ngôi sao hiện ra.')}
        cfg=plan(compile_track(self.f,self.d,rows,self.d))
        seq,_=lips(cfg,decode(self.d/'dialogue.wav'),self.d)
        self.assertEqual([any(seq[s['start']:s['end']]) for s in cfg['shots']],[False,True,False])
        self.assertEqual([r['actor'] for r in read(self.d/'dialogue.json')],[ID,'Role2',ID])

    def test_missing_or_wrong(self):
        for row in [dict(self.cue,text='Sai'),dict(self.cue,voice='main'),dict(self.cue,actor='main'),dict(self.cue,file='../bad.wav'),{}]:
            with self.assertRaises(ValueError):compile_track(self.f,self.d,{'1':row},self.d)
        with self.assertRaisesRegex(ValueError,'Thiếu giọng cảnh 1'):compile_track(self.f,self.d,{})

    def test_no_implicit_remote(self):
        with patch('studio.dialogue.profiles',return_value={'p':dict(mode='tts',model='m')}),patch('studio.dialogue.invoke') as call:
            with self.assertRaises(ValueError):compile_track(self.f,self.d,{},provider='p')
            call.assert_not_called()

    def test_booth_copy_and_failure(self):
        self.makeclip()
        store=Projects(self.d/'store')
        pid=store.save(self.f)
        row=dict(self.cue,name='clip.wav',data=base64.b64encode((self.d/'line.wav').read_bytes()).decode())
        req=dict(film=self.f,id=pid,allowSilent=True,files={'1':row})
        result=booth.dub(req,store,web.MEDIA)
        self.assertNotEqual(pid,result['id'])
        self.assertEqual(store.load(pid),self.f)
        self.assertTrue((store.path(result['id']).parent/'media/voice.wav').is_file())
        for update in [dict(allowSilent=False),dict(files={'1':dict(row,actor='main')}),dict(files={'100':row}),dict(files={'1':dict(row,name='x.mp4')})]:
            with self.assertRaises(ValueError):booth.dub({**req,**update},store,web.MEDIA)
        self.assertEqual(len(store.list()),2)
