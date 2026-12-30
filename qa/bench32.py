"""Generate anonymous, standalone offline ballots and measure all submitted masks."""
import sys,json,random,hashlib,io,secrets,shutil,statistics,csv
from pathlib import Path
import numpy as np
from PIL import Image,ImageOps,ImageFilter,ImageDraw
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from studio import portrait as P
def data(im):
    out=io.BytesIO();bg=Image.new('RGB',(258,314),'#f5f5f5')
    im=ImageOps.contain(im.convert('RGBA'),bg.size)
    bg.paste(im,((bg.width-im.width)//2,(bg.height-im.height)//2),im)
    bg.save(out,'JPEG',quality=89)
    return 'data:image/jpeg;base64,'+P.b64(out.getvalue())
def metrics(rows):
    out={}
    for k in ['all','illustration','photo']:
        vals=[r['iou'] for r in rows if r['group']==k or k=='all']
        out[k]=dict(n=len(vals),median=statistics.median(vals),p10=float(np.percentile(vals,10)),minimum=min(vals)) if vals else None
    return out
def hardcases(src,out):
    results=[];out.mkdir(parents=True,exist_ok=True)
    for i in range(1,6):
        im=Image.open(src/f'role{i:02}/view1.png').convert('RGB')
        duo=Image.new('RGB',(672,512));duo.paste(im);duo.paste(Image.open(src/f'role{i+5:02}/view1.png'),(336,0))
        back=im.point(lambda v:255 if v>217 else 12)
        hidden=im.copy();ImageDraw.Draw(hidden).rectangle((138,75,195,356),im.getpixel((0,0)))
        for need,pic in [('multiple',duo),('backlight',back),('feet_cut',im.crop((0,0,336,406))),('occlusion',hidden)]:
            name=f'{i}-{need}.png';pic.save(out/name)
            _,messages=P.segment(pic)
            results.append(dict(file=name,expected=need,actual=messages,ok=need in messages))
    (out/'cases.json').write_text(json.dumps(results,indent=2))
    return results
def run(src,out,edits=None):
    from qa.holdout32 import freeze
    dataset=freeze(src) if (src/'groups.json').exists() else None
    out.mkdir(parents=True,exist_ok=False)
    practice=not (src/'groups.json').exists()
    groups={f'role{i:02}':'illustration' for i in range(1,21)} if practice else json.loads((src/'groups.json').read_text(encoding='utf8'))
    if set(groups)!={f'role{i:02}' for i in range(1,21)} or not set(groups.values())<={'photo','illustration'}:raise ValueError('Cần 20 vai đúng định dạng')
    if not practice and min(list(groups.values()).count(k) for k in ('photo','illustration'))<5:raise ValueError('Mỗi nhóm cần ít nhất 5 vai để ghép mù')
    stage='after' if edits else 'before';rows=[];pictures={};models={};seconds={};seen=set()
    for role,group in groups.items():
        for view in range(3):
            path=src/role/f'view{view}.png'
            im=Image.open(path).convert('RGBA');sha=hashlib.sha256(im.tobytes()).hexdigest()
            if sha in seen:raise ValueError('Trùng dữ liệu '+str(path))
            seen.add(sha)
            truth=Image.open(path.with_name(path.stem+'-mask.png')).convert('L')
            if im.size!=truth.size or set(np.unique(np.asarray(truth)))!={0,255}:raise ValueError('Sai mặt nạ '+str(path))
            y=np.asarray(truth)>127
            try:
                mask,w=P.segment(im);x=np.asarray(mask)>127
                iou=float(np.sum(x&y)/np.sum(x|y))
            except Exception as e:iou=0;w=[str(e)]
            rows.append(dict(role=role,group=group,view=view,sha=sha,iou=iou,warnings='|'.join(w)))
            if view!=1:
                im.putalpha(truth);pictures[role,view]=data(im.crop(truth.getbbox()))
            else:
                try:
                    draft=P.inspect_image(im);model=P.expression(draft['pieces']['head'],'neutral')
                except ValueError:model=Image.new('RGBA',(128,128))
                if edits:
                    model=Image.open(edits/(role+'.png')).convert('RGBA')
                    seconds[role]=json.loads((edits/'seconds.json').read_text())[role]
                    if type(seconds[role]) not in (float,int) or not np.isfinite(seconds[role]) or seconds[role]<0:raise ValueError('Thiếu thời gian sửa')
                models[role]=data(model)
    admin=out/'Quan-tri';admin.mkdir()
    with (admin/'iou.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    if dataset and freeze(src)!=dataset:raise ValueError('Dữ liệu thay đổi trong lúc đo')
    report=dict(dataset=dataset,status='BLOCKED',practice=practice,stage=stage,metrics=metrics(rows),blind=None)
    if practice:
        cases=hardcases(src,admin/'Ca-kho');report['warnings']=sum(r['ok'] for r in cases)
    (admin/'metrics.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report))
    seed=secrets.randbits(64);rng=random.Random(seed);template=(root/'qa/blind.html').read_text(encoding='utf8')
    key=dict(dataset=dataset,slots={},batch=secrets.token_hex(10),seed=seed,practice=practice,stage=stage,edit_seconds=seconds)
    for slot in ['01','02','03']:
        answer=key['slots'][slot]={};queries=[]
        for role,group in groups.items():
            options=rng.sample([r for r in groups if groups[r]==group and r!=role],4)+[role]
            rng.shuffle(options);q=secrets.token_hex(8);view=rng.choice([0,2])
            queries.append(dict(key=q,draft=models[role],options=[pictures[r,view] for r in options]))
            answer[q]=dict(role=role,group=group,answer=options.index(role),choices=options,view=view)
        rng.shuffle(queries)
        packet=dict(id=slot,batch=key['batch'],stage=stage,questions=queries)
        (out/('Cham-'+slot+'.html')).write_text(template.replace('__DATA__',json.dumps(packet,separators=(',',':'))),encoding='utf8')
    (admin/'key.json').write_text(json.dumps(key,indent=2))
    shutil.copy(root/'qa/cham.py',admin)
    for name in ['tong-hop.html','ve-mat-na.html']:shutil.copy(root/'qa'/name,admin)
    if practice and report['warnings']!=20:raise ValueError('Kiểm tra ca khó')
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
