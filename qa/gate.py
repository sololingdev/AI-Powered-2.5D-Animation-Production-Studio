"""Mandatory regression + real Blender/FFmpeg smoke. Run per milestone."""
import json, subprocess, sys, time, os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import may
from studio.director import dump
from studio import post
version=sys.argv[1]
(ROOT/'qa'/f'{version}.json').unlink(missing_ok=True)
data=json.loads(Path(sys.argv[2]).read_text()) if len(sys.argv)>2 else {'title':'Cổng kiểm thử','fps':12,'beat':False,'music':'','shots':[{'text':'Xin chào','duration':.4,'set':'studio','emotion':'joy'}]}
start=time.monotonic()
subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=ROOT,check=True)
if version!='v1.1':subprocess.run([sys.executable,'qa/editor_http.py'],cwd=ROOT,check=True)
src=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ROOT/'build'/'gate-inputs'/version/'film.json'
if len(sys.argv)<=2:src.parent.mkdir(parents=True,exist_ok=True);dump(src,data)
dest=may.pipeline(src,'render','draft',threads=4)
subprocess.run(['ffmpeg','-v','error','-i',str(dest/'video.mp4'),'-f','null','-'],check=True)
meta=json.loads((dest/'qa.json').read_text());assert all((dest/k).is_file() for k in ['film.blend','video.mp4','storyboard.jpg','cover.jpg','captions.srt'])
cfg=json.loads((dest/'timeline.json').read_text());assert all(post.valid(post.frame(dest,i),cfg['resolution']) for i in range(1,cfg['frames']+1))
if version not in ('v1.1','v1.2'):
    subprocess.run([may.blender(),'-b',str(dest/'film.blend'),'-t','2','--python-exit-code','1','-P',str(ROOT/'qa/inspect_blend.py'),'--',str(dest/'timeline.json')],check=True)
if version=='v1.1':
    p=post.frame(dest,2);payload=p.read_bytes();p.unlink()
    from PIL import Image,ImageChops
    from io import BytesIO
    assert may.pipeline(src,'render','draft',threads=4)==dest
    assert ImageChops.difference(Image.open(BytesIO(payload)).convert('RGB'),Image.open(p).convert('RGB')).getbbox() is None
report={'version':version,'status':'PASS','elapsed_seconds':round(time.monotonic()-start,2),'frames':cfg['frames'],'shots':len(cfg['shots']),'resolution':cfg['resolution'],'video':meta,'cache':dest.name,'scope':'Linux Blender 4.3.2, FFmpeg; draft smoke + cumulative unittest'}
dump(ROOT/'qa'/f'{version}.json',report)
print(json.dumps(report,ensure_ascii=False))
