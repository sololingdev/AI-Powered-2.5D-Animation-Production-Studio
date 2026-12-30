import unittest,tempfile,json,copy,itertools,unicodedata
from pathlib import Path
from studio.director import plan,read,ROOT
from studio.registry import Registry,verify
from studio.screenplay import screenplay
class Identity(unittest.TestCase):
    def test_permutations(self):
        known={}
        for names in itertools.permutations(['Mây','Linh','Nấm','Ông nội']):
            cfg=plan(screenplay('\n'.join(x+': Chào!' for x in names)))
            verify(cfg,known)
        self.assertEqual(len(known),8)
    def test_alias_lock(self):
        r=Registry();r.resolve('Mây');r.records['main']['aliases']=['Mây bé']
        r=Registry(r.records,True)
        self.assertEqual(r.resolve(unicodedata.normalize('NFD',' MÂY  bé ')),'main')
        with self.assertRaises(ValueError):r.resolve('May')
        data=screenplay('Mây: Chào!',registry=r);data['hair']='bun'
        with self.assertRaises(ValueError):plan(data)
    def test_cross_episode(self):
        r=Registry();r.resolve('Mây');known={}
        verify(plan(screenplay('Mây: A',registry=r)),known)
        r.records['main']['voice']='other'
        with self.assertRaises(ValueError):verify(plan(screenplay('Mây: B',registry=r)),known)
    def test_collision(self):
        r=Registry();r.resolve('Mây');r.resolve('Linh');r.records['main']['aliases']=['LINH']
        with self.assertRaises(ValueError):Registry(r.records)

class Bridge(unittest.TestCase):
    def test_stdio(self):
        import asyncio
        from studio.bridge import client
        self.assertIn('analyze_script',asyncio.run(client()))
        self.assertIn('joy',str(asyncio.run(client('analyze_emotion',{'text':'Vui quá!'}))))
    def test_import(self):
        from studio.providers import parse
        self.assertNotIn('secret',str(parse("curl https://example.org/api -H 'Authorization: Bearer secret' -d '{}'" )))
        self.assertEqual(parse(dict(openapi='3',servers=[dict(url='https://example.org')],paths={'/v1':{'post':{}}}))['url'],'https://example.org/v1')
    def test_http(self):
        from http.server import BaseHTTPRequestHandler,HTTPServer
        import threading
        from studio.providers import invoke
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                self.send_response(200);self.end_headers();self.wfile.write(self.rfile.read(int(self.headers['Content-Length'])))
        with HTTPServer(('127.0.0.1',0),Handler) as h:
            t=threading.Thread(target=h.handle_request,daemon=True);t.start()
            self.assertEqual(invoke(dict(url=f'http://127.0.0.1:{h.server_port}'),{'a':1}),{'a':1})

class Reference(unittest.TestCase):
    def test_extract(self):
        from studio.reference import inspect,apply,document
        r=inspect(ROOT/'assets/gallery/joy.png');self.assertTrue(r['palette'])
        self.assertEqual(apply({},r,'backdrop')['backdrop'],r['image'])
        self.assertIn('Mây',document(ROOT/'projects/dialogue/script.txt'))
    def test_video(self):
        from studio.reference import inspect
        r=inspect(ROOT/'samples/v2.0/May25-v2.0-Hoi-thoai.mp4')
        self.assertEqual(r['sampled_seconds'],6);self.assertGreater(r['motion'],0)

class Design(unittest.TestCase):
    def test_catalog_design(self):
        from studio.design import FACES,STYLES,CLOTHES,EXTRAS,BODIES,RIGS
        from studio.director import actor
        for i in range(100):
            actor(dict(shape=FACES[i%30],hair=STYLES[i%60],outfit=CLOTHES[i%80],accessory=EXTRAS[i],body=BODIES[i%15],rig=RIGS[i%10]))
    def test_old_registry(self):
        plan(read(ROOT/'projects/star/check.json'))
    def test_costume_changes(self):
        from studio.puppet import costume
        from studio.director import actor
        with tempfile.TemporaryDirectory() as t:
            folder=Path(t);costume(folder,actor({}));a=(folder/'head.png').read_bytes()
            costume(folder,actor(dict(shape='heart-2',hair='bob-4',rig='rabbit',accessory='pin-2')))
            self.assertNotEqual(a,(folder/'head.png').read_bytes())

class Acting(unittest.TestCase):
    def test_negation(self):
        from studio.acting import sense
        for msg,expected in [('Tớ không còn sợ nữa.','brave'),('Tớ không vui chút nào.','hurt'),('Tớ rất nhớ mẹ.','longing'),('Cậu làm vỡ món quà mẹ để lại rồi!','hurt'),('[cười gượng] Tớ ổn mà.','forced'),('Tớ xin lỗi.','guilt'),('Đừng chạy!','alarm'),('Tớ vui quá!','joy'),('[bật khóc] Tớ ổn mà.','cry')]:
            self.assertEqual(sense(msg),expected)
        self.assertEqual(screenplay('Mây: Đừng chạy!')['shots'][0]['action'],'idle')
    def test_reaction(self):
        d=screenplay('Linh: Chào bạn!\nMây: Tớ buồn.\nMây: Tớ ổn mà.')
        self.assertEqual(d['shots'][1]['companions'][0]['emotion'],'comfort')
        self.assertEqual(d['shots'][2]['emotion'],'forced')
    def test_beats(self):
        s=screenplay('Mây: [sững sờ] [nén khóc] [bật khóc]')['shots'][0]
        self.assertEqual([q['emotion'] for q in s['beats']],['shock','suppress','cry'])

class Choreography(unittest.TestCase):
    def test_sequence(self):
        from studio.motion import chain
        p=screenplay('Mây: Chạy đi, nhảy qua rồi vẫy tay!')['shots'][0]
        self.assertEqual([chain(p,q,q,1)[0] for q in (0,.5,1)],['run','jump','wave'])
    def test_solver(self):
        import math
        from studio.motion import arm_ik
        for side in (-1,1):
            a,b=map(math.radians,arm_ik(side*.35,.12,side))
            self.assertAlmostEqual(-.263*math.sin(a)-.225*math.sin(a+b),side*.35)
            self.assertAlmostEqual(-.263*math.cos(a)-.225*math.cos(a+b),.12)
    def test_hands(self):
        with self.assertRaises(ValueError):plan({'shots':[{'props':[{'kind':'book','held_by':'missing'}]}]})

class Worlds(unittest.TestCase):
    def test_evening(self):
        from studio.screenplay import SET_RULES,match
        self.assertEqual(match('Rừng đêm',SET_RULES),'glade')
        self.assertEqual(match('Phố đèn',SET_RULES),'festival')
    def test_prop_bounds(self):
        for bad in [dict(spin=-361),dict(height=-1),{'float':2},dict(held_by='main',spin=33)]:
            with self.assertRaises(ValueError):plan(dict(title='test',shots=[dict(text='!',props=[dict(kind='star',**bad)])]))

class Cameras(unittest.TestCase):
    def test_aspect(self):
        from studio.cinema import compose
        for ratio in [9/16,1,16/9]:
            actors=[(-1.5,1.1),(.3,.9),(1.6,1)]
            x,z,h=compose('two',actors,ratio,1.4,0,.1)
            for k,r in actors:self.assertLess(abs(k-x)+.79*r,h*ratio/2)
    def test_reaction(self):
        from studio.cinema import compose
        self.assertAlmostEqual(compose('reaction',[(-1,1),(.8,1)],1,1,0,0)[0],.8)
        with self.assertRaises(ValueError):plan({'shots':[{'framing':'insert'}]})

class Dialogue(unittest.TestCase):
    def test_timed_duo(self):
        from studio.dialogue import compile_track,save,decode,SR
        import numpy as np
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);film=screenplay('Linh: A\nMây: B\nLinh: C')
            for i in [1,-1]:save(p/f'{i}.wav',np.full((2*SR,2),i*.22,dtype=float))
            out=compile_track(film,p,{'1':dict(voice='Role2',file='1.wav'),'2':dict(voice='main',file='-1.wav')},p,allow_silent=True)
            data=decode(p/out['voice']);cfg=plan(out)
            for i,shot in enumerate(cfg['shots']):
                self.assertAlmostEqual(float(data[round(shot['start']*SR/cfg['fps'])+12,0]),[.66,-.66,0][i],places=3)
            self.assertTrue(out['shots'][2]['silent'])
    def test_wrong_voice(self):
        from studio.dialogue import compile_track
        with self.assertRaisesRegex(ValueError,'Sai giọng'):compile_track(screenplay('Linh: A'),Path('.'),{'1':dict(voice='main')})
    def test_missing_voice(self):
        from studio.dialogue import compile_track
        with self.assertRaisesRegex(ValueError,'Thiếu giọng'):compile_track(screenplay('Mây: A'),Path('.'),{})
