"""Offline mix, side-chain ducking and timed visemes. Seconds use the film clock."""
import numpy as np, wave, json, subprocess, re, unicodedata
from pathlib import Path
from .director import ROOT, read, dump
SR=48000
def decode(path, max_seconds=None):
    if not Path(path).is_file():raise ValueError('Thiếu âm thanh '+str(path))
    args=['ffmpeg','-loglevel','error','-nostdin','-protocol_whitelist','file,pipe','-i',str(path)]
    if max_seconds is not None:args+=['-t',str(max_seconds)]
    data=subprocess.check_output(args+['-vn','-ar',str(SR),'-ac','2','-f','f32le','-'])
    if not data:raise ValueError('File âm thanh rỗng')
    return np.frombuffer(data,dtype='<f4').reshape(-1,2)
def save(p,a):
    with wave.open(str(p),'wb') as w:
        w.setparams((2,2,SR,len(a),'NONE','not compressed'));w.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
def viseme(word):
    w=''.join(c for c in unicodedata.normalize('NFD',str(word).lower()) if not unicodedata.combining(c))
    return next((m for c,m in [('mbp','M'),('fv','F'),('ou','O'),('aeiy','A')] if w[:1] and w[0] in c),'E')
def words_from(path):
    j=read(path)
    if isinstance(j,list):return j
    if 'words' in j:return j['words']
    return [w for seg in j['segments'] for w in seg.get('words',[])]
def lips(cfg,voice,base):
    fps=cfg['fps']; n=cfg['frames']; seq=['']*n; rms=np.zeros(n)
    if voice is not None:
        for i in range(n):
            a=voice[round(i*SR/fps):round((i+1)*SR/fps)]
            if len(a):rms[i]=np.sqrt(np.mean(a*a))
        voiced=rms[rms>.002]
        loud=max(np.percentile(voiced,85) if len(voiced) else 0,.002)
        for i,v in enumerate(rms):
            if v>max(.002,loud*.1):seq[i]='A' if v>.68*loud else 'E' if v>.35*loud else 'U'
    if cfg.get('words'):
        words=words_from(base/cfg['words'])
        if not words:raise ValueError('Cần word timestamps')
        for w in words:
            a,b=round(w['start']*fps),round(w['end']*fps)
            if not 0<=a<=b<=n+1:raise ValueError('Mốc từ ngoài phim')
            vowels=[c for c in unicodedata.normalize('NFD',w['word'].lower()) if c in 'aeiouy']
            for i in range(a,min(n,b)):
                if voice is not None and not seq[i] and i!=a:continue
                seq[i]=viseme(w['word'].strip()) if i==a or not vowels else dict(a='A',e='E',i='E',o='O',u='U',y='E')[vowels[int((i-a)*len(vowels)/max(1,b-a))]]
    if cfg.get('phonemes'):
        for c in read(base/cfg['phonemes']):
            if c['shape'] not in ['A','M','F','E','O','U','rest']:raise ValueError('Khẩu hình không hợp lệ')
            if not 0<=c['start']<c['end']<=cfg['seconds']+.001:raise ValueError('Mốc khẩu hình ngoài phim')
            for i in range(round(c['start']*fps),round(c['end']*fps)):seq[i]='' if c['shape']=='rest' else c['shape']
    # Keep the RMS for ducking, but never animate a mouth for narration.
    for shot in cfg.get('shots',[]):
        if shot.get('speaker')=='@narrator':
            seq[shot['start']:shot['end']]=['']*(shot['end']-shot['start'])
    return seq,rms
def mix(cfg,base,dest):
    n=round(cfg['seconds']*SR)
    v=decode(base/cfg['voice']) if cfg.get('voice') else None
    if v is not None and len(v)>n+int(SR*.08):raise ValueError('Giọng dài hơn phim. Tăng thời lượng hoặc dùng --fit-voice.')
    cfg['lips'],rms=lips(cfg,v,base)
    a=np.zeros((n,2),np.float32)
    if cfg['music'] and cfg['music_level']:
        track=decode(ROOT/'assets/audio/moon.wav' if cfg['music']=='@moon' else base/cfg['music'])
        for t in range(0,n,len(track)):
            clip=track[:n-t].copy(); f=min(len(clip)//2,round(SR*.22))
            if f:
                clip[:f]*=np.linspace(0,1,f)[:,None];clip[-f:]*=np.linspace(1,0,f)[:,None]
            a[t:t+len(clip)]+=clip*cfg['music_level']
    if v is not None:
        mask=(rms>max(.002,rms.max()*.05)).astype(float)
        win=max(2,round(cfg['fps']*.25));weight=np.convolve(np.pad(mask,win,mode='edge'),np.ones(win)/win,'same')[win:-win]
        a*=np.interp(np.arange(n),np.arange(len(rms))*SR/cfg['fps'],1-.75*weight)[:,None]
        a[:len(v)]+=v[:n]*cfg['voice_level']
    fx=decode(ROOT/'assets/audio/foley.wav')
    for s in cfg['shots']:
        if s.get('ambience','none')!='none':
            lo,hi=[round(s[k]*SR/cfg['fps']) for k in ('start','end')]
            count=hi-lo;u=np.arange(count)/SR;rng=np.random.default_rng(cfg['seed']+s['index'])
            sound=np.convolve(rng.normal(size=count),np.ones(82)/82,'same')
            if s['ambience']=='surf':sound*=.7+.56*np.cos(u*2)
            if s['ambience']=='night':
                sound=.45*sound+.06*np.sin(2*np.pi*3880*u)*np.maximum(0,np.sin(u*28))**5*np.maximum(0,np.sin(u*4))
            env=np.clip(np.minimum(u,u[-1]-u)*6,0,1)
            a[lo:hi]+=(sound*env*.15*cfg['sfx_level'])[:,None]
        k=s['cue'];strength=s['intensity']
        if k=='none' or not strength:continue
        t=round((s['start']+(s['end']-s['start'])*s['cue_time'])*SR/cfg['fps'])
        if k=='bubble':
            u=np.arange(round(SR*.38))/SR
            tone=sum(np.where(u>=d,np.sin(2*np.pi*(f*(u-d)+1250*(u-d)**2))*np.exp(-27*np.maximum(0,u-d)),0) for d,f in [(0,410),(.135,685)])
            clip=np.repeat(tone[:,None],2,axis=1)
        else:
            l,r={'click':(3.93,4.15),'paper':(9.23,9.76),'knock':(12.15,12.45),'keys':(.12,1.4),'tap':(6.16,6.45)}[k]
            clip=fx[int(l*SR):int(r*SR)]
        clip=clip[:n-t].copy()
        if not len(clip):continue
        clip*=.21*strength*cfg['sfx_level']/max(.001,abs(clip).max())
        clip*=np.array([1-s['x']*.48,1+s['x']*.48])
        f=min(600,len(clip)//2)
        if f:clip[-f:]*=np.linspace(1,0,f)[:,None]
        a[t:t+len(clip)]+=clip
    a*=min(1.,.91/max(.0001,abs(a).max()))
    save(dest/'mix.wav',a)
