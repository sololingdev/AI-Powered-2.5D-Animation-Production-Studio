"""Local draft maker for front-facing cutouts. No registry mutation on preview."""
import io,base64,copy,json,zipfile
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
from . import vault as V,puppet as P
from .director import actor,ROOT,MOODS
from .registry import fingerprint
require=V.require
def png(im):
    b=io.BytesIO();im.save(b,'PNG');return b.getvalue()
def b64(b):return base64.b64encode(b).decode()
def un(s):return base64.b64decode(s,validate=True)
def load(data,size):
    im=Image.open(io.BytesIO(un(data)))
    require(im.size==size and im.format=='PNG','Kích thước PNG yêu cầu '+str(size))
    im.load();return im
def segment(image,manual=None):
    image=image.convert('RGBA');w,h=image.size
    if max(w,h)>1200:
        small=ImageOps.contain(image,(1200,1200))
        m,warnings=segment(small)
        return (manual if manual is not None else m.resize(image.size,0)),warnings
    a=np.asarray(image);rgb=a[:,:,:3].astype('f');gray=rgb.mean(2)
    edge=np.concatenate([rgb[0],rgb[-1],rgb[:,0],rgb[:,-1]])
    bg=np.median(edge,0);warnings=[]
    if min(w,h)<150:warnings.append('resolution')
    trans=np.mean(a[:,:,3]<128)>.02
    if not trans and np.mean(np.linalg.norm(edge-bg,axis=1)>45)>.15:warnings.append('complex_background')
    raw=a[:,:,3]>=128 if trans else np.linalg.norm(rgb-bg,axis=2)>32
    if np.percentile(gray,95)-np.percentile(gray,5)<36:warnings.append('contrast')
    if np.max(np.abs(nd.laplace(gray)))<35:warnings.append('blur')
    labels,n=nd.label(raw)
    count=np.bincount(labels.ravel());count[0]=0
    if (count>max(50,count.max()*.13)).sum()>1:warnings.append('multiple')
    m=(labels==count.argmax())&raw
    if manual is not None:m=np.asarray(manual.convert('L'))>=128
    if m.sum()<.012*w*h:warnings.append('missing')
    if m.any():
        if m[-2:].any():warnings.append('feet_cut')
        if m[:2].any() or m[:,:2].any() or m[:,-2:].any():warnings.append('edge_cut')
        if gray[m].mean()<62 or (bg.mean()>220 and gray[m].mean()<82):warnings.append('backlight')
        x,y,u,v=Image.fromarray(m).getbbox();body=m[y:v,x:u]
        if v-y<1.25*(u-x):warnings.append('check_legs')
        mid=body[int(.22*len(body)):int(.8*len(body))]
        if mid.size and (mid.sum(1).min()<.13*body.shape[1] or (~mid[:,int(.46*body.shape[1]):int(.54*body.shape[1])]).mean()>.11):warnings.append('occlusion')
        if abs(body[:len(body)//2].mean(0)@np.linspace(-1,1,u-x)/max(.01,body[:len(body)//2].sum()/max(1,len(body)//2)))>.12:warnings.append('angle')
    return Image.fromarray(m).convert('L'),warnings
def dominant(rgb,ok,other):
    a=rgb[ok]
    if not len(a):return other
    bins=a.astype('i')//16;code=bins@[256,16,1]
    return '#%02x%02x%02x'%tuple(np.median(a[code==np.bincount(code).argmax()],0).astype('i'))
def inspect_image(im,mask=None,options=None):
    opt=options or {};mask,warn=segment(im,mask)
    require(mask.getbbox(),'Không thấy chủ thể. Hãy bổ sung mặt nạ hoặc chọn vùng khác.')
    if max(im.size)>1600:
        raise ValueError('Thu nhỏ vùng nhân vật xuống tối đa 1600 px mỗi chiều trước khi tách lớp')
    box=mask.getbbox();img=im.crop(box).convert('RGBA');w,h=img.size
    require(min(w,h)>12,'Chủ thể quá nhỏ')
    silhouette=np.asarray(mask.crop(box))>127
    headonly=opt.get('faceOnly',h/w<1.24)
    if headonly:warn.append('body_inferred')
    lo,hi=int(.36*h),int(.57*h)
    chin=.985 if headonly else float(lo+np.argmin(silhouette[lo:hi].sum(1)))/h
    pts=dict(crown=[.5,.44*chin],chin=[.5,chin],leftEye=[.34,.64*chin],rightEye=[.66,.64*chin],mouth=[.5,.81*chin])
    for label,xx in [('L',.31),('R',.69)]:
        for k,xx2,p in [('shoulder',xx,.12),('elbow',.5+1.57*(xx-.5),.31),('knee',.5+.54*(xx-.5),.75)]:pts[k+label]=[xx2,chin+p*(1-chin)]
    for k,p in opt.get('points',{}).items():
        require(k in pts and len(p)==2 and all(0<=x<=1 for x in p),'Mốc ngoài hình')
        pts[k]=p
    chin=pts['chin'][1];crown=pts['crown'][1]
    require(.12<chin<=1 and 0<crown<chin and pts['leftEye'][0]<pts['rightEye'][0] and pts['mouth'][1]<chin,'Kiểm tra vị trí mốc trong khuôn mặt')
    y,x=np.ogrid[:h,:w];x=x/w;y=y/h;rgb=np.asarray(img)[:,:,:3]
    face=y<chin
    def spot(k,rx,ry):
        u,v=pts[k];return ((x-u)/rx)**2+((y-v)/ry)**2<1
    def col(area,fallback):return dominant(rgb,silhouette&area,fallback)
    skin=col(spot('mouth',.19,chin*.14),'#f5bd93')
    hair=col((y<crown*.86)&(abs(x-.5)<.21),'#41314c')
    shirt=col((y>chin+.14*(1-chin))&(y<chin+.51*(1-chin))&(abs(x-.5)<.19),'#237e90')
    pants=col((y>chin+.64*(1-chin))&(y<chin+.83*(1-chin))&(abs(x-.5)<.16),'#373553')
    def near(s,t):
        return np.linalg.norm(rgb.astype('f')-np.array(list(bytes.fromhex(s[1:])),dtype='f'),axis=2)<t
    accessory=(y<crown*1.24)&~near(hair,55)&~near(skin,48)&(rgb.mean(2)>115)
    accent=col(accessory,'#ffdc7d')
    look=actor(dict(colors=[shirt,pants,accent,skin,hair],body='small-1' if chin>.46 else 'tall-1',shape='wide-2' if w>1.04*h*chin else 'soft-2',size=round(min(1.16,max(.82,.94+(h/w-1.8)*.12)),3)))
    look=actor({**look,**opt.get('look',{})})
    io_layers={}
    def cut(name,area):
        part=img.copy();part.putalpha(Image.fromarray((area&silhouette).astype('uint8')*255))
        io_layers[name]=part
    left=spot('leftEye',.09,chin*.092);right=spot('rightEye',.09,chin*.092);lip=spot('mouth',.1,chin*.062)
    hairarea=face&((y<crown)|(near(hair,42)&~(left|right|lip)))
    back=hairarea&(abs(x-.5)>.346)&(y>crown*.62)
    cut('hair-back',back&~accessory);cut('hair-front',hairarea&~back&~accessory);cut('ornament',accessory)
    cut('face',face&~(hairarea|left|right|lip|accessory));cut('eye-L',left);cut('eye-R',right);cut('mouth',lip)
    hem=chin+.55*(1-chin)
    leftedge,rightedge=[pts['shoulder'+s][0] for s in 'LR']
    require(leftedge+.04<rightedge,'Kiểm tra hai vai')
    cut('torso',~face&(y<hem)&(x>=leftedge)&(x<rightedge))
    for side in 'LR':
        arm=~face&(y<hem)&((x<leftedge) if side=='L' else (x>=rightedge))
        leg=(y>=hem)&((x<.5) if side=='L' else (x>=.5))
        for k,region,joint in [('arm',arm,'elbow'),('leg',leg,'knee')]:
            u,v=pts[joint+side]
            below=y>=v+.28*(x-u)*(1 if side=='L' else -1)
            cut(k+'-'+side,region&~below);cut(k+'-'+side+'-lower',region&below)
    # Fit the silhouette to the animated face plane. Replace static facial marks.
    top=img.crop((0,0,w,int(h*chin)));alpha=silhouette[:top.height]
    outline=nd.binary_erosion(alpha,iterations=max(1,w//420),border_value=0)
    top.putalpha(Image.fromarray(outline.astype('uint8')*255))
    xx=x;yy=y[:top.height]
    center=(pts['leftEye'][0]+pts['rightEye'][0])/2
    erase=(((xx-center)/.335)**2+((yy/chin-.726)/.204)**2<1)|left[:top.height]|right[:top.height]|lip[:top.height]
    erase=erase&nd.binary_erosion(alpha,iterations=max(1,w//63))&(yy>min(.57*chin,crown+.09*chin))
    top.paste(look['colors'][3],(0,0,*top.size),Image.fromarray(erase.astype('uint8')*255))
    cap=ImageDraw.Draw(top)
    cap.arc((int(.31*w),int(.81*top.height),int(.69*w),top.height-2),45,135,fill=P.INK,width=max(1,w//100))
    head=Image.new('RGBA',(640,640))
    width=int(np.clip(497*w/top.height,435,584))
    head.alpha_composite(top.resize((width,506),Image.Resampling.LANCZOS),((640-width)//2,50))
    pen=ImageDraw.Draw(head)
    for cx in (192,448):pen.ellipse((cx-22,409,cx+22,426),P.mix(skin,'#ff627a',.53))
    pieces={'head':head}
    if not headonly and hem*h-chin*h>10:
        body=Image.new('RGBA',(384,384));region=io_layers['torso'].getbbox()
        if region:
            cloth=io_layers['torso'].crop(region).resize((244,305),Image.Resampling.LANCZOS)
            draw=ImageDraw.Draw(body);draw.rounded_rectangle((62,29,322,350),57,P.INK)
            body.alpha_composite(cloth,(70,37));body.putalpha(body.getchannel('A').filter(ImageFilter.MinFilter(3)))
            draw.rounded_rectangle((65,31,318,348),55,None,P.INK,8)
            pieces['body']=body
    for k,data in opt.get('custom',{}).items():
        require(k in ('head','body'),'Lớp tùy chỉnh sai')
        sz=640 if k=='head' else 384;pieces[k]=load(data,(sz,sz)).convert('RGBA')
    return dict(look=look,points=pts,box=list(box),warnings=warn,mask=mask,layers=io_layers,pieces=pieces,inferred=['gáy','góc khuất','tay chân trên rig','vị trí khớp']+(['trang phục','tỉ lệ cơ thể'] if headonly else []))
def expression(head,mood):
    return Image.alpha_composite(Image.alpha_composite(head,P.eyes(mood).img),P.mouth(MOODS[mood][2]).img)
def sheet(im,original,current):
    out=Image.new('RGB',(990,1040),'#efece5');d=ImageDraw.Draw(out)
    font=ImageFont.truetype(str(ROOT/'assets/fonts/Nunito_700Bold.ttf'),21)
    for i,(title,value) in enumerate([('01   Ảnh gốc',im),('02   Tự động',original),('03   Hiện tại',current)]+[(MOODS[k][0],k) for k in ['joy','anger','curious','fear','sad','love']]):
        x=330*(i%3);y=345*(i//3)
        d.rounded_rectangle((x+9,y+9,x+321,y+341),18,'#ffffff')
        if i==0:pic=im
        elif i==1 and not value:
            pic=Image.new('RGBA',(3,3));title='02   Thiếu mặt nạ'
        elif i<3:
            pic=Image.new('RGBA',(640,940))
            if 'body' in value:pic.alpha_composite(value['body'],(128,488))
            pic.alpha_composite(expression(value['head'],'neutral'))
        else:pic=expression(current['head'],value)
        pic=ImageOps.contain(pic,(293,276));out.paste(pic,(x+165-pic.width//2,y+15+(276-pic.height)//2),pic.getchannel('A'))
        d.text((x+165,y+309),title,'#223251',anchor='mm',font=font)
    return out
def verify(p,refs):
    require(p['version']=='cutout/1' and p['inputs']==[fingerprint(r) for r in refs],'Ảnh nguồn đã thay đổi')
    require('head' in p['pieces'] and set(p['pieces'])<={'head','body'},'Lớp không hợp lệ')
    for k,data in p['pieces'].items():
        size=640 if k=='head' else 384
        require(load(data,(size,size)).mode=='RGBA' and V.digest(un(data))==p['hashes'][k],'Lớp đã thay đổi')
    require(V.digest(un(p['mask']))==p['maskHash'],'Mặt nạ đã thay đổi')
def apply(folder,cfg):
    for key,m in cfg.get('identities',{}).items():
        ps=m.get('passport',{});p=ps.get('portrait')
        if not p:continue
        verify(p,ps['references'])
        for k,data in p['pieces'].items():
            if k=='body' and m['appearance_variant']!='base':continue
            (folder/key/(k+'.png')).write_bytes(un(data))
def build(refs,opts=None):
    require(len(refs) in (1,3,4,5),'Chọn một hoặc 3–5 ảnh')
    require(len(set((v['sha256'],tuple(v['crop'])) for v in refs))==len(refs),'Ảnh trùng')
    def view(ref):
        im=V.decode_ref(ref)
        im.thumbnail((1600,1600),Image.Resampling.LANCZOS)
        return im
    im=view(refs[0]);opts=opts or {}
    initial=inspect_image(im) if not opts.get('mask') else None
    mask=load(opts['mask'],im.size) if opts.get('mask') else None
    data=inspect_image(im,mask,opts) if opts else initial
    if initial is None:
        try:initial=inspect_image(im)
        except ValueError:pass
    comparisons=[]
    for ref in refs[1:]:
        other=inspect_image(view(ref))
        colors=other['look']['colors']
        comparisons.append(dict(sha=ref['sha256'],colors=colors,warnings=other['warnings'],size=other['look']['size']))
        if any(np.linalg.norm(np.array(list(bytes.fromhex(a[1:])))-list(bytes.fromhex(b[1:])))>65 for a,b in zip(colors,data['look']['colors'])):data['warnings'].append('palette_mismatch')
    p={k:data[k] for k in ('points','box','warnings','inferred')}
    p.update(version='cutout/1',inputs=[fingerprint(r) for r in refs],comparisons=comparisons,
          mask=b64(png(data['mask'])),pieces={k:b64(png(v)) for k,v in data['pieces'].items()})
    p['hashes']={k:V.digest(un(v)) for k,v in p['pieces'].items()};p['maskHash']=V.digest(un(p['mask']))
    art=sheet(im,initial['pieces'] if initial else {},data['pieces'])
    return p,data['look'],data['layers'],art
def operations(d):
    if 'files' in d:
        require(len(d['files']) in (1,3,4,5),'Chọn một hoặc 3–5 ảnh')
        refs=[V.reference(un(f['data']),f['source'],f['scope'],f.get('crop'),f['subjects']) for f in d['files']]
    else:refs=d['refs']
    p,look,layers,art=build(refs,d.get('options'))
    token=fingerprint([d['id'],d['book']['head'],look,p])
    if d['op']=='approve':
        require(token==d['token'] and d.get('confirmed') is True,'Cần duyệt đúng bản xem trước')
        require('multiple' not in p['warnings'] or d.get('options',{}).get('mask'),'Khoanh lại một chủ thể')
        row=copy.deepcopy(V.check(d['book'])[d['id']][-1]['record'])
        row.update(references=refs,portrait=p,look=look)
        book=V.append(d['book'],d['id'],row,d['by'],d['reason'])
        return dict(book=book,records=V.select(book,d.get('pins')))
    require(d['op']=='draft','Sai thao tác')
    z=io.BytesIO()
    with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:
        for k,v in layers.items():f.writestr('layers/'+k+'.png',png(v))
        for k,v in p['pieces'].items():f.writestr(k+'.png',un(v))
        f.writestr('mask.png',un(p['mask']));f.writestr('sheet.png',png(art))
        f.writestr('draft.json',json.dumps(dict(look=look,**{k:v for k,v in p.items() if k not in ('mask','pieces')}),ensure_ascii=False,indent=2))
    return dict(token=token,look=look,sheet=b64(png(art)),archive=b64(z.getvalue()),**{k:v for k,v in p.items() if k!='pieces'})
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('images',nargs='+',type=Path)
    parser.add_argument('--out',required=True,type=Path);parser.add_argument('--options',type=Path)
    a=parser.parse_args()
    refs=[V.reference(path.read_bytes(),path.name,'local',None) for path in a.images]
    out=operations(dict(op='draft',id='local',book={'head':None},refs=refs,options=json.loads(a.options.read_text(encoding='utf8')) if a.options else {}))
    with a.out.open('xb') as f:f.write(un(out['archive']))
