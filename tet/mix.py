"""Run from project root. Original male takes optional. Measure mouth envelope after timing."""
import numpy as np, json,sys,subprocess
from scipy.io import wavfile
from scipy.signal import resample_poly
from pathlib import Path
d=Path('tet');R=24000
def load(p):
 rate,x=wavfile.read(p)
 return resample_poly((x.mean(1) if x.ndim>1 else x).astype('f'),R,rate).astype('f')/32768
def put(a,t,x,g,f=.012):
 i=round(t*R);n=min(len(x),len(a)-i);v=x[:n].copy();k=min(n//2,int(R*f))
 if k:v[:k]*=np.linspace(0,1,k);v[-k:]*=np.linspace(1,0,k)
 a[i:i+n]+=v*g
m=np.zeros(R*316,'f');s=m.copy();fx=m.copy()
for k,spans in [('tet',[(7.5,0,100),(107.5,28,100),(306,31,41)]),('night',[(0,65,73),(179,0,38),(216,64,90),(241,0,64)])]:
 x=load(d/(k+'.wav'));x/=(abs(x).max()+1e-6)
 for t,a,b in spans:put(m,t,x[a*R:b*R],.22,1.1)
f=load(d/'fx.wav')
for t,a,b in [(8,0,5),(56,11,17),(65,11,17),(87,19,22),(164,19,22),(306,24,28),(315,23,23.9)]:put(fx,t,f[int(a*R):int(b*R)],.29)
f=load('assets/audio/foley.wav')
for t in [1,39,183,240,287,308]:put(fx,t,f[int(3.93*R):int(4.15*R)],.44)
for t in [0,43,46,50,56,91,114,115,116,117,124,128,130,132,146,148,150,152,164,174,198,238,241,254,261,313]:put(fx,t,f[int(9.23*R):int(9.76*R)],.19)
for t in [33,33.26,51,63,65,67,69,80,101,103,106,140,144,159,167,168,205.4,282.2,283.4,284.4,285.4,286.4,311,315.3]:
 x=np.arange(int(R*.22))/R;put(fx,t,np.sin(2*np.pi*(x*385+x*x*1280))*np.exp(-x*15),.14)
male={0:(.17,3.15),7:(3.94,6.12),29:(6.88,9.34),41:(.17,3.15),43:(10.1,13.95),44:(14.71,17.72)}
lines=json.loads((d/'cut.json').read_text('utf8'))['lines']
for l in lines:
 j=l['id'];a,b=l['start'],l['end']
 if l['speaker']=='fish':continue
 x=load(d/'wav'/f'{j}.wav')
 if '--original-men' in sys.argv:
  if j==34:x=load(d/'m0.wav')
  if j in male:
   u,v=male[j];x=load(d/'m2.wav')[round(R*u):round(R*v)]
 on=np.flatnonzero(abs(x)>.006)
 if not len(on):raise ValueError(j)
 x=x[max(0,on[0]-550):on[-1]+950]
 speed=len(x)/R/(b-a-.015)
 if speed>1:
  print(j,round(speed,2))
  x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-ar',str(R),'-ac','1','-f','f32le','-i','-','-af','atempo='+str(speed+.008),'-f','f32le','-'],input=x.tobytes()),dtype='f')
 if len(x)>round(R*(b-a)):raise ValueError('voice overlap '+str(j))
 put(s,a,x,min(.82/np.max(abs(x)),.14/np.sqrt(np.mean(x*x))))
env=np.sqrt(np.mean(s.reshape(-1,400)**2,1))
(d/'mouth.json').write_text(json.dumps(np.round(np.minimum(1,env*5),2).tolist()))
mix=s+m*np.repeat(1-.74*np.convolve(np.minimum(1,env*30),np.ones(23)/23,'same'),400)+fx
wavfile.write(d/'mix.wav',R,(mix*31000/max(.95,abs(mix).max())).astype('int16'))
