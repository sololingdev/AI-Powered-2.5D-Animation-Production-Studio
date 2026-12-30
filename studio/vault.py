"""Append-only, portable character sheets. No network or paths from JSON."""
import base64,copy,datetime,hashlib,io,re
from pathlib import Path
from PIL import Image
from .registry import fingerprint,Registry,norm
from .director import actor,plan
from .projects import atomic_json
from .design import FIELDS
FORMAT='may.cast/1'
ENGINE='May25-paper/3.1'
def require(ok,message):
    if not ok:raise ValueError(message)
def digest(data):
    return hashlib.sha256(data).hexdigest()
def decode_ref(row):
    b=base64.b64decode(row['bytes'],validate=True)
    require(len(b)<=8*1024**2 and digest(b)==row['sha256'],'Ảnh tham chiếu đã thay đổi')
    with Image.open(io.BytesIO(b)) as im:
        require(im.format in ('PNG','JPEG','WEBP') and im.width*im.height<=16000000,'Ảnh quá lớn hoặc không được hỗ trợ')
        x,y,w,h=row['crop']
        require(all(type(i)==int for i in (x,y,w,h)) and min(x,y)>=0 and min(w,h)>=16 and x+w<=im.width and y+h<=im.height,'Cần khoanh vùng một nhân vật trong ảnh')
        require(row['source'].strip() and row['scope'].strip(),'Thiếu nguồn hoặc phạm vi dùng')
        im.load()
        return im.crop((x,y,x+w,y+h)).convert('RGBA')
def reference(raw,source,scope,crop,subjects=1):
    require(type(subjects)==int and subjects>0,'Cần chọn số chủ thể')
    with Image.open(io.BytesIO(raw)) as im:
        full=[0,0,*im.size]
        require(subjects==1 or (crop and crop!=full),'Ảnh nhiều người, cần chọn vùng của một vai')
    row=dict(sha256=digest(raw),bytes=base64.b64encode(raw).decode(),crop=crop or full,source=source,scope=scope)
    decode_ref(row)
    return row
def outfit(look,patch):
    require(not set(patch)-{'outfit','accessory','fabric'},'Biến thể chỉ được đổi trang phục, phụ kiện và màu vải')
    result=copy.deepcopy(look)
    result.update({k:v for k,v in patch.items() if k!='fabric'})
    if 'fabric' in patch:
        colors=list(actor(look)['colors']);colors[0]=patch['fabric'];result['colors']=colors
    actor(result)
    return result
def validate_record(key,r):
    require(set(r)<=set('name aliases traits look voice references variants portrait'.split()),'Trường hồ sơ không hợp lệ')
    Registry({key:{k:r[k] for k in ('name','aliases','traits','voice','look') if k in r}})
    for tag,patch in r.get('variants',{}).items():
        require(tag!='base' and re.fullmatch('[a-zA-Z0-9_-]{1,40}',tag),'Mã trang phục sai')
        outfit(r['look'],patch)
    for ref in r.get('references',[]):decode_ref(ref)
    if 'portrait' in r:
        from .portrait import verify
        verify(r['portrait'],r['references'])
def validate_cast(rows):
    require(rows,'Danh sách trống')
    Registry(rows,True)
    seen=set()
    for key,r in rows.items():
        validate_record(key,r)
        for ref in r.get('references',[]):
            token=digest(decode_ref(ref).tobytes()),tuple(ref['crop'][2:])
            require(token not in seen,'Ảnh và vùng cắt trùng, cần chọn lại vai')
            seen.add(token)
def seal(entry):
    return fingerprint({k:v for k,v in entry.items() if k!='hash'})
def check(book):
    require(book['format']==FORMAT and book['history'],'Sai định dạng sổ vai')
    roles={};parent=None
    for entry in book['history']:
        k=entry['character_id']
        require(entry['hash']==seal(entry) and entry['parent']==parent,'Nhật ký thay đổi bị sai')
        require(entry['revision']==len(roles.get(k,[]))+1 and entry['by'].strip() and entry['reason'].strip(),'Sai phiên bản hoặc thiếu người duyệt')
        validate_record(k,entry['record'])
        roles.setdefault(k,[]).append(entry)
        parent=entry['hash']
    require(book['head']==parent,'Sai phiên bản sổ vai')
    validate_cast({k:v[-1]['record'] for k,v in roles.items()})
    return roles
def append(book,key,record,by,reason):
    out=copy.deepcopy(book);history=out['history']
    if history:check(out)
    revision=1+sum(h['character_id']==key for h in history)
    entry=dict(character_id=key,revision=revision,record=copy.deepcopy(record),parent=out['head'],by=by,reason=reason,
               utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    entry['hash']=out['head']=seal(entry);history.append(entry)
    check(out)
    return out
def migrate(records,by,reason):
    validate_cast(records)
    book=dict(format=FORMAT,history=[],head=None)
    for k,r in records.items():book=append(book,k,r,by,reason)
    return book
def restore(book,key,revision,by,reason):
    entries=check(book)[key]
    require(1<=revision<=len(entries),'Không có phiên bản này')
    return append(book,key,entries[revision-1]['record'],by,reason)
def compare(book,key,before,after):
    entries=check(book)[key]
    require(min(before,after)>=1 and max(before,after)<=len(entries),'Sai phiên bản')
    def slim(i):
        rec=copy.deepcopy(entries[i-1]['record'])
        for ref in rec.get('references',[]):ref.pop('bytes')
        if "portrait" in rec:
            for k in ("mask","pieces"):rec["portrait"].pop(k)
        return rec
    a,b=slim(before),slim(after)
    return {k:[a.get(k),b.get(k)] for k in sorted(set(a)|set(b)) if a.get(k)!=b.get(k)}
def downgrade(book):
    rows=check(book)
    return {k:{f:v for f,v in items[-1]['record'].items() if f in ('name','look','voice','traits','aliases')} for k,items in rows.items()}
def passport(k,entry):
    raw=entry['record']
    return dict(character_id=k,revision=entry['revision'],entry=entry['hash'],generator=ENGINE,
                voice_profile=raw['voice'],rig=raw['look'].get('rig','human'),base=raw['look'],
                variants=raw.get('variants',{}),references=raw.get('references',[]),**({'portrait':raw['portrait']} if 'portrait' in raw else {}))
def select(book,pins=None):
    rows=check(book);pins=pins or {};out={}
    require(not set(pins)-set(rows),'Vai chưa duyệt')
    for k,entries in rows.items():
        pin=pins.get(k,{})
        require(not set(pin)-{'revision','variant'},'Trường ghim sai')
        n=pin.get('revision',len(entries));tag=pin.get('variant','base')
        require(type(n)==int and 1<=n<=len(entries),'Không tìm thấy phiên bản đã duyệt')
        entry=entries[n-1];r=entry['record'];ps=passport(k,entry)
        require(tag=='base' or tag in ps['variants'],'Trang phục chưa duyệt')
        out[k]=dict(name=r['name'],voice=r['voice'],aliases=r.get('aliases',[]),traits=r.get('traits',[]),
                    passport=ps,appearance_variant=tag,look=outfit(ps['base'],ps['variants'].get(tag,{})))
    validate_selection(out)
    return copy.deepcopy(out)
def validate_selection(rows):
    seen=set();Registry(rows,True)
    for k,r in rows.items():
        if 'passport' not in r:continue
        check_passport(k,r,actor(r['look']))
        for ref in r['passport']['references']:
            token=digest(decode_ref(ref).tobytes()),tuple(ref['crop'][2:])
            require(token not in seen,'Trùng ảnh nhân vật')
            seen.add(token)
def check_passport(k,meta,actual):
    ps=meta['passport'];tag=meta['appearance_variant']
    require(ps['character_id']==k and ps['voice_profile']==meta['voice'],'Sai ID hoặc giọng đã duyệt')
    require(ps['generator']==ENGINE and ps['rig']==actual['rig'],'Sai trình tạo hoặc bộ xương')
    require(tag=='base' or tag in ps['variants'],'Chưa duyệt biến thể')
    require(actor(outfit(ps['base'],ps['variants'].get(tag,{})))==actual,'Sai ngoại hình đã duyệt')
    if 'portrait' in ps:
        from .portrait import verify
        verify(ps['portrait'],ps['references'])
    for ref in ps['references']:decode_ref(ref)
    return fingerprint([k,{f:v for f,v in meta.items() if f not in ('lock','appearance_variant')}])
def stamps(meta):
    return {k:r['lock'] for k,r in meta.items()}
def pinned(cfg,records):
    """Compare the cut with an independent approved source, not only its own hash."""
    from .registry import verify
    verify(cfg)
    require(cfg.get('identities') and set(cfg['identities'])<=set(records),'Tập thiếu hồ sơ Registry')
    exp=Registry(records,True).bind({},cfg['identities'])['identities']
    require(stamps(exp)==stamps(cfg['identities']),'Hồ sơ thay đổi so với bản duyệt')
    return stamps(exp)
def adopt(film,records):
    f=copy.deepcopy(film)
    ids={a.get('actor','main') for s in f['shots'] for a in [s,*s.get('companions',[])]}
    require(ids<=set(records),'Có vai chưa được duyệt')
    Registry(records,True).bind(f,ids);pinned(plan(f),records)
    return f
def operations(d):
    op=d['op'];book=d.get('book')
    if op=='new':
        k=d['id']
        require(not book or k not in check(book),'ID đã tồn tại')
        row={'name':d['name'],'voice':k,'look':{}}
        book=append(book,k,row,d['by'],d['reason']) if book else migrate({k:row},d['by'],d['reason'])
    if op=='migrate':book=migrate(d['records'],d['by'],d['reason'])
    if op=='legacy':return dict(records=downgrade(book))
    if op=='diff':return dict(diff=compare(book,d['id'],d['before'],d['after']))
    if op=='restore':book=restore(book,d['id'],d['revision'],d['by'],d['reason'])
    if op in ('edit','attach','variant'):
        key=d['id'];row=copy.deepcopy(check(book)[key][-1]['record'])
        if op=='attach':
            require(d.get('confirmed') is True,'Hãy xác nhận vùng ảnh đúng vai')
            row.setdefault('references',[]).append(reference(base64.b64decode(d['data'],validate=True),d['source'],d['scope'],d.get('crop'),d['subjects']))
        if op=='edit':
            require(not set(d['patch'])&{'portrait','references'},'Dùng bước duyệt ảnh riêng')
            row.update(d['patch'])
        if op=='variant':row.setdefault('variants',{})[d['variant']]=d['patch']
        book=append(book,key,row,d['by'],d['reason'])
    require(op in ('new','attach','migrate','restore','edit','select','apply','variant','verify'),'Sai thao tác')
    rows=select(book,d.get('pins'))
    if op=='verify':return dict(locks=pinned(plan(d['film']),rows))
    out=dict(book=book,records=rows)
    if op=='apply':out['film']=adopt(d['film'],rows)
    return out
if __name__=='__main__':
    import argparse,json
    from .director import read
    parser=argparse.ArgumentParser(description='Sổ vai ngoại tuyến')
    parser.add_argument('request',type=Path);parser.add_argument('--out',type=Path)
    a=parser.parse_args();response=operations(read(a.request))
    if a.out:
        if a.out.exists():parser.error('Chọn tệp mới')
        atomic_json(a.out,response)
    else:print(json.dumps(response,ensure_ascii=False))
