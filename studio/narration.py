"""Off-screen speech. The reserved speaker can never be a Blender actor."""
import re
from .registry import norm

ID = '@narrator'
DEFAULT = {'name': 'Lời dẫn', 'voice': 'narrator'}
LABELS = {'dẫn', 'lời dẫn', 'người dẫn truyện', 'người kể chuyện', 'narrator'}


def profile(cfg):
    value = cfg.get('narrator', DEFAULT)
    if not isinstance(value, dict) or set(value) != {'name', 'voice'}:
        raise ValueError('Hồ sơ người dẫn cần name và voice')
    label, voice = value['name'], value['voice']
    if not isinstance(label, str) or not label.strip() or len(label) > 32 or not label.isprintable():
        raise ValueError('Tên người dẫn không hợp lệ')
    if not isinstance(voice, str) or not re.fullmatch(r'[A-Za-z0-9_.:-]{1,128}', voice):
        raise ValueError('Mã giọng người dẫn không hợp lệ')
    for person in cfg.get('identities', {}).values():
        if voice.casefold() == person['voice'].casefold() or norm(label) in {
                norm(x) for x in [person['name'], *person.get('aliases', [])]}:
            raise ValueError('Người dẫn cần tên và mã giọng riêng')
    return value


def speaker_info(cfg, shot):
    key = shot.get('speaker', shot['actor'])
    if key == ID:
        return key, profile(cfg)
    return key, cfg.get('identities', {}).get(key)


def caption_text(cfg, shot):
    _, who = speaker_info(cfg, shot)
    text = shot['text']
    if cfg.get('speaker_labels') and who and text.strip():
        return who['name'] + ' • ' + text
    return text
