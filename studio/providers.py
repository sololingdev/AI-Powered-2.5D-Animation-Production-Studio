"""Import data without executing shell text. Credentials are environment references only."""
import json,os,shlex,re,urllib.request,urllib.parse
from pathlib import Path
from .director import ROOT,read
from .projects import atomic_json
def parse(raw):
    if isinstance(raw,str) and raw.strip().startswith('curl '):
        args=shlex.split(raw.replace('\\\n',' '));url=next((x for x in args if x.startswith(('https://','http://'))),'')
        body=next((args[i+1] for i,v in enumerate(args[:-1]) if v in ('-d','--data','--data-raw','--json')),'{}')
        raw={'url':url,'model':json.loads(body).get('model','')}
    elif isinstance(raw,str):raw=json.loads(raw)
    if 'openapi' in raw or 'swagger' in raw:
        base=raw['servers'][0]['url'] if 'servers' in raw else 'https://'+raw['host']+raw.get('basePath','')
        routes=[p for p,m in raw['paths'].items() if 'post' in m and '{' not in p]
        if len(routes)!=1:raise ValueError('Cần đúng một đường dẫn POST JSON tĩnh')
        raw={'url':base.rstrip('/')+routes[0],'mode':'json'}
    url=raw['url'];u=urllib.parse.urlsplit(url)
    if not u.hostname or u.username or u.password or u.query or u.fragment or not (u.scheme=='https' or u.scheme=='http' and u.hostname in ('localhost','127.0.0.1','::1')):raise ValueError('Cần HTTPS hoặc localhost, không kèm khóa trong URL')
    key=raw.get('key_env','MAY_AI_KEY')
    if not re.fullmatch('[A-Z][A-Z0-9_]{1,63}',key) or raw.get('mode','chat') not in ('chat','json','tts'):raise ValueError('Sai kiểu API hoặc tên biến khóa')
    return dict(url=url,key_env=key,model=str(raw.get('model','')),mode=raw.get('mode','chat'))
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**kw):return None
def invoke(config,body):
    p=parse(config);headers={'Content-Type':'application/json'}
    key=os.getenv(p['key_env'])
    if key:headers['Authorization']='Bearer '+key
    r=urllib.request.Request(p['url'],json.dumps(body).encode(),headers)
    with urllib.request.build_opener(NoRedirect).open(r,timeout=60) as res:
        buf=res.read(24*1024**2+1)
        if len(buf)>24*1024**2:raise ValueError('Phản hồi quá lớn')
        return buf if p['mode']=='tts' else json.loads(buf)
def profiles():
    p=ROOT/'providers.local.json'
    return read(p) if p.exists() else {}
def save(name,raw):
    if not re.fullmatch('[A-Za-z][A-Za-z0-9_]{0,31}',name):raise ValueError('Tên API không hợp lệ')
    d=profiles();d[name]=parse(raw);atomic_json(ROOT/'providers.local.json',d)
    return d[name]
def request_chat(names,messages):
    from .director import read
    table=profiles();errors=[]
    for n in names:
        p=table[n]
        if p['mode']!='chat':raise ValueError('Cần cấu hình chat')
        try:
            r=invoke(p,dict(messages=messages,model=p['model']))
            content=r['choices'][0]['message']['content']
            if 'usage' in r:
                (ROOT/'build').mkdir(exist_ok=True)
                with (ROOT/'build/usage.jsonl').open('a') as f:f.write(json.dumps([n,r['usage']])+'\n')
            return content
        except (OSError,ValueError,KeyError,IndexError) as e:errors.append(n+' '+type(e).__name__)
    raise RuntimeError(', '.join(errors))
