import tempfile,unittest,itertools
from pathlib import Path
from unittest.mock import patch
from studio.series import prepare,write_series,read,plan,run_series,from_topic,atomic_json
from studio.registry import Registry
from studio.director import ROOT
class Story(unittest.TestCase):
    def test_30_episodes(self):
        names=['Mây','Linh','Nấm','Bơ'];text=''
        for i in range(30):
            text+=f'## Tập {i+1}\n'+'\n'.join(n+': Chào.' for n in names)+'\n'
            names=names[1:]+names[:1]
        book,films=prepare(text,'Bốn bạn')
        self.assertEqual(len(films),30);self.assertEqual(len(book.records),4)
        for _,film,_ in films:self.assertEqual(film['identities'],films[0][1]['identities'])
    def test_pin(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);m=write_series('Linh: A.\nMây: B.',p,limit=1)
            f=p/'tap-01/film.json';film=read(f);film.pop('identities');atomic_json(f,film)
            with self.assertRaisesRegex(ValueError,'thiếu hồ sơ'):run_series(m,p/'out')
            self.assertFalse((p/'out').exists())
            data=read(p/'registry.json');data['main']['voice']='Linh';atomic_json(p/'registry.json',data)
            with self.assertRaisesRegex(ValueError,'khác phiên bản'):run_series(m,p/'out')
    def test_long_auto(self):
        r,films=prepare('# Rừng đêm\nLinh: '+('Đừng lo. '*21),'Đêm',limit=10)
        self.assertEqual([len(f['shots']) for _,f,_ in films],[10,10,1])
        self.assertEqual(films[-1][1]['shots'][0]['set'],'glade')
        self.assertEqual(films[-1][1]['shots'][0]['emotion'],'comfort')
    def test_no_swap(self):
        with self.assertRaises(ValueError):prepare('Mây: A','a',directions={'tap-01':{'shots':{'1':{'speaker':'Role2'}}}})
    def test_unknown(self):
        with self.assertRaisesRegex(ValueError,'Vai lạ'):prepare('May: A','a',read(ROOT/'projects/star/registry.json'))
    def test_no_injected_attributes(self):
        book=read(ROOT/'projects/star/registry.json');book['main']['look']['voice']='unexpected.wav'
        with self.assertRaises(ValueError):Registry(book)
    def test_provider(self):
        with patch('studio.providers.request_chat',return_value='## Tập 1\nMây: A\n## Tập 2\nLinh: B'):
            self.assertEqual(len(prepare(from_topic('Bầu trời',['test']),'Phim')[1]),2)
    def test_adaptive(self):
        f=prepare('Mây: A\nLinh: B','Test',directions={'tap-01':{'shots':{'2':{'to_x':-1}}}})[1][0]
        self.assertTrue(f[2]['repairs']);self.assertFalse(f[2]['warnings'])
    def test_bravery(self):
        self.assertEqual(prepare('Mây: Tớ không còn sợ nữa.','a')[1][0][1]['shots'][0]['emotion'],'brave')
    def test_bad_flight(self):
        for flight in [[1,-.5,.6],[9,1,1],[1,0,-1]]:
            with self.assertRaises(ValueError):plan(dict(shots=[dict(props=[dict(kind='star',flight=flight)])]))
    def test_credits(self):
        from studio.post import subs
        with tempfile.TemporaryDirectory() as d:
            film=prepare('Linh: A','Test')[1][0][1]
            self.assertEqual(subs(plan(film),Path(d))[0][2],'Linh • A')
    def test_vietnamese_cues(self):
        from studio.acting import sense,ALL
        cases={
            'joy':'Vui quá đi!', 'anger':'Tớ giận cậu rồi.', 'love':'Mình yêu gia đình.', 'disgust':'Tôi ghét mùi này.',
            'sad':'Thật buồn.', 'fear':'Em sợ lắm.', 'wish':'Tớ ước có đôi cánh.', 'surprise':'Ơ, bạn về rồi!',
            'curious':'Bên trong có gì?', 'focus':'Tớ sẽ thử.', 'proud':'Mình tự hào về cậu.', 'shy':'Tớ ngại lắm.',
            'confused':'Tớ thấy bối rối.', 'sleepy':'Buồn ngủ quá!', 'relief':'May quá, cậu đây rồi.', 'play':'Tớ đùa thôi.',
            'calm':'Thật bình yên.', 'neutral':'Mình đang ở nhà.', 'longing':'Con nhớ mẹ.', 'guilt':'Tớ xin lỗi.',
            'brave':'Tớ hết sợ rồi!', 'hurt':'Không còn vui nữa.', 'forced':'Cô bé cười gượng.', 'alarm':'Đừng chạy!',
            'dread':'Cậu ấy lo lắng.', 'comfort':'Đừng sợ, có tớ đây.', 'shock':'Chết lặng trước tin ấy.', 'lost':'Nó biến mất rồi!',
            'awe':'Kì diệu quá!', 'doubt':'Thật sao?', 'tender':'Ôm lấy em nào.', 'envy':'Tôi ghen tị.',
            'lonely':'Một mình giữa đêm.', 'cry':'Cậu ấy bật khóc.', 'suppress':'Bé mím môi.', 'rage':'Cậu ta nổi điên.',
            'irritated':'Mình đang bực mình.', 'hope':'Mình hi vọng vậy.', 'gratitude':'Cảm ơn cậu.', 'panic':'Hoảng hốt quá!',
            'resolve':'Tớ không bỏ cuộc!', 'disappointed':'Có chút hụt hẫng.', 'realize':'Thì ra là cậu!', 'hesitate':'Em vẫn phân vân.',
            'excited':'Hoan hô!', 'fatigue':'Mình mệt lả rồi.', 'peace':'Yên tâm đi.', 'listen':'Hãy lắng nghe.'}
        self.assertEqual(set(ALL),set(cases))
        for key,line in cases.items():
            with self.subTest(text=line):self.assertEqual(sense(line),key)
    def test_tts_transport(self):
        from studio.dialogue import compile_track,save,SR
        from http.server import HTTPServer,BaseHTTPRequestHandler
        import threading,json,numpy as np
        with tempfile.TemporaryDirectory() as d:
            path=Path(d);seen=[]
            save(path/'fixture.wav',np.full((SR//4,2),.04))
            class Handler(BaseHTTPRequestHandler):
                def do_POST(self):
                    seen.append(json.loads(self.rfile.read(int(self.headers['Content-Length'])))['voice'])
                    self.send_response(200);self.end_headers();self.wfile.write((path/'fixture.wav').read_bytes())
            with HTTPServer(('127.0.0.1',0),Handler) as h:
                t=threading.Thread(target=h.serve_forever,daemon=True);t.start()
                try:
                    cfg=dict(url=f'http://127.0.0.1:{h.server_port}/speech',mode='tts',model='fixture')
                    with patch('studio.dialogue.profiles',return_value={'test':cfg}):
                        film=prepare('Lan: Xin chào\nAn: Chào bạn','Test')[1][0][1]
                        data=compile_track(film,path,{},provider='test')
                        self.assertTrue((path/data['voice']).is_file())
                        self.assertEqual(seen,[s['actor'] for s in film['shots']])
                finally:h.shutdown()
    def test_variants_do_not_drift(self):
        from studio.registry import verify
        original=read(ROOT/'projects/star/registry.json')
        for k,new in dict(rig='fox',outfit='robe-4',hair='bob-1',body='broad-1',accessory='glasses-3',shape='pear-3',palette='mint',size=1.15).items():
            f=prepare('Mây: A','A',original)[1][0][1];f[k]=new
            with self.assertRaisesRegex(ValueError,'Hồ sơ thay đổi'):plan(f)
