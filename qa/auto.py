"""No direction files, no voice profiles, one TXT input, two actual MP4s + recovery."""
from pathlib import Path
import sys,tempfile,subprocess, json
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from studio.production import run_series
from studio.director import read
from studio.projects import atomic_json
(root/'build').mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(dir=root/'build') as d:
    base=Path(d);src=base/'input.txt';out=base/'out'
    src.write_text('# Rừng đêm\nMây: Xin chào!\nLinh: Đừng lo.\nLinh: Nhìn kìa!\nMây: Vui quá!',encoding='utf8')
    subprocess.run([sys.executable,'-m','studio.series','--input',str(src),'--out',str(out),'--limit','2','--quality','draft','--produce','--threads','6'],check=True,cwd=root)
    dst=out/'videos'
    report=read(dst/'series-report.json')
    assert [e['status'] for e in report['episodes']]==['complete','complete']
    a,b=[read(dst/i/'plan.json') for i in ['tap-01','tap-02']]
    assert a['identities']==b['identities']
    assert a['shots'][0]['actor']=='main' and b['shots'][0]['actor']=='Role2'
    (dst/'tap-02/video.mp4').write_bytes(b'damaged QA copy')
    again=run_series(out/'series.json',dst,'draft',6)
    assert [e['status'] for e in again['episodes']]==['skipped','complete']
    for i in ['tap-01','tap-02']:
        subprocess.run(['ffmpeg','-xerror','-v','error','-i',str(dst/i/'video.mp4'),'-f','null','-'],check=True)
    atomic_json(root/'qa/v3/auto.json',dict(status='PASS',first=report['episodes'],after_damage=again['episodes']))
print('TXT only, real MP4 x2, one repaired: PASS')
