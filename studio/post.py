"""Frame-accurate edit. Transitions are contained within the incoming shot."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path
import json, math, subprocess
from .director import ROOT,dump
from .catalog import MOODS
FONT=str(ROOT/'assets/fonts/Nunito_700Bold.ttf')
def wrap(text,font,width):
    lines=[];line=''
    for token in text.split():
        v=(line+' '+token).strip()
        if font.getlength(v)>width and line:lines.append(line);line=token
        else:line=v
    if line:lines.append(line)
    return lines
def caption(size,text):
    W,H=size
    layer=Image.new('RGBA',size);d=ImageDraw.Draw(layer)
    if not text.strip():return layer
    maxsize=int(min(.06*W,.065*H))
    for px in range(maxsize,6,-1):
        font=ImageFont.truetype(FONT,px);lines=wrap(text,font,W*.84)
        if len(lines)<=2 and max(font.getlength(l) for l in lines)<W*.86:break
    if len(lines)>3 or max(font.getlength(l) for l in lines)>.93*W:raise ValueError('Phụ đề quá dài, chia câu ngắn hơn')
    width=max(font.getlength(l) for l in lines)+px*1.18
    top=H*.944-(len(lines)*1.18+.55)*px
    d.rounded_rectangle([(W-width)*.5,top,(W+width)*.5,H*.944],radius=px*.61,fill=(20,16,46,225))
    for i,l in enumerate(lines):
        y=top+px*(.8+1.18*i)
        d.text((W*.5,y),l,font=font,anchor='mm',fill='#ffefbd' if i==len(lines)-1 else '#ffffff')
    return layer
def transition(a,b,t,mode):
    t=min(1,max(0,t));t=t*t*(3-2*t)
    if t>=1 or mode=='cut':return b
    if mode=='dissolve':return Image.blend(a,b,t)
    if mode=='dip':
        dark=Image.new('RGB',a.size,'#171732')
        return Image.blend(a,dark,2*t) if t<.5 else Image.blend(dark,b,2*t-1)
    W,H=a.size;mask=Image.new('L',a.size);d=ImageDraw.Draw(mask)
    if mode=='iris':
        r=.51*t*math.hypot(W,H);d.ellipse((W/2-r,H/2-r,W/2+r,H/2+r),255)
    else:
        x=t*W*1.22;d.polygon([(0,0),(x,0),(x-.22*W,H),(0,H)],255)
    return Image.composite(b,a,mask.filter(ImageFilter.GaussianBlur(max(1,W/150))))
def frame(d,f):return d/'frames'/f'f_{f:04d}.png'
def valid(p,sz):
    try:
        with Image.open(p) as im:
            if im.size!=tuple(sz):return False
            im.verify()
        return True
    except Exception:return False
def stamp(sec):
    h,m=divmod(round(sec*1000),3600000);m,x=divmod(m,60000);s,x=divmod(x,1000)
    return f'{h:02}:{m:02}:{s:02},{x:03}'
def subs(cfg,d):
    lines=[];timestamps=[];fps=cfg['fps']
    for s in cfg['shots']:
        a=s['start']/fps;b=s['end']/fps
        from .narration import caption_text
        text=caption_text(cfg,s)
        timestamps.append((max(0,a+s['lead']),b,text))
    for i,(a,b,t) in enumerate(timestamps):
        if i+1<len(timestamps):b=min(b,timestamps[i+1][0])
        if t.strip() and b>a:lines.append(f'{len(lines)+1}\n{stamp(a)} --> {stamp(b)}\n{t}\n')
    (d/'captions.srt').write_text('\n'.join(lines),encoding='utf-8-sig')
    return timestamps
def mid(s):return (s['start']+s['end'])//2+1
def board(cfg,d):
    cols=min(4,len(cfg['shots']));rows=math.ceil(len(cfg['shots'])/cols)
    w=300 if cfg['format']=='9:16' else 420;h=int(w*cfg['resolution'][1]/cfg['resolution'][0])
    out=Image.new('RGB',(24+(w+16)*cols,86+rows*(h+80)),'#15172d');draw=ImageDraw.Draw(out)
    font=ImageFont.truetype(FONT,18);small=ImageFont.truetype(FONT,15)
    title=cfg['title'][:max(10,(out.width-52)//19)]
    draw.text((20,21),title,font=ImageFont.truetype(FONT,30),fill='#ffdb8a')
    for i,s in enumerate(cfg['shots']):
        x,y=20+i%cols*(w+16),78+i//cols*(h+80)
        im=Image.open(frame(d,mid(s))).convert('RGB')
        out.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        draw.text((x,y+h+9),f"{i+1:02}   {s['start']/cfg['fps']:.2f}s   /   {s['camera']}   /   {s['emotion']}",font=small,fill='#76e2d5')
        draw.text((x,y+h+34),next(iter(wrap(s['text'],font,w)),''),font=font,fill='white')
    out.save(d/'storyboard.jpg',quality=93)
    idx=max(0,min(len(cfg['shots'])-1,int(cfg.get('cover',1))-1))
    im=Image.open(frame(d,mid(cfg['shots'][idx]))).convert('RGB')
    im.paste((c:=caption(im.size,cfg['title'][:60])),(0,0),c)
    im.save(d/'cover.jpg',quality=96)
def export(cfg,d):
    w,h=cfg['resolution'];fps=cfg['fps'];n=cfg['frames'];out=d/'video.mp4';tmp=d/'video.tmp.mp4'
    times=subs(cfg,d);cache={};ix=0;sz=(w,h)
    args=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-framerate',str(fps),'-i','-','-i',str(d/'mix.wav'),'-map','0:v','-map','1:a','-vf','fps='+str(30 if fps in [15,30] else fps)+',format=yuv420p','-c:v','libx264','-preset','fast','-crf','16','-c:a','aac','-b:a','192k','-movflags','+faststart','-metadata','title='+cfg['title'],str(tmp)]
    p=subprocess.Popen(args,stdin=subprocess.PIPE)
    prev=None;last=None
    try:
        for i in range(n):
            if ix+1<len(times) and i>=cfg['shots'][ix+1]['start']:ix+=1
            s=cfg['shots'][ix];k=i-s['start']
            if k==0:prev=last
            with Image.open(frame(d,i+1)) as file:im=file.convert('RGB')
            if im.size!=sz:raise ValueError('Sai kích thước khung hình')
            last=im.copy()
            if prev is not None and k<s['fade']*fps:im=transition(prev,im,(k+.5)/(fps*s['fade']),s['transition'])
            if cfg['captions']:
                for j in [ix+1,ix,ix-1]:
                    if 0<=j<len(times) and times[j][0]<=i/fps<times[j][1]:
                        if j not in cache:cache={j:caption(sz,times[j][2])}
                        im.paste(cache[j],(0,0),cache[j]);break
            if i>n-1-fps*.24:
                im=Image.blend(im,Image.new('RGB',sz,'#16162e'),min(.97,1-(n-1-i)/(fps*.24)))
            p.stdin.write(im.tobytes())
    finally:
        p.stdin.close();rc=p.wait()
    if rc:raise RuntimeError('FFmpeg thất bại')
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json','-show_entries','stream=codec_name,codec_type,duration,width,height,nb_frames,r_frame_rate','-i',str(tmp)]))
    v,a=meta['streams']
    if (v['width'],v['height'])!=sz or a['codec_name']!='aac' or any(abs(float(t['duration'])-cfg['seconds'])>.08 for t in (v,a)):raise RuntimeError('Lỗi độ dài hoặc luồng video')
    tmp.replace(out);dump(d/'qa.json',meta)
