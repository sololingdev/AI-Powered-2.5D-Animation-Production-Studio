"""Compare real textures and Blender instance bindings across two outfit variants."""
import sys,subprocess,json
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from studio.vault import *
from studio.production import sha,run_series
from studio.series import write_series
from studio.director import read
import may
out=root/'build/wardrobe';folder=root/'projects/wardrobe'
if not (folder/'cast.json').exists():
    rows=read(root/'projects/star/registry.json')
    book=migrate(rows,'May Studio','Giữ bản v3.0')
    book=operations(dict(op='variant',book=book,id='main',variant='rain',patch={'outfit':'coat-1','fabric':'#4288d5'},by='May Studio',reason='Áo đi mưa'))['book']
    atomic_json(folder/'cast.json',book)
    (folder/'story.txt').write_text('## Tập 1\n# Hội đèn\nMây: Chào Linh!\nLinh: Chào cậu!\n## Tập 2\n# Rừng đêm\nLinh: Kìa!\nMây: Áo mới!',encoding='utf8')
    atomic_json(folder/'directions.json',{f'tap-0{i}':dict(fps=12,music_level=0,shots={'1':{'duration':.55},'2':{'duration':.72}},pins={'main':{'revision':2,'variant':tag}}) for i,tag in [(1,'base'),(2,'rain')]})
book=read(folder/'cast.json')
m=write_series((folder/'story.txt').read_text(encoding='utf8'),out,'Hai bộ đồ',book,directions=read(folder/'directions.json'))
results=run_series(m,out/'videos','draft',6)
data=[]
for ep in results['episodes']:
    d=root/'build'/ep['key'];cfg=read(d/'timeline.json')
    subprocess.run([may.blender(),'-b',str(d/'film.blend'),'-t','2','--python-exit-code','1','-P',str(root/'qa/inspect_blend.py'),'--',str(d/'timeline.json')],check=True)
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(d/'video.mp4'),'-f','null','-'],check=True)
    data.append({k:{**{p.name:sha(p) for p in (d/'parts'/k).glob('*.png')},'voice':v['voice'],'variant':v['appearance_variant']} for k,v in cfg['identities'].items()})
a,b=data
assert a['Role2']==b['Role2']
assert a['main']['head.png']==b['main']['head.png'] and a['main']['body.png']!=b['main']['body.png'] and a['main']['voice']==b['main']['voice']
atomic_json(out/'results.json',dict(status='PASS',episodes=data))
print('Wardrobe, voice, embedded images: PASS')
