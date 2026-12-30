"""Compile role-owned recordings and optional TTS into one frame-locked performance."""
import copy, tempfile, math
from pathlib import Path
import numpy as np
from .audio import decode,save,SR
from .director import plan,read
from .projects import atomic_json
from .providers import profiles,invoke
from .narration import speaker_info,ID

def compile_track(film,folder,cues,base=Path('.'),provider=None,allow_silent=False):
    film=copy.deepcopy(film);film['beat']=False
    cfg=plan(film);fps=cfg['fps'];tracks={};report=[]
    if not cfg.get('identities') and not cfg.get('narrator'):raise ValueError('Cần Registry')
    if any(film.get(k) for k in ('words','phonemes','voice')):raise ValueError('Đã có đường thoại hoặc mốc cũ')
    remote=profiles()[provider] if provider else None
    if remote and remote['mode']!='tts':raise ValueError('API không phải TTS')
    if set(cues)-{str(i+1) for i in range(len(cfg['shots']))}:raise ValueError('Sai số cảnh')
    for i,s in enumerate(cfg['shots']):
        speaker,person=speaker_info(cfg,s)
        if person is None and (not allow_silent or str(i+1) in cues or remote):
            raise ValueError(f'Cần Registry cho vai ở cảnh {i+1}')
        voice=person['voice'] if person else None
        row=cues.get(str(i+1));clip=None;source='silent'
        if row is not None:
            if not isinstance(row,dict):raise ValueError(f'Sai bản thu cảnh {i+1}')
            if speaker==ID and (row.get('actor')!=ID or row.get('text')!=s['text']):raise ValueError(f'Sai lời dẫn cảnh {i+1}')
            if row.get('voice')!=voice or row.get('actor',speaker)!=speaker or row.get('text',s['text'])!=s['text']:raise ValueError(f'Sai giọng, vai hoặc thoại cảnh {i+1}')
            if not isinstance(row.get('file'),str):raise ValueError(f'Sai bản thu cảnh {i+1}')
            path=(base/row['file']).resolve()
            if not path.is_relative_to(base.resolve()):raise ValueError('File thu ngoài thư mục cue')
            clip=decode(path,max_seconds=60);source='recorded'
        elif remote and s['text'] and not s.get('silent'):
            if speaker==ID and 'narrator' not in film:raise ValueError('Cần cấu hình giọng dẫn trước khi dùng TTS')
            if speaker==ID and voice=='narrator':raise ValueError('Chưa gán mã giọng TTS cho người dẫn')
            raw=invoke(remote,dict(model=remote['model'],input=s['text'],voice=voice,response_format='wav'))
            with tempfile.TemporaryDirectory() as d:
                target=Path(d)/'tts.wav';target.write_bytes(raw);clip=decode(target,max_seconds=60)
            source='tts'
        elif not allow_silent and s['text'] and not s.get('silent'):raise ValueError(f'Thiếu giọng cảnh {i+1}')
        shot=film['shots'][i];shot['silent']=clip is None
        if clip is not None:
            if len(clip)>59.9*SR:raise ValueError(f'Bản thu cảnh {i+1} dài quá 59,9 giây')
            if not np.isfinite(clip).all() or abs(clip).max()<.001:raise ValueError('Bản thu rỗng')
            tracks[i]=clip*min(3,.79/abs(clip).max())
            shot['duration']=max(s['duration'],math.ceil((len(clip)/SR+.06)*fps)/fps)
        report.append(dict(shot=i+1,actor=speaker,voice=voice,source=source))
    cfg=plan(film);track=np.zeros((round(cfg['seconds']*SR),2),np.float32)
    for i,clip in tracks.items():
        s=cfg['shots'][i];a=round(s['start']*SR/fps);b=a+len(clip)
        if b>round(s['end']*SR/fps):raise ValueError('Lời thoại chồng cảnh')
        track[a:b]=clip;report[i].update(start=a/SR,end=b/SR)
    folder.mkdir(exist_ok=True,parents=True)
    if tracks:
        save(folder/'dialogue.wav',track);film['voice']='dialogue.wav'
    atomic_json(folder/'dialogue.json',report)
    return film

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    for arg in ['film','cues','dest']:p.add_argument(arg,type=Path)
    p.add_argument('--tts');p.add_argument('--allow-silent',action='store_true')
    a=p.parse_args()
    data=compile_track(read(a.film),a.dest,read(a.cues),a.cues.parent,a.tts,a.allow_silent)
    if data.get('music') and data['music']!='@moon':
        import shutil
        src=a.film.parent/data['music'];data['music']='score'+src.suffix
        shutil.copyfile(src,a.dest/data['music'])
    atomic_json(a.dest/'film.json',data)
