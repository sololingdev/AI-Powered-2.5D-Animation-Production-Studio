from unittest import TestCase
from copy import deepcopy
import json,io,zipfile,tempfile
from pathlib import Path
from PIL import Image,ImageDraw
from studio import portrait as P,vault as V
from studio.director import ROOT,plan,read
from qa.fixtures32 import fixture
from qa.cham import score
class PortraitTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.book=V.operations(dict(op='new',id='Lua',name='Lúa',by='QA',reason='test'))['book']
        cls.refs=[V.reference(P.png(fixture(i,1)[0]),'source','local',None) for i in range(5)]
        cls.req=dict(book=cls.book,id='Lua',op='draft',refs=cls.refs[:1])
        cls.draft=P.operations(cls.req)
    def test_export(self):
        d=self.draft
        self.assertNotIn('book',d)
        with zipfile.ZipFile(io.BytesIO(P.un(d['archive']))) as f:
            self.assertIsNone(f.testzip())
            self.assertEqual(len([k for k in f.namelist() if k.startswith('layers/')]),16)
            self.assertEqual(json.loads(f.read('draft.json'))['points'],d['points'])
            self.assertEqual(f.read('sheet.png'),P.un(d['sheet']))
            self.assertEqual(V.digest(f.read('head.png')),d['hashes']['head'])
    def test_approval(self):
        d=dict(self.req,op='approve',by='editor',reason='checked',token=self.draft['token'],confirmed=True)
        for extra in [dict(confirmed=False),dict(id='Bap'),dict(options={'points':{'mouth':[.55,.38]}}),dict(refs=self.refs[1:2])]:
            with self.assertRaises(ValueError):P.operations({**d,**extra})
        b=P.operations(d)['book'];self.assertEqual(len(self.book['history']),1)
        self.assertIn('portrait',V.select(b)['Lua']['passport'])
        reverted=V.restore(b,'Lua',1,'editor','back')
        self.assertNotIn('portrait',V.select(reverted)['Lua']['passport'])
        self.assertIn('portrait',V.select(reverted,{'Lua':{'revision':2}})['Lua']['passport'])
    def test_album(self):
        for n in [3,4,5]:
            p,*_=P.build(self.refs[:n]);self.assertEqual(len(p['comparisons']),n-1)
            self.assertIn('palette_mismatch',p['warnings'])
        for refs in [[],self.refs[:2],self.refs[:1]*3,self.refs*2]:
            with self.assertRaises(ValueError):P.build(refs)
    def test_mask_and_joints(self):
        a=V.decode_ref(self.refs[0]);d=P.inspect_image(a);m=d['mask'].copy()
        ImageDraw.Draw(m).ellipse((154,298,167,311),fill=0)
        e=P.inspect_image(a,m,{'points':{'kneeL':[.44,.95],'elbowR':[.81,.78]}})
        self.assertNotEqual(d['mask'].tobytes(),e['mask'].tobytes())
        for k in ['leg-L','arm-R']:self.assertNotEqual(d['layers'][k].tobytes(),e['layers'][k].tobytes())
        with self.assertRaises(ValueError):P.inspect_image(a,None,{'points':{'mouth':[-1,.2]}})
    def test_head_only(self):
        im=V.decode_ref(self.refs[0]).crop((18,24,312,261))
        data=P.inspect_image(im)
        self.assertIn('body_inferred',data['warnings']);self.assertNotIn('body',data['pieces'])
        head=data['pieces']['head']
        self.assertEqual(6,len({V.digest(P.png(P.expression(head,k))) for k in ['joy','sad','anger','fear','love','curious']}))
    def test_custom(self):
        head=Image.new('RGBA',(640,640),'orange')
        p,*_=P.build(self.refs[:1],{'custom':{'head':P.b64(P.png(head))}})
        self.assertEqual(p['hashes']['head'],V.digest(P.png(head)))
        with self.assertRaises(ValueError):P.build(self.refs[:1],{'custom':{'body':P.b64(P.png(head))}})
    def test_demo_lock(self):
        src=ROOT/'projects/portrait';book=read(src/'cast.json');film=read(src/'film.json')
        cfg=plan(film);V.pinned(cfg,V.select(book))
        a,b=[m['passport']['portrait'] for m in film['identities'].values()]
        for k in ['head','body']:self.assertNotEqual(a['hashes'][k],b['hashes'][k])
        a['pieces']['head']=b['pieces']['head']
        with self.assertRaises(ValueError):plan(film)
        with self.assertRaises(ValueError):P.verify(a,film['identities']['Bap']['passport']['references'])
    def test_multi_crop(self):
        pair=Image.new('RGB',(672,512))
        for n in [0,1]:pair.paste(fixture(n,1)[0],(336*n,0))
        self.assertIn('multiple',P.segment(pair)[1])
        cropped=V.reference(P.png(pair),'duo','local',[0,0,336,512],2)
        self.assertNotIn('multiple',P.inspect_image(V.decode_ref(cropped))['warnings'])
    def test_mask_iou(self):
        import numpy as np
        scores=[]
        for i in range(20):
            for j in range(3):
                pic,mask=fixture(i,j);x=np.asarray(P.segment(pic)[0])>127;y=np.asarray(mask)>127
                scores.append((x&y).sum()/(x|y).sum())
        self.assertGreaterEqual(np.median(scores),.9);self.assertGreaterEqual(np.percentile(scores,10),.8)
class Scoring(TestCase):
    def test_scoring_boundaries(self):
        # Standalone arithmetic only. Uses invented placeholders, never genuine ballots.
        key=dict(practice=True,slots={},stage='before',batch='mock',edit_seconds={});forms=[]
        for i in range(3):
            key['slots'][i]={j:dict(role=j,group='mock',choices=list(range(5)),answer=0) for j in range(20)}
            forms.append(dict(id=i,batch='mock',stage='before',results=[dict(question=j,answer=int(j>=18),attribute='',note='',ms=1) for j in range(20)]))
        self.assertTrue(score(key,forms)['threshold_met']);self.assertEqual(score(key,forms)['status'],'BLOCKED')
        forms[0]['results'][0]['answer']=1
        self.assertFalse(score(key,forms)['threshold_met'])
        for bad in [forms[:2],forms[:2]+forms[:1],forms[:2]+[dict(forms[2],batch='other')],forms[:2]+[dict(forms[2],results=forms[2]['results'][:-1])]]:
            with self.assertRaises(ValueError):score(key,bad)
