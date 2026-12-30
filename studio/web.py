"""Local editor, validated project and media storage, single worker, token-protected writes."""
import json, mimetypes, secrets, webbrowser, threading, urllib.parse, time, base64, re, hashlib
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from .director import ROOT,read,plan,direct,dump
from .catalog import *
from .acting import ALL as MOODS
from .projects import Projects, atomic_json
TOKEN=secrets.token_urlsafe(24)
state={'busy':False,'message':'Sẵn sàng'};results={};lock=threading.Lock()
cancel_event=threading.Event()
MEDIA={'voice':{'.wav','.mp3','.m4a','.ogg','.flac'},'music':{'.wav','.mp3','.m4a','.ogg','.flac'},'words':{'.json'},'phonemes':{'.json'}}
def store():return Projects(ROOT/'projects'/'saved')
def safe_project(project,project_id=None):
    plan(project);data=json.loads(json.dumps(project))
    for kind,extensions in MEDIA.items():
        value=data.get(kind)
        if not value or (kind=='music' and value=='@moon'):continue
        if not project_id or not isinstance(value,str) or not re.fullmatch(r'media/'+kind+r'\.[a-z0-9]+',value) or Path(value).suffix not in extensions:
            raise ValueError('Hãy nhập '+kind+' qua thư viện của dự án')
        path=store().path(project_id).parent/value
        if not path.is_file():raise ValueError('Thiếu '+kind)
        data[kind]=str(path.resolve())
    return data
def launch(project,task,quality,project_id=None):
    import may
    try:
        src=ROOT/'build'/'ui'/secrets.token_hex(6)/'film.json'
        src.parent.mkdir(parents=True,exist_ok=True);dump(src,safe_project(project,project_id))
        def report(msg):state.update(message=msg)
        path=may.pipeline(src,task,quality,False,0,report)
        results.clear()
        for k in ['storyboard.jpg','video.mp4','cover.jpg','captions.srt','film.blend']:
            if (path/k).is_file():results[k]=path/k
        if (path/'timeline.json').is_file():
            from .post import mid,frame
            for shot in read(path/'timeline.json')['shots']:
                f=frame(path,mid(shot))
                if f.is_file():results[f"scene-{shot['index']}.png"]=f
        state.update(message='Đã xuất tại '+str(path),files=[k for k in results if not k.startswith('scene-')],scenes=[k for k in results if k.startswith('scene-')],version=time.time_ns())
    except Exception as exc:state.update(message='Lỗi • '+str(exc))
    finally:state.update(busy=False)
def launch_series(ids,title,quality):
    from .production import run_series
    try:
        sid=hashlib.sha256(json.dumps([title,ids],ensure_ascii=False).encode()).hexdigest()[:16]
        source=ROOT/'build'/'series'/sid;source.mkdir(parents=True,exist_ok=True);eps=[]
        for index,pid in enumerate(ids,1):
            data=safe_project(store().load(pid),pid)
            path=source/f'tap-{index:02}.json';atomic_json(path,data);eps.append({'id':f'tap-{index:02}','film':path.name})
        manifest=source/'series.json';atomic_json(manifest,{'title':title,'episodes':eps})
        folder=ROOT/'exports'/sid
        report=run_series(manifest,folder,quality,notify=lambda msg:state.update(message=msg),cancel=cancel_event.is_set)
        results.clear()
        for e in report['episodes']:
            if e['status'] in ('complete','skipped'):
                for fn in ('video.mp4','cover.jpg','captions.srt','film.blend'):
                    path=folder/e['id']/fn
                    if path.is_file():results[e['id']+'-'+fn]=path
        results['series-report.json']=folder/'series-report.json'
        state.update(message=('Hoàn thành series' if report['status']=='complete' else 'Đã dừng sau tập hiện tại')+' • '+str(folder),files=list(results),scenes=[],version=time.time_ns())
    except Exception as exc:state.update(message='Lỗi series • '+str(exc))
    finally:state.update(busy=False,queue=False)
class Handler(BaseHTTPRequestHandler):
    def send(self,data,status=200,mime='application/json; charset=utf-8'):
        if not isinstance(data,bytes):data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status);self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; img-src 'self' data: blob:; media-src 'self' blob:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; frame-ancestors 'none'")
        self.end_headers();self.wfile.write(data)
    def allowed(self):return self.headers.get('Host')==f'127.0.0.1:{self.server.server_port}'
    def stream(self,path):
        # Stream large files, including browser byte-range seeking.
        size=path.stat().st_size;start=0;end=size-1;status=200
        spec=self.headers.get('Range')
        if spec:
            m=re.fullmatch(r'bytes=(\d+)-(\d*)',spec)
            if not m:return self.send({},416)
            start=int(m[1]);end=min(end,int(m[2])) if m[2] else end
            if start>end:return self.send({},416)
            status=206
        self.send_response(status);self.send_header('Content-Type',mimetypes.guess_type(path.name)[0] or 'application/octet-stream')
        self.send_header('Content-Length',str(end-start+1));self.send_header('Accept-Ranges','bytes')
        if status==206:self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
        self.end_headers()
        with path.open('rb') as f:
            f.seek(start);left=end-start+1
            while left:
                chunk=f.read(min(left,65536))
                if not chunk:break
                try:self.wfile.write(chunk)
                except (BrokenPipeError,ConnectionResetError):break
                left-=len(chunk)
    def do_GET(self):
        if not self.allowed():return self.send({},403)
        p=urllib.parse.urlparse(self.path).path
        if p=='/':return self.send((ROOT/'studio/editor.html').read_text(encoding='utf8').replace('SESSION_KEY',TOKEN).encode(),mime='text/html; charset=utf-8')
        if p=='/cast':return self.send((ROOT/'studio/cast.html').read_text(encoding='utf8').replace('SESSION_KEY',TOKEN).encode(),mime='text/html; charset=utf-8')
        if p=='/cast-sample':return self.send(read(ROOT/'projects/star/registry.json'))
        if p=='/init':return self.send(dict(demo=read(ROOT/'projects/demo/film.json'),moods={k:v[0] for k,v in MOODS.items()},poses=list(POSES),sets=SETS,styles=FIELDS,props=PROPS,actions=ACTIONS,cameras=CAMS,cuts=CUTS,cues=CUES,palettes=PALETTES,defaults=SHOT,shapes=SHAPES,hair=HAIR))
        if p=='/state':return self.send(state.copy())
        if p[1:] in results:return self.stream(results[p[1:]])
        if p[1:] in {n+'.png' for n in MOODS}:return self.send((ROOT/'assets/gallery'/p[1:]).read_bytes(),mime='image/png')
        if p=='/font.ttf':return self.send((ROOT/'assets/fonts/Nunito_700Bold.ttf').read_bytes(),mime='font/ttf')
        self.send({},404)
    def do_POST(self):
        if not self.allowed() or self.headers.get('X-May')!=TOKEN:return self.send({},403)
        try:
            n=int(self.headers.get('Content-Length',0))
            limit=48*1024*1024
            if not 0<n<=limit:raise ValueError('Dữ liệu quá lớn')
            data=json.loads(self.rfile.read(n))
            if self.path=='/portrait':
                from .portrait import operations
                return self.send(operations(data))
            if self.path=='/vault':
                from .vault import operations
                return self.send(operations(data))
            if self.path=='/reference':
                from .reference import inspect,apply
                from tempfile import TemporaryDirectory
                with TemporaryDirectory() as d:
                    p=Path(d)/('input'+Path(data['name']).suffix)
                    p.write_bytes(base64.b64decode(data['data'],validate=True))
                    ref=inspect(p)
                    if 'text' in ref:return self.send({'text':ref['text']})
                    return self.send({'film':apply(data['film'],ref,data['mode'])})
            if self.path=='/registry':
                from .registry import Registry
                from .director import actor
                film=data['film'];records={}
                for k,entry in data['people'].items():
                    records[k]={**entry,'look':actor(film if k=='main' else film['actors'][k])}
                result=Registry(records).bind(film,records)
                plan(result)
                return self.send({'film':result,'records':records})
            if self.path=='/split':
                from .series import prepare,from_topic
                text=data['text'];records=data.get('records')
                if data.get('topic'):text=from_topic(text,data.get('providers'),records)
                reg,films=prepare(text,data['title'][:80],records,int(data['limit']))
                if len(films)>30:raise ValueError('Giao diện hỗ trợ 30 tập mỗi lần')
                ids=[store().save(film) for _,film,_ in films]
                return self.send(dict(ids=ids,records=reg.records,checks=[m for _,_,m in films]))
            if self.path=='/direct':
                if data.get('mode')=='screenplay':
                    from .screenplay import screenplay
                    return self.send(screenplay(data['text'],registry=__import__('studio.registry',fromlist=['Registry']).Registry(data.get('records'),bool(data.get('records')))))
                return self.send(direct(data['text']))
            if self.path=='/provider':
                from .providers import save,profiles,invoke
                if data.get('raw'):return self.send(save(data['name'],data['raw']))
                if data.get('probe'):
                    p=profiles()[data['probe']]
                    return self.send({'response':invoke(p,{'model':p['model'],'messages':[{'role':'user','content':'OK'}]})})
                return self.send(profiles())
            if self.path=='/ai':
                from .director import ai
                return self.send(ai(data['topic'],data.get('providers')))
            if self.path=='/projects':return self.send({'projects':store().list()})
            if self.path=='/open':return self.send({'film':store().load(data['id'])})
            if self.path=='/save':
                if data.get('id'):safe_project(data['film'],data['id'])
                else:safe_project(data['film'])
                return self.send({'id':store().save(data['film'],data.get('id'))})
            if self.path=='/dub':
                from .booth import dub
                if state['busy']:raise ValueError('Chờ render hoàn tất')
                return self.send(dub(data,store(),MEDIA))
            if self.path=='/media':
                if state['busy']:raise ValueError('Chờ render hoàn tất')
                pid=data['id'];store().load(pid);kind=data['kind'];ext=Path(data['name']).suffix.lower()
                if kind not in MEDIA or ext not in MEDIA[kind]:raise ValueError('Định dạng media không hỗ trợ')
                raw=base64.b64decode(data['data'],validate=True)
                if not raw or len(raw)>28*1024*1024:raise ValueError('Media rỗng hoặc vượt 28 MB')
                rel=f'media/{kind}{ext}';p=store().path(pid).parent/rel;p.parent.mkdir(exist_ok=True)
                if ext=='.json':json.loads(raw)
                tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_bytes(raw);tmp.replace(p)
                return self.send({'path':rel})
            if self.path=='/cancel-series':
                if state.get('queue'):cancel_event.set()
                return self.send({'ok':True})
            if self.path=='/series':
                ids=data.get('ids');title=data.get('title');quality=data.get('quality')
                if not isinstance(ids,list) or not 1<=len(ids)<=30 or len(ids)!=len(set(ids)) or not isinstance(title,str) or not title.strip() or len(title)>100 or quality not in ['draft','preview','demo','hd','full']:raise ValueError('Series không hợp lệ')
                for pid in ids:safe_project(store().load(pid),pid)
                with lock:
                    if state['busy']:return self.send({'error':'Máy đang dựng phim'},409)
                    cancel_event.clear();state.update(busy=True,queue=True,files=[],scenes=[],message='Đang chuẩn bị series…');results.clear()
                    threading.Thread(target=launch_series,args=(ids,title,quality),daemon=True).start()
                return self.send({'ok':True})
            if self.path!='/run':return self.send({},404)
            project=data['film'];quality=data['quality'];task=data['task'];pid=data.get('id')
            if quality not in ['draft','preview','demo','hd','full'] or task not in ['preview','render']:raise ValueError('Sai tác vụ')
            safe_project(project,pid)
            with lock:
                if state['busy']:return self.send({'error':'Máy đang dựng phim'},409)
                state.update(busy=True,files=[],scenes=[],message='Đang lên lịch…');results.clear()
                threading.Thread(target=launch,args=(project,task,quality,pid),daemon=True).start()
            self.send({'ok':True})
        except Exception as exc:self.send({'error':str(exc)},400)
def serve(port=0,auto=True):
    server=ThreadingHTTPServer(('127.0.0.1',port),Handler)
    addr=f'http://127.0.0.1:{server.server_port}/'
    print('Mây Studio  •  '+addr+'   /   Ctrl+C để dừng',flush=True)
    if auto:webbrowser.open(addr)
    try:server.serve_forever()
    except KeyboardInterrupt:server.server_close()
