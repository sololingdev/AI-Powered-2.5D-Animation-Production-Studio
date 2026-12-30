"""Đổi file JSON của Whisper sang words.json mà timeline.py cần:  python doi_moc.py voice.json words.json"""
import json, sys
goc = json.load(open(sys.argv[1], encoding='utf-8'))
chu = [dict(word=w['word'].strip(), start=round(w['start'], 3), end=round(w['end'], 3)) for s in goc['segments'] for w in s.get('words', [])]
json.dump({'words': chu}, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for i, w in enumerate(chu): print(i, w['start'], w['word'])
