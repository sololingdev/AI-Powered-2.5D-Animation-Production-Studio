"""Offline scoring, standard library only. Never issues release approval."""
import json,sys,statistics
from pathlib import Path
from collections import Counter
def insist(test):
    if not test:raise ValueError('Phiếu thiếu, trùng, sai đợt hoặc sai định dạng')
def score(key,forms):
    slots=key['slots']
    insist(len(forms)==len(slots)==3 and set(slots)==set(f['id'] for f in forms))
    rows=[]
    for f in forms:
        slot=slots[f['id']]
        insist(f['stage']==key['stage'] and f['batch']==key['batch'] and len(f['results'])==len(slot)==20)
        insist({r['question'] for r in f['results']}==set(slot))
        for r in f['results']:
            a=slot[r['question']]
            insist(type(r['answer']) is int and 0<=r['answer']<=4 and type(r['ms']) is int and r['ms']>=0)
            rows.append(dict(id=f['id'],role=a['role'],group=a['group'],attribute=r['attribute'],note=r['note'],ms=r['ms'],match=r['answer']==a['answer'],selected=a['choices'][r['answer']]))
    points=sum(r['match'] for r in rows)
    return dict(stage=key['stage'],batch=key['batch'],correct=points,total=60,
                threshold_met=points>=54 if key['stage']=='before' else None,
                status='BLOCKED' if key['practice'] else 'REVIEW_REQUIRED',
                by_group={g:[sum(r['match'] for r in rows if r['group']==g),sum(r['group']==g for r in rows)] for g in {r['group'] for r in rows}},
                attributes=Counter(r['attribute'] for r in rows),median_response_ms=statistics.median(r['ms'] for r in rows),
                edit_seconds=key['edit_seconds'],details=rows)
if __name__=='__main__':
    if len(sys.argv)!=5:sys.exit('python cham.py key.json phieu1.json phieu2.json phieu3.json')
    key,*forms=[json.loads(Path(t).read_text(encoding='utf-8-sig')) for t in sys.argv[1:]]
    print(json.dumps(score(key,forms),ensure_ascii=True,indent=2))
