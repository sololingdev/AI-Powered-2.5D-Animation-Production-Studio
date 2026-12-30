"""Portable per-series cast. Lock the resolved appearance, voice and traits."""
import copy, hashlib, json, re, unicodedata
from .catalog import PALETTES,HAIR,SHAPES
from .projects import atomic_json

def norm(s):
    s=' '.join(unicodedata.normalize('NFC',s).casefold().split())
    if not s or len(s)>60: raise ValueError('Tên vai trống hoặc quá dài')
    return s

def appearance(r):
    from .design import FIELDS
    return {k:v for k,v in r.items() if k not in FIELDS or v!=FIELDS[k][0]}

def fingerprint(obj):
    return hashlib.sha256(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def make(name):
    n=norm(name); h=fingerprint(n); k=int(h[:8],16)
    key={'mây':'main','linh':'Role2'}.get(n,'C'+h[:16])
    j={'main':0,'Role2':1}.get(key,k)
    if key not in ('main','Role2'):
        from .design import FACES,STYLES,CLOTHES,EXTRAS,BODIES
        def choose(items,i):return items[int(h[i:i+6],16)%len(items)]
        return key,dict(name=' '.join(unicodedata.normalize('NFC',name).split()),aliases=[],voice=key,traits=[],look=dict(
            palette=choose(list(PALETTES),0),shape=choose(FACES,6),hair=choose(STYLES,12),outfit=choose(CLOTHES,18),
            accessory=choose(EXTRAS,24),body=choose(BODIES,30),size=round(.87+.02*(k%10),2)))
    return key,dict(name={'main':'Mây','Role2':'Linh'}[key],aliases=[],voice=key,traits=[],look=dict(
        palette=list(PALETTES)[j%4],shape=SHAPES[j%3],hair=HAIR[(j if j<2 else j//3)%3],size=.9 if j%2 else 1))

class Registry:
    def __init__(self,records=None,frozen=False):
        from .director import actor
        self.records=copy.deepcopy(records or {})
        self.lookup={};self.frozen=frozen
        for key,row in self.records.items():
            if not re.fullmatch('[a-zA-Z][a-zA-Z0-9_-]{0,30}',key) or key.lower() in map(str.lower,self.records.keys()-{key}):raise ValueError('ID trùng hoặc sai')
            from .design import FIELDS
            if key.casefold()=='main' and key!='main':raise ValueError('ID main viết thường')
            if set(row['look'])-set(FIELDS)-{'colors','shape','hair','palette','size'}:raise ValueError('Thuộc tính ngoại hình lạ')
            for k in ['aliases','traits']:
                if not isinstance(row.get(k,[]),list) or not all(isinstance(x,str) for x in row.get(k,[])):raise ValueError('Danh sách không hợp lệ')
            if 'lock' in row:raise ValueError('Dùng registry.json gốc')
            actor(row['look'])
            if not isinstance(row.get('voice'),str) or not row['voice'].strip():raise ValueError('Thiếu mã giọng')
            for label in [row['name'],*row.get('aliases',[])]:
                n=norm(label)
                if n in self.lookup:raise ValueError('Bí danh bị trùng: '+label)
                self.lookup[n]=key
    def resolve(self,label):
        n=norm(label)
        if n not in self.lookup:
            if self.frozen:raise ValueError('Vai lạ trong danh sách đã khóa: '+label)
            key,r=make(label)
            if key in self.records:raise ValueError('Trùng ID: '+key)
            self.records[key]=r;self.lookup[n]=key
        return self.lookup[n]
    def save(self,path):atomic_json(path,self.records)
    def bind(self,film,ids):
        from .director import actor
        ids=sorted(set(ids))
        film.pop('cast_lock',None)
        film['identities']={}
        for key in ids:
            r=copy.deepcopy(self.records[key])
            if key=='main':
                from .design import FIELDS
                for field in (*FIELDS,'colors','shape','hair','palette','size'):film.pop(field,None)
                film.update(r['look'])
            else:film.setdefault('actors',{})[key]=r['look']
            meta={k:v for k,v in r.items() if k!='look'}
            meta['lock']=fingerprint([key,appearance(actor(r['look'])),meta])
            film['identities'][key]=meta
        if any('passport' in v for v in film['identities'].values()):
            film['cast_lock']=fingerprint(film['identities'])
        return film

def verify(cfg,known=None):
    known={} if known is None else known
    profiles=cfg.get('identities',{})
    if 'cast_lock' in cfg or any('passport' in v for v in profiles.values()):
        if not profiles or cfg.get('cast_lock')!=fingerprint(profiles):raise ValueError('Mất khóa nhân vật hoặc sai hồ sơ')
    images=set()
    for key,r in cfg.get('identities',{}).items():
        meta={k:v for k,v in r.items() if k!='lock'}
        h=fingerprint([key,appearance(cfg['cast'][key]),meta])
        stable=h
        if 'passport' in meta:
            from .vault import check_passport
            stable=check_passport(key,meta,cfg['cast'][key])
            for ref in meta['passport']['references']:
                token=ref['sha256'],tuple(ref['crop'])
                if token in images:raise ValueError('Trùng ảnh giữa các vai')
                images.add(token)
        if h!=r.get('lock') or known.setdefault(key,stable)!=stable:raise ValueError('Hồ sơ thay đổi: '+key)
        for name in [r['name'],*r.get('aliases',[])]:
            if known.setdefault('@'+norm(name),key)!=key:raise ValueError('Tên vai trùng: '+name)
    if cfg.get('identities'):
        for s in cfg['shots']:
            for a in [s,*s.get('companions',[])]:
                if a['actor'] not in cfg['identities']:raise ValueError('Vai chưa đăng ký: '+a['actor'])
