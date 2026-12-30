"""Real queue: all exports, hash-verified resume, corruption recovery and portable plan."""
import sys,subprocess,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from studio.production import run_series,valid_episode
from studio.director import read,dump,plan
out=ROOT/'build'/'production-e2e'
manifest=ROOT/'projects'/'series'/'series.json'
# Fresh queue to demonstrate complete initial publication.
import shutil
if out.exists():shutil.rmtree(out)
first=run_series(manifest,out,threads=4);assert first['status']=='complete' and len(first['episodes'])==3
assert all(x['status']=='complete' for x in first['episodes'])
for row in first['episodes']:
    folder=out/row['id'];receipt=read(folder/'receipt.json')
    assert valid_episode(folder,row['key'],receipt)
    subprocess.run(['ffmpeg','-v','error','-i',str(folder/'video.mp4'),'-f','null','-'],check=True)
    plan(read(folder/'plan.json'))
assert (out/'tap-03'/'media'/'phonemes.json').is_file()
second=run_series(manifest,out,threads=4);assert all(x['status']=='skipped' for x in second['episodes'])
(out/'tap-02'/'video.mp4').write_bytes(b'QA corruption')
third=run_series(manifest,out,threads=4);assert [x['status'] for x in third['episodes']]==['skipped','complete','skipped']
subprocess.run(['ffmpeg','-v','error','-i',str(out/'tap-02'/'video.mp4'),'-f','null','-'],check=True)
(out/'tap-03'/'media'/'phonemes.json').write_bytes(b'QA corruption')
fourth=run_series(manifest,out,threads=4);assert [x['status'] for x in fourth['episodes']]==['skipped','skipped','complete']
assert read(out/'tap-03'/'media'/'phonemes.json')==read(ROOT/'projects/actions/mouth.json')
dump(ROOT/'qa'/'production-e2e.json',{'status':'PASS','initial':first,'resume':second,'repair_video':third,'repair_media':fourth,'portable_media':True})
print('PRODUCTION E2E PASS')
