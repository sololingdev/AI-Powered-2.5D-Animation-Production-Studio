"""Local recording import. Publish a new project only after all cues pass."""
import base64
import shutil
import tempfile
import uuid
from pathlib import Path

from .director import plan, read
from .dialogue import compile_track
from .narration import speaker_info
from .projects import atomic_json


def dub(data, store, media):
    from .web import safe_project
    film = data['film']
    resolved = safe_project(film, data.get('id'))
    cfg = plan(film)
    files = data['files']
    allow = data.get('allowSilent', False)
    if type(allow) is not bool or not isinstance(files, dict) or not files:
        raise ValueError('Chọn ít nhất một bản thu')
    if any(film.get(k) for k in ('voice', 'words', 'phonemes')):
        raise ValueError('Hãy dùng bản trước khi ghép giọng, hoặc gỡ giọng và mốc cũ.')
    store.root.mkdir(parents=True, exist_ok=True)
    new_id = uuid.uuid4().hex
    with tempfile.TemporaryDirectory(dir=store.root) as tmp:
        base = Path(tmp)
        draft = base/'cut'
        cues = {}
        for number, row in files.items():
            if not number.isascii() or not number.isdecimal() or not 1 <= int(number) <= len(cfg['shots']):
                raise ValueError('Sai số cảnh')
            shot = cfg['shots'][int(number)-1]
            who, person = speaker_info(cfg, shot)
            if not person or not shot['text'].strip():
                raise ValueError(f'Cảnh {number} cần lời và hồ sơ người nói')
            if (row['actor'],row['voice'],row['text']) != (who,person['voice'],shot['text']):
                raise ValueError(f'Cảnh {number} đã đổi vai, giọng hoặc lời')
            ext = Path(row['name']).suffix.lower()
            if ext not in media['voice']:
                raise ValueError('Chỉ nhận WAV, MP3, FLAC, M4A, OGG')
            raw = base64.b64decode(row['data'], validate=True)
            if not raw or len(raw) > 28*1024**2:
                raise ValueError('Tệp rỗng hoặc quá 28 MB')
            path = base/(number+ext)
            path.write_bytes(raw)
            cues[number] = dict(file=path.name, actor=who, voice=person['voice'], text=shot['text'])
        result = compile_track(film,draft,cues,base,allow_silent=allow)
        report = read(draft/'dialogue.json')
        (draft/'media').mkdir()
        (draft/'dialogue.wav').rename(draft/'media/voice.wav')
        result['voice'] = 'media/voice.wav'
        if result.get('music') and result['music'] != '@moon':
            shutil.copyfile(resolved['music'],draft/result['music'])
        result['title'] = cfg['title']+' • Bản thu'
        plan(result)
        atomic_json(draft/'film.json',result)
        draft.rename(store.path(new_id).parent)
        return dict(id=new_id,film=result,report=report)
