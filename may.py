"""Mây 2.5D. Windows: py may.py ui  |  python may.py render projects/demo/film.json"""
import sys,os,argparse,subprocess,shutil,json,hashlib,glob,math,time
from pathlib import Path
from studio.director import ROOT,plan,read,direct,ai,dump
from studio import puppet,audio,post
from studio.cache import locked
from studio.projects import atomic_json
DEMO=ROOT/'projects/demo/film.json'
SIZES={'draft':(288,1),'preview':(432,2),'demo':(540,4),'hd':(720,6),'full':(1080,10)}
def blender():
    options=[os.environ.get('BLENDER_BIN'),shutil.which('blender'),*sorted(glob.glob('C:/Program Files/Blender Foundation/Blender */blender.exe'),reverse=True),'/Applications/Blender.app/Contents/MacOS/Blender']
    return next((str(v) for v in options if v and Path(v).is_file()),None)
def doctor():
    import PIL,numpy
    print('Python',sys.version.split()[0],'Pillow',PIL.__version__,'numpy',numpy.__version__)
    ok=True
    for key,path in [('blender',blender()),('ffmpeg',shutil.which('ffmpeg')),('ffprobe',shutil.which('ffprobe'))]:
        if not path:print('Thiếu',key);ok=False;continue
        print(path,subprocess.check_output([path,'--version' if key=='blender' else '-version'],text=True).splitlines()[0])
    if not ok:raise RuntimeError('Kiểm tra README.md')
def resolve(src,quality='preview',fit=False):
    data=read(src) if src.suffix.lower()=='.json' else direct(src.read_text(encoding='utf-8-sig'))
    if fit and data.get('voice'):
        seconds=len(audio.decode(src.parent/data['voice']))/audio.SR
        total=sum(s.get('duration',2) for s in data['shots'])
        for s in data['shots']:s['duration']=s.get('duration',2)*seconds/total
        data['beat']=False
    cfg=plan(data);w,samples=SIZES[quality];h=w*16//9
    cfg.update(resolution={'9:16':[w,h],'16:9':[h,w],'1:1':[w,w]}[cfg['format']],samples=samples)
    return cfg
def build_id(cfg,src):
    h=hashlib.sha256(json.dumps(cfg,sort_keys=True,ensure_ascii=False).encode())
    for p in sorted((ROOT/'studio').glob('*.py'))+[Path(__file__),ROOT/'assets/audio/moon.wav',ROOT/'assets/audio/foley.wav',ROOT/'assets/fonts/Nunito_700Bold.ttf']:
        h.update(p.read_bytes())
    for k in ('voice','words','phonemes','music'):
        if cfg.get(k) and cfg[k]!='@moon':
            with (src.parent/cfg[k]).open('rb') as f:
                while chunk:=f.read(2**18):h.update(chunk)
    return h.hexdigest()[:14]
def runlog(args,folder,log):
    with (folder/log).open('a',encoding='utf8') as fh:
        p=subprocess.run(args,stdout=fh,stderr=subprocess.STDOUT)
    if p.returncode:raise RuntimeError(f"Xem {folder/log}\n"+(folder/log).read_text(errors='replace')[-1100:])
def pipeline(src,task,quality='preview',fit=False,threads=0,notify=print):
    src=Path(src).resolve();cfg=resolve(src,quality,fit)
    dest=ROOT/'build'/build_id(cfg,src)
    dest.mkdir(exist_ok=True,parents=True);(dest/'frames').mkdir(exist_ok=True)
    with locked(dest):
        return _pipeline_locked(src,cfg,dest,task,threads,notify)
def _pipeline_locked(src,cfg,dest,task,threads,notify):
    notify(str(dest))
    editable={k:v for k,v in cfg.items() if k not in ['seconds','frames','resolution','cast','samples']}
    for name in ('music','voice','words','phonemes'):
        if editable.get(name) and editable[name]!='@moon':
            editable[name]=os.path.relpath(src.parent/editable[name],dest) if src.drive==dest.drive else str(src.parent/editable[name])
    atomic_json(dest/'plan.json',editable)
    if task=='plan':return dest
    app=blender()
    if not app:raise RuntimeError('Cần Blender. Cấu hình BLENDER_BIN.')
    blend=dest/'film.blend'
    ready=dest/'build-ready.json'
    if not (blend.is_file() and blend.stat().st_size>0 and ready.is_file() and all((dest/k).is_file() for k in ('timeline.json','mix.wav','captions.srt'))):
        ready.unlink(missing_ok=True)
        blend.unlink(missing_ok=True)
        for p in (dest/'frames').glob('f_*.png'):p.unlink()
        notify('Vẽ nhân vật, trộn âm thanh và dựng rig…')
        puppet.generate(dest/'parts',cfg['cast'])
        from studio.portrait import apply
        apply(dest/"parts",cfg)
        audio.mix(cfg,src.parent,dest);post.subs(cfg,dest)
        if cfg.get('backdrop'):
            from studio.reference import bake
            bake(cfg['backdrop'],dest/'parts')
        atomic_json(dest/'timeline.json',cfg)
        runlog([app,'-b','--factory-startup','-t',str(threads),'--python-exit-code','1','-P',str(ROOT/'studio/scene.py'),'--',str(dest)],dest,'build.log')
        if not blend.is_file() or not blend.stat().st_size:raise RuntimeError('Blender không tạo film.blend')
        atomic_json(ready,{'frames':cfg['frames']})
    if task=='build':return dest
    cfg=read(dest/'timeline.json')
    n=cfg['frames'];mids=[post.mid(s) for s in cfg['shots']]
    def render(indices):
        missing=[i for i in indices if not post.valid(post.frame(dest,i),cfg['resolution'])]
        if not missing:return
        notify(f'Render {len(missing)} khung hình…')
        args=[app,'-b',str(blend),'-t',str(threads),'-o','//frames/f_####','-F','PNG']
        for i in range(0,len(missing),600):
            part=missing[i:i+600]
            runlog(args+['-f',','.join(map(str,part))],dest,'render.log')
        if not all(post.valid(post.frame(dest,i),cfg['resolution']) for i in missing):raise RuntimeError('Thiếu frame. Chạy lại cùng lệnh để tiếp tục.')
    render(mids);post.board(cfg,dest);notify(str(dest/'storyboard.jpg'))
    if task=='preview':return dest
    render(range(1,n+1));notify('Đang ghép video và kiểm tra luồng âm thanh…')
    post.export(cfg,dest);notify(str(dest/'video.mp4'))
    return dest
def main():
    ap=argparse.ArgumentParser(description='Mây • Hoạt hình 2.5D')
    ap.add_argument('command',choices=['doctor','ui','plan','preview','build','render','batch','series','ai','screenplay','classic','classic-preview','voices','gallery','reference'])
    ap.add_argument('source',nargs='?',default=str(DEMO))
    ap.add_argument('--quality',choices=SIZES,default='preview')
    ap.add_argument('--vision')
    ap.add_argument('--registry',type=Path)
    ap.add_argument('--threads',type=int,default=0)
    ap.add_argument('--fit-voice',action='store_true')
    ap.add_argument('--out',type=Path)
    ap.add_argument('--produce',action='store_true',help='Dùng với ai để dựng luôn MP4')
    a=ap.parse_args();cmd=a.command
    if cmd=='reference':
        from studio.reference import inspect
        if not a.out or a.out.exists():ap.error('Cần --out file mới')
        return atomic_json(a.out,inspect(a.source,a.vision))
    if cmd=='doctor':return doctor()
    if cmd=='series':
        from studio.production import run_series
        if not a.out:ap.error('series cần --out THU_MUC')
        if not 0<=a.threads<=1024:ap.error('threads 0–1024')
        return run_series(a.source,a.out,a.quality,a.threads)
    if cmd.startswith('classic'):
        from studio.classic import classic
        return classic(a.quality,a.threads,cmd=='classic-preview')
    if cmd=='ui':
        from studio.web import serve
        return serve()
    if cmd in ['ai','screenplay','voices','gallery']:
        if cmd=='gallery':
            from studio.gallery import gallery
            return gallery()
        if not a.out:ap.error('Hãy chỉ định --out')
        if a.out.exists():raise FileExistsError(a.out)
        a.out.parent.mkdir(parents=True,exist_ok=True)
        if cmd in ('ai','screenplay'):
            if cmd=='screenplay':
                from studio.screenplay import screenplay
                from studio.registry import Registry
                from studio.vault import FORMAT,select
                rows=read(a.registry) if a.registry and a.registry.exists() else None
                r=Registry(select(rows) if rows and rows.get('format')==FORMAT else rows,rows is not None)
                from studio.reference import document
                data=screenplay(document(a.source),registry=r)
                if a.registry and not a.registry.exists():r.save(a.registry)
            else:data=ai(a.source)
            plan(data);dump(a.out,data);print(a.out)
            if a.produce:pipeline(a.out,'render',a.quality,False,a.threads)
            return
        # Fish Audio is opt-in, never called by the offline renderer.
        tts=ROOT/'legacy/2.5D_scripts/tools/fish_tts.py'
        if not os.getenv('FISH_API_KEY') or not os.getenv('FISH_VOICE_ID'):raise ValueError('Cần FISH_API_KEY và FISH_VOICE_ID')
        path=Path(a.source);texts=resolve(path)['shots']
        subprocess.run([sys.executable,str(tts),' '.join(s['text'] for s in texts),'-o',str(a.out)],check=True)
        return
    if not 0<=a.threads<=1024:ap.error('threads 0–1024')
    files=sorted(Path(a.source).glob('*/film.json')) if cmd=='batch' else [Path(a.source)]
    if not files:raise ValueError('Không thấy thư mục con chứa film.json')
    for f in files:pipeline(f,'render' if cmd=='batch' else cmd,a.quality,a.fit_voice,a.threads)
if __name__=='__main__':
    try:main()
    except Exception as e:print('Lỗi:',e,file=sys.stderr);sys.exit(1)
