"""Real Manuscript -> two pinned films -> Blender/FFmpeg -> verify and resume."""
import sys,json,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from studio.series import write_series,run_series,read,document
from studio.production import sha,valid_episode
from studio.projects import atomic_json
import may
src=root/'projects/star';out=root/'build'/'star-demo'
m=write_series(document(src/'story.txt'),out,'Mây và Linh',read(src/'registry.json'),10,read(src/'directions.json'),src,allow_silent=True)
quality=sys.argv[1] if len(sys.argv)>1 else 'preview'
if '--boards' in sys.argv:
    for ep in read(m)['episodes']:
        print(may.pipeline(out/ep['film'],'preview',quality,threads=8))
    sys.exit()
report=run_series(m,out/'videos',quality,8)
assert len(report['episodes'])==2
checks={};evidence=[];seen={}
for ep in report['episodes']:
    path=out/'videos'/ep['id'];built=root/'build'/ep['key']
    cfg=read(built/'timeline.json')
    assert valid_episode(path,ep['key'],read(path/'receipt.json'))
    subprocess.run(['ffmpeg','-xerror','-v','error','-i',str(path/'video.mp4'),'-f','null','-'],check=True)
    subprocess.run([may.blender(),'-b',str(path/'film.blend'),'-t','2','--python-exit-code','1','-P',str(root/'qa/inspect_blend.py'),'--',str(built/'timeline.json')],check=True)
    for key,r in cfg['identities'].items():
        assets={p.name:sha(p) for p in (built/'parts'/key).glob('*.png')}
        assert len(assets)==6
        item=dict(lock=r['lock'],voice=r['voice'],textures=assets)
        assert checks.setdefault(key,item)==item
    for shot in cfg['shots']:
        if shot.get('silent'):assert not any(cfg['lips'][shot['start']:shot['end']])
        else:assert shot['speaker']=='Role2' and any(cfg['lips'][shot['start']:shot['end']])
    assert may.resolve(path/'plan.json',quality)['frames']==cfg['frames']
    evidence.append(dict(id=ep['id'],first=cfg['shots'][0]['actor'],frames=cfg['frames'],shots=len(cfg['shots']),seconds=cfg['seconds'],resolution=cfg['resolution'],video=sha(path/'video.mp4')))
assert [e['first'] for e in evidence]==['main','Role2']
assert len(checks)==2 and checks['main']['textures']['head.png']!=checks['Role2']['textures']['head.png']
resume=run_series(m,out/'videos',quality,8)
assert all(e['status']=='skipped' for e in resume['episodes'])
atomic_json(root/'qa/v3/demo.json',dict(status='PASS',quality=quality,episodes=evidence,cast=checks,resume='2/2 skipped'))
print('Cross-episode assets, role locks, audio, decode, resume: PASS')
