"""Validate and freeze a v3.2 independent dataset locally, without publishing data."""
import csv, json, hashlib, datetime, sys
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parent
PAIRS={(f'role{i:02}',str(j)) for i in range(1,21) for j in range(3)}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def csvrows(file):
    with file.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def provenance(rows,groups,today):
    seen=set()
    if set(groups)!={r for r,_ in PAIRS} or set(groups.values())!={'photo','illustration'}:
        raise ValueError('Cần 20 vai và đủ hai nhóm photo, illustration')
    if min(list(groups.values()).count(g) for g in set(groups.values()))<5:
        raise ValueError('Cần ít nhất 5 vai mỗi nhóm')
    for row in rows:
        pair=row['role'],row['view']
        if pair not in PAIRS or pair in seen:raise ValueError('Trùng hoặc sai vai và góc '+str(pair))
        seen.add(pair)
        if row['type']!=groups[pair[0]]:raise ValueError('Sai nhóm '+str(pair))
        for k in ('source','usage_scope','retention_until','mask_annotator','independent_reviewer'):
            if not (row.get(k) or '').strip():raise ValueError(f'Thiếu {k} {pair}')
        if row['mask_annotator'].strip().casefold()==row['independent_reviewer'].strip().casefold():
            raise ValueError('Cần người soát mặt nạ độc lập '+str(pair))
        if datetime.date.fromisoformat(row['retention_until']) < today:raise ValueError('Hết hạn lưu '+str(pair))
    if seen!=PAIRS:raise ValueError('Thiếu hồ sơ trong 60 ảnh')

def reject_known(sha,seen,practice):
    if sha in practice:raise ValueError('Ảnh thuộc bộ tập dượt, không dùng để nghiệm thu')
    if sha in seen:raise ValueError('Trùng ảnh đầu vào')
    seen.add(sha)

def inspect(src):
    src=Path(src)
    groups=json.loads((src/'groups.json').read_text(encoding='utf-8-sig'))
    source=src/'nguon-anh.csv'
    provenance(csvrows(source),groups,datetime.date.today())
    practice={r['sha'] for r in csvrows(ROOT/'releases/v3.2/iou.csv')}
    for name in ['Vung','Bap']:
        with Image.open(ROOT.parent/'projects/portrait'/(name+'.png')) as im:
            practice.add(digest(im.convert('RGBA').tobytes()))
    seen=set();entries=[]
    for role,view in sorted(PAIRS):
        path=src/role/f'view{view}.png'
        with Image.open(path) as im,Image.open(path.with_name(path.stem+'-mask.png')) as mask:
            if (im.format!='PNG' or mask.format!='PNG' or max(im.size)>1600 or im.size!=mask.size
                or im.n_frames!=1 or mask.n_frames!=1):
                raise ValueError(f'Kiểm tra định dạng và kích thước {role}/{view}')
            pix=im.convert('RGBA')
            if pix.getchannel('A').getextrema()!=(255,255):raise ValueError('Ảnh độc lập cần nền đục')
            sha=digest(pix.tobytes());reject_known(sha,seen,practice)
            binary=mask.convert('L')
            if set(binary.tobytes())!={0,255}:raise ValueError('Sai mặt nạ '+role+'/'+view)
            entries.append([role,view,groups[role],im.size,sha,digest(binary.tobytes())])
    return digest(json.dumps([digest(source.read_bytes()),entries],sort_keys=True).encode())

def freeze(src,create=False):
    file=Path(src)/'holdout.lock.json'
    value=inspect(src)
    if create:
        with file.open('x',encoding='utf8') as f:
            json.dump({'dataset':value,'status':'REVIEW_REQUIRED'},f,indent=2)
    elif not file.is_file() or json.loads(file.read_text('utf8')).get('dataset')!=value:
        raise ValueError('Bộ ảnh chưa khóa hoặc đã thay đổi sau khi khóa')
    return value

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('--freeze',action='store_true')
    a=p.parse_args()
    print('REVIEW_REQUIRED',freeze(a.folder,a.freeze))
