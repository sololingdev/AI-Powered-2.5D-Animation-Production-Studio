"""Attach uncut takes to a Blender film, extending short shots before lip sync."""
import sys,json,subprocess,os
from pathlib import Path
import numpy as np
from .director import plan,read,dump
from .audio import SR,save,decode
def dub(d,model):
 cfg=read(d/'film.json')
 log=read(d/'director.json')
 folder=d/'voices'
 if model!='files':
  subprocess.run(['node',str(Path(__file__).with_name('voice.cjs')),str(d/'director.json'),str(folder),model],env={**os.environ,'PYTHON':sys.executable},check=True)
 takes={}
 for cue in log['lines']:
  j=cue['id']
  if cfg['shots'][j]['text']!=cue['text']:raise ValueError('Dialogue changed. Recompile.')
  take=decode(folder/f'{j}.wav')
  if not len(take) or np.max(abs(take))<.001:raise ValueError(f'Empty take {j}')
  takes[j]=take
  sh=cfg['shots'][j];sh['duration']=max(sh['duration'],len(take)/SR+.22)
 timeline=plan(cfg)
 wav=np.zeros((round(timeline['seconds']*SR),2),'f')
 for shot,note in zip(timeline['shots'],log['shots']):
  note.update(start=shot['start']/cfg['fps'],end=shot['end']/cfg['fps'])
 for j,x in takes.items():
  a=round(SR*(log['shots'][j]['start']+.08))
  wav[a:a+len(x)]=x*(.73/max(.05,np.max(abs(x))))
 save(d/'voice.wav',wav);cfg['voice']='voice.wav'
 dump(d/'dubbed.json',cfg);dump(d/'timed.json',log['shots'])
if __name__=='__main__':dub(Path(sys.argv[1]),sys.argv[2])
