"""One manuscript to a pinned, editable series and optionally to verified video files."""
import re, json
from pathlib import Path
from .director import plan,read
from .registry import Registry,verify,fingerprint
from .projects import atomic_json
from .screenplay import screenplay
from .production import run_series
from .dialogue import compile_track
from .reference import document
from .narration import caption_text, LABELS, norm

def chapters(text,limit=10):
    if not 1<=limit<=100:raise ValueError('Cần 1–100 đoạn mỗi tập')
    pattern=r'(?im)^##[ \t]+(?:tập|episode)\b([^\n]*)'
    chunks=re.split(pattern,text)
    if len(chunks)>1:
        if chunks[0].strip():raise ValueError('Cần đặt nội dung sau tiêu đề ## Tập')
        return [(chunks[i].strip(' :–-\r\t'),chunks[i+1].strip()) for i in range(1,len(chunks),2)]
    out=[];buf=[];stage='';count=0
    for line in text.splitlines():
        line=line.strip()
        if not line:continue
        if re.match(r'(?i)^(#|(?:bối )?cảnh\s*:)',line):
            stage=line;buf.append(stage);continue
        m=re.match(r'^([^:]{1,35}:\s*)(.+)$',line)
        label,body=(m[1],m[2]) if m else ('',line)
        if label and norm(label.split(':')[0]) in LABELS:
            # Preserve multi-word actor names when automatic chaptering splits a line.
            actor=re.match(r'^(\[[^\]]+\])\s*(.*)$',body)
            if actor:
                label+=actor[1]+' ';body=actor[2]
                if not body:raise ValueError('Thiếu nội dung lời dẫn')
        for sentence in re.split(r'(?<=[.!?…])\s+',body):
            words=sentence.split()
            for offset in range(0,len(words),12):
                buf.append(label+' '.join(words[offset:offset+12]));count+=1
                if count==limit:
                    out.append((str(len(out)+1),'\n'.join(buf)));count=0;buf=[stage] if stage else []
    if count:out.append((str(len(out)+1),'\n'.join(buf)))
    return out

def from_topic(topic,providers,records=None):
    from .providers import request_chat
    if not providers:raise ValueError('Chọn API chat để viết kịch bản')
    msg='Viết phim hoạt hình tiếng Việt, ít nhất hai tập, trả văn bản thuần. Mỗi tập mở bằng ## Tập 1 – Tên. Mỗi dòng sau theo mẫu Tên: Lời thoại, tối đa 12 từ. Không chèn Markdown khác.'
    if records:msg+=' Chỉ dùng các vai '+', '.join(r['name'] for r in records.values())
    text=request_chat(providers,[dict(role='system',content=msg),dict(role='user',content=topic)])
    if len(re.findall(r'(?im)^##\s+tập\b',text))<2:raise ValueError('AI trả sai định dạng nhiều tập')
    return text

def inspect_film(cfg):
    from .post import caption
    notes=[]
    for s in cfg['shots']:
        caption((512,288) if cfg['format']=='16:9' else (288,512),caption_text(cfg,s))
        people=[s,*s.get('companions',[])]
        if len(s['text'])/s['duration']>19:notes.append([s['index'],'Đọc nhanh'])
        for i,a in enumerate(people):
            for b in people[:i]:
                start=a['x']-b['x'];end=a.get('to_x',a['x'])-b.get('to_x',b['x'])
                if start*end<=0 or min(abs(start),abs(end))<.98:notes.append([s['index'],'Hai vai có thể che nhau'])
        for p in s.get('props',[]):
            if not p.get('held_by') and p.get('y',.1)<0 and any(abs(p.get('x',0)-a['x'])<.45 for a in people):notes.append([s['index'],'Kiểm tra đạo cụ tiền cảnh'])
    return notes

def prepare(text,title,records=None,limit=10,directions=None):
    parts=chapters(text,limit)
    if not 1<=len(parts)<=100:raise ValueError('Cần 1–100 tập')
    from .vault import FORMAT,select
    book=records if records and records.get('format')==FORMAT else None
    reg=Registry(select(book) if book else records,records is not None)
    known={};films=[];memory={};narrator=None
    directions=directions or {}
    for n,(label,body) in enumerate(parts,1):
        ep=f'tap-{n:02}';name=f'{title} • Tập {label or n}'
        setting=directions.get(ep,{})
        if book:reg=Registry(select(book,setting.get('pins')),True)
        elif 'pins' in setting:raise ValueError('Cần sổ vai có phiên bản')
        film=screenplay(body,title=name,registry=reg,memory=memory)
        film.update(beat=False,fps=15,speaker_labels=True)
        for k in ('fps','music_level','sfx_level','format','voice_level','narrator'):
            if k in setting:film[k]=setting[k]
        edits=setting.get('shots',{})
        if set(edits)-{str(i+1) for i in range(len(film['shots']))}:raise ValueError('Chỉ dẫn sai cảnh')
        repairs=[]
        for j,shot in enumerate(film['shots'],1):
            shot.update(framing='two' if shot.get('companions') else 'medium',
                        lighting={'glade':'moon','festival':'gold'}.get(shot['set'],'base'),
                        ambience={'glade':'night','forest':'wind','beach':'surf'}.get(shot['set'],'none'))
            edit=edits.get(str(j),{})
            if set(edit)&{'actor','speaker','text'}:raise ValueError('Sửa vai và lời trong bản thảo')
            shot.update(edit)
            if 'emotion' in edit and 'beats' not in edit:shot.pop('beats',None)
            if shot['duration']<len(shot['text'])/18:
                shot['duration']=len(shot['text'])/18;repairs.append([j,'Kéo dài phụ đề'])
            if 'to_x' in shot and any((shot['x']-a['x'])*(shot['to_x']-a['x'])<=0 or abs(shot['to_x']-a['x'])<1.1 for a in shot.get('companions',[])):
                shot['to_x']=shot['x'];repairs.append([j,'Tránh bước xuyên người'])
        cfg=plan(film);verify(cfg,{} if book else known)
        if any(s.get('speaker')=='@narrator' for s in cfg['shots']):
            if narrator is not None and cfg['narrator']!=narrator:raise ValueError('Người dẫn thay đổi giữa các tập')
            narrator=cfg['narrator']
        films.append((ep,film,dict(title=name,description=' '.join(s['text'] for s in film['shots'])[:240],
            characters=[r['name'] for r in film['identities'].values()],sets=sorted(set(s['set'] for s in film['shots'])),
            repairs=repairs,warnings=inspect_film(cfg))))
    if set(directions)-{k for k,_,_ in films}:raise ValueError('Chỉ dẫn sai tập')
    return reg,films

def write_series(text,root,title='Mây',records=None,limit=10,directions=None,base=Path('.'),tts=None,allow_silent=False):
    reg,films=prepare(text,title,records,limit,directions)
    root=Path(root);root.mkdir(exist_ok=True,parents=True);episodes=[]
    for ep,film,qc in films:
        folder=root/ep;cues=(directions or {}).get(ep,{}).get('cues',{})
        if cues or tts:film=compile_track(film,folder,cues,base,tts,allow_silent)
        qc['seconds']=plan(film)['seconds']
        atomic_json(folder/'film.json',film);atomic_json(folder/'metadata.json',qc)
        episodes.append(dict(id=ep,film=ep+'/film.json'))
    from .vault import FORMAT
    from .production import sha
    book=records if records and records.get('format')==FORMAT else None
    registry=book or reg.records
    if book:
        for ep in episodes:
            ep['pins']=(directions or {}).get(ep['id'],{}).get('pins',{})
            data=read(root/ep['film'])
            ep['cast_lock']=data['cast_lock']
            if data.get('voice'):ep['recording']=sha(root/ep['id']/data['voice'])
    atomic_json(root/'registry.json',registry)
    m=dict(title=title,episodes=episodes,registry='registry.json',registry_lock=fingerprint(registry))
    if book:m['timeline_lock']=fingerprint(episodes)
    atomic_json(root/'series.json',m)
    (root/'manuscript.txt').write_text(text,encoding='utf8')
    return root/'series.json'

def main():
    import argparse
    parser=argparse.ArgumentParser()
    g=parser.add_mutually_exclusive_group(required=True)
    g.add_argument('--input',type=Path);g.add_argument('--topic')
    parser.add_argument('--providers',nargs='+');parser.add_argument('--title',default='Mây')
    parser.add_argument('--out',required=True,type=Path);parser.add_argument('--registry',type=Path)
    parser.add_argument('--directions',type=Path);parser.add_argument('--limit',type=int,default=10)
    parser.add_argument('--tts');parser.add_argument('--allow-silent',action='store_true')
    parser.add_argument('--produce',action='store_true');parser.add_argument('--threads',type=int,default=0)
    parser.add_argument('--quality',default='preview',choices=['draft','preview','demo','hd','full'])
    a=parser.parse_args();records=read(a.registry) if a.registry else None
    text=document(a.input) if a.input else from_topic(a.topic,a.providers,records)
    path=write_series(text,a.out,a.title,records,a.limit,read(a.directions) if a.directions else None,
                      a.directions.parent if a.directions else Path('.'),a.tts,a.allow_silent)
    print(path)
    if a.produce:run_series(path,a.out/'videos',a.quality,a.threads)
if __name__=='__main__':main()
