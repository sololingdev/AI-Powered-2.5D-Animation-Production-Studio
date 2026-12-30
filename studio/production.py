"""Resumable episode production with validated plans and verified output receipts."""
import hashlib,json,re,shutil,time
from pathlib import Path
from .projects import atomic_json
from .director import read
from .cache import locked
FILES=('video.mp4','film.blend','storyboard.jpg','cover.jpg','captions.srt','qa.json','plan.json')
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        while part:=f.read(1024*1024):h.update(part)
    return h.hexdigest()
def valid_episode(folder,key,receipt):
    try:
        return receipt.get('key')==key and set(FILES)<=set(receipt['files']) and all((n in FILES or re.fullmatch(r'media/(voice|music|words|phonemes)\.[a-zA-Z0-9]+',n)) and (folder/n).is_file() and sha(folder/n)==receipt['files'][n] for n in receipt['files'])
    except (KeyError,TypeError,OSError):return False
def run_series(manifest,output,quality='preview',threads=0,notify=print,cancel=lambda:False):
    import may
    src=Path(manifest).resolve();output=Path(output).resolve()
    data=read(src)
    if not isinstance(data,dict) or not isinstance(data.get('title'),str) or not isinstance(data.get('episodes'),list) or not 1<=len(data['episodes'])<=100:
        raise ValueError('Series cần title và 1–100 episodes')
    from .registry import verify
    from .vault import FORMAT,pinned,select
    known={};approved=None;versioned=False
    if ('registry_lock' in data or 'timeline_lock' in data) and 'registry' not in data:raise ValueError('Thiếu Registry')
    if 'registry' in data:
        from .registry import Registry,fingerprint
        approved=read(src.parent/data['registry'])
        if fingerprint(approved)!=data.get('registry_lock'):raise ValueError('Registry khác phiên bản đã duyệt')
        versioned=approved.get('format')==FORMAT
        if versioned and fingerprint(data['episodes'])!=data.get('timeline_lock'):raise ValueError('Sai danh sách vai theo tập')
    episodes=[];seen=set()
    narrator=None
    for item in data['episodes']:
        if not isinstance(item,dict) or set(item)-{'id','film','quality','fit_voice'}-({'pins','cast_lock','recording'} if versioned else set()):raise ValueError('Episode không hợp lệ')
        name=item.get('id','')
        if not isinstance(name,str) or not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,47}',name) or name.casefold() in seen:raise ValueError('ID tập phải duy nhất, chỉ chữ/số/_/-')
        seen.add(name.casefold());p=(src.parent/item['film']).resolve()
        q=item.get('quality',quality);fit=item.get('fit_voice',False)
        if q not in may.SIZES or type(fit)!=bool:raise ValueError('Thiết lập xuất tập không hợp lệ')
        cfg=may.resolve(p,q,fit)
        if approved is not None:
            pinned(cfg,select(approved,item['pins']) if versioned else approved)
            if versioned:
                if not cfg.get('cast_lock') or cfg['cast_lock']!=item['cast_lock']:raise ValueError('Sai khóa tập')
                sound=sha(p.parent/cfg['voice']) if cfg.get('voice') else None
                if sound!=item.get('recording'):raise ValueError('Đã thay bản thu')
        if any(s.get('speaker')=='@narrator' for s in cfg['shots']):
            if narrator is not None and cfg['narrator']!=narrator:raise ValueError('Người dẫn thay đổi giữa các tập')
            narrator=cfg['narrator']
        verify(cfg,{} if versioned else known);key=may.build_id(cfg,p);episodes.append((name,p,q,fit,key))
    output.mkdir(parents=True,exist_ok=True)
    with locked(output):
        report=output/'series-report.json'
        progress={'title':data['title'],'status':'running','episodes':[],'updated':time.time()}
        def write():progress['updated']=time.time();atomic_json(report,progress)
        write()
        for index,(name,p,q,fit,key) in enumerate(episodes,1):
            if cancel():
                progress['status']='cancelled';write();return progress
            folder=output/name;receipt=folder/'receipt.json'
            row={'id':name,'quality':q,'status':'running'};progress['episodes'].append(row);write()
            try:
                old=read(receipt) if receipt.is_file() else {}
            except (ValueError,OSError):old={}
            if valid_episode(folder,key,old):
                row.update(status='skipped',key=key);notify(f'{index}/{len(episodes)} {name}: đã có bản xuất hợp lệ');write();continue
            try:
                notify(f'{index}/{len(episodes)} {name}: bắt đầu')
                if may.build_id(may.resolve(p,q,fit),p)!=key:raise ValueError('Đầu vào đã thay đổi sau kiểm tra')
                built=may.pipeline(p,'render',q,fit,threads,lambda msg:notify(f'{index}/{len(episodes)} {name}: {msg}'))
                # Only publish a complete verified set. Receipt is committed last.
                folder.mkdir(exist_ok=True);receipt.unlink(missing_ok=True)
                for fn in FILES:
                    temp=folder/('.'+fn+'.tmp');shutil.copyfile(built/fn,temp);temp.replace(folder/fn)
                # Make the exported editable plan portable, including custom media.
                editable=read(built/'plan.json');extras=[]
                for kind in ('voice','music','words','phonemes'):
                    value=editable.get(kind)
                    if not value or value=='@moon':continue
                    original=(built/value).resolve()
                    suffix=original.suffix.lower()
                    if not re.fullmatch(r'\.[a-z0-9]+',suffix):raise ValueError('Đuôi media không hợp lệ')
                    rel=f'media/{kind}{suffix}';target=folder/rel;target.parent.mkdir(exist_ok=True)
                    tmp=target.with_suffix(target.suffix+'.tmp');shutil.copyfile(original,tmp);tmp.replace(target)
                    editable[kind]=rel;extras.append(rel)
                atomic_json(folder/'plan.json',editable)
                hashes={fn:sha(folder/fn) for fn in (*FILES,*extras)}
                atomic_json(receipt,{'key':key,'files':hashes})
                row.update(status='complete',key=key);write()
            except Exception as exc:
                row.update(status='failed',error=str(exc));progress['status']='failed';write()
                raise RuntimeError(f'Tập {name} thất bại. Chạy lại để tiếp tục: {exc}') from exc
        progress['status']='complete';write();return progress
