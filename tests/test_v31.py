import unittest,itertools,tempfile,json,asyncio,subprocess,sys
from copy import deepcopy
from pathlib import Path
from studio.vault import *
from studio.registry import make
from studio.series import prepare,write_series
from studio.production import run_series
from studio.director import ROOT,read
from studio.bridge import client

def example():
    rows=read(ROOT/'projects/star/registry.json')
    rows.update([make(n) for n in ['An','Bơ']])
    for i,(key,r) in enumerate(rows.items()):
        r['variants']={'rain':{'outfit':'coat-3','fabric':'#93aeff'},'sun':{'outfit':'vest-4','fabric':'#bb6711'}}
        b=io.BytesIO();Image.new('RGB',(32,32),(i*51,180,33)).save(b,'PNG')
        r['references']=[reference(b.getvalue(),'fixture.png','QA',None)]
    return migrate(rows,'qa','fixture')
def seq(book):
    orders=list(itertools.permutations(select(book)))
    text='';settings={}
    for n in range(30):
        text+=f'## Tập {n+1}\n'
        cast=orders[n%24]
        text+='\n'.join(select(book)[k]['name']+': Chào!' for k in cast)+'\n'
        settings[f'tap-{n+1:02}']=dict(pins={k:dict(variant=['base','rain','sun'][n%3]) for k in cast})
    return text,settings
class Ledger(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.book=example()
    def test_history(self):
        b=self.book
        newer=operations(dict(op='edit',id='main',book=b,patch=dict(traits=['trưởng thành']),by='QA',reason='sau 3 năm'))['book']
        self.assertIn('traits',compare(newer,'main',1,2))
        self.assertEqual(select(b),select(newer,{'main':{'revision':1}}))
        third=restore(newer,'main',1,'QA','quay lại')
        self.assertEqual(compare(third,'main',1,3),{})
        third['history'][0]['by']='x'
        with self.assertRaises(ValueError):check(third)
    def test_old(self):
        legacy=read(ROOT/'projects/star/registry.json');orig=deepcopy(legacy)
        self.assertEqual(downgrade(migrate(legacy,'QA','upgrade')),orig);self.assertEqual(orig,legacy)
        for p in ['demo/film','ensemble/film','star/gesture']:
            path=ROOT/'projects'/(p+'.json');old=path.read_bytes();plan(read(path));self.assertEqual(old,path.read_bytes())
    def test_30_episodes_24_orders(self):
        text,settings=seq(self.book);rows=select(self.book);orders=set()
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);m=write_series(text,root,'QA',self.book,directions=settings)
            self.assertEqual(len(read(m)['episodes']),30)
            self.assertEqual(run_series(m,root/'out',cancel=lambda:True)['status'],'cancelled')
            for ep in read(m)['episodes']:
                film=read(root/ep['film']);exp=select(self.book,settings[ep['id']]['pins'])
                pinned(plan(film),exp);orders.add(tuple(s['speaker'] for s in film['shots']))
                for s in film['shots']:
                    k=s['speaker'];self.assertEqual(film['identities'][k]['voice'],rows[k]['voice'])
                    self.assertEqual(s['text'],'Chào!')
                    self.assertEqual(plan(film)['cast'][k],actor(exp[k]['look']))
            self.assertEqual(len(orders),24)
    def test_20_conflicts(self):
        rows=downgrade(self.book)
        for k in rows:
            other=next(x for x in rows if x!=k)
            ref=select(self.book)[other]['passport']['references'][0]
            cases=[dict(aliases=[rows[other]['name'].upper()]),dict(name=rows[other]['name']),dict(aliases=['  '+rows[k]['name']+' ']),dict(references=[ref])]
            for patch in cases:
                with self.subTest(k=k,patch=list(patch)),self.assertRaises(ValueError):
                    operations(dict(op='edit',id=k,patch=patch,book=self.book,by='QA',reason='conflict'))
            with self.subTest(k=k,case='multi'),self.assertRaises(ValueError):
                reference(base64.b64decode(ref['bytes']),'group.png','QA',None,2)
    def test_40_preflight(self):
        rows=select(self.book);text='\n'.join(r['name']+': A' for r in rows.values())
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);m=write_series(text,root,'Test',self.book)
            path=root/'tap-01/film.json';source=read(path)
            for k in rows:
                other=next(x for x in rows if x!=k)
                for f in ('id','voice','image','rig','alias','variant','missing','revision','generator','lock'):
                    film=deepcopy(source);meta=film['identities'][k];ps=meta['passport']
                    if f=='id':ps['character_id']=other
                    if f=='voice':meta['voice']=rows[other]['voice']
                    if f=='image':ps['references'][0]['bytes']=rows[other]['passport']['references'][0]['bytes']
                    if f=='rig':ps['rig']='robot'
                    if f=='alias':meta['aliases']=['X']
                    if f=='variant':meta['appearance_variant']='rain'
                    if f=='missing':del film['identities'][k]
                    if f=='revision':ps['revision']=9
                    if f=='generator':ps['generator']='unknown'
                    if f=='lock':del meta['lock']
                    film['cast_lock']=fingerprint(film['identities'])
                    atomic_json(path,film)
                    with self.subTest(k=k,f=f),self.assertRaises(ValueError):run_series(m,root/'out',cancel=lambda:True)
                    self.assertFalse((root/'out').exists())
    def test_cli_stdio(self):
        rows=select(self.book)
        f=prepare('Mây: A\nLinh: B','t',rows)[1][0][1]
        payload=dict(film=f,book=self.book);request=dict(op='verify',**payload)
        expected=operations(request)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'input.json';atomic_json(p,request)
            self.assertEqual(json.loads(subprocess.check_output([sys.executable,'-m','studio.vault',str(p)])),expected)
        self.assertEqual(asyncio.run(client('verify_character',payload)),expected)
    def test_strip(self):
        from studio.projects import Projects
        f=prepare('Mây: A','X',self.book)[1][0][1]
        with tempfile.TemporaryDirectory() as d:
            p=Projects(d);k=p.save(f);del f['identities'];del f['cast_lock']
            with self.assertRaises(ValueError):p.save(f,k)
    def test_relock(self):
        f=prepare('Mây: A','X',self.book)[1][0][1]
        alt=operations(dict(op='edit',book=self.book,id='main',patch=dict(voice='x'),by='QA',reason='new'))
        changed=adopt(f,alt['records'])
        with self.assertRaises(ValueError):pinned(plan(changed),select(self.book))
