"""Explicit screenplay interchange for the Blender director. One shot, one cue or silence."""
import json,sys
from pathlib import Path
from .registry import Registry,norm
from .director import plan
from .narration import ID
def required(row,fields):
 for field in fields:
  if field not in row or row[field] is None or row[field]=='':raise ValueError('Thiếu '+field)
def compile_script(doc):
 required(doc,['phim','nhân_vật','cảnh'])
 reg=Registry();ids={};voices={};looks=set()
 for a in doc['nhân_vật']:
  required(a,['tên','nhận_diện','giọng'])
  name=norm(a['tên']);look=norm(a['nhận_diện'])
  if name in ids or name=='dẫn' or look in looks:raise ValueError('Trùng vai hoặc nhận diện '+name)
  looks.add(look);key=reg.resolve(name);ids[name]=key
  if 'look' in a:reg.records[key]['look'].update(a['look'])
  reg.records[key]['traits']=[a['nhận_diện']]
  reg.records[key]['voice']=voices[name]=a['giọng']
 voices['dẫn']='dan'
 film=dict(title=doc['phim'],shots=[],actors={},format='16:9',fps=24,beat=False,captions=True)
 log=[];clock=0
 for sc in doc['cảnh']:
  required(sc,['nơi','bối_cảnh','mục_tiêu','cú_máy'])
  if not sc['cú_máy']:raise ValueError('Cảnh trống')
  for sh in sc['cú_máy']:
   required(sh,['giây','hình','cỡ','máy','khoảnh_khắc','âm_thanh'])
   people=[];names=[]
   for h in sh['hình']:
    required(h,['vai','x','nhìn','tâm_trạng','động_tác'])
    name=norm(h['vai'])
    if name not in ids or name in names:raise ValueError('Vai lạ hoặc bị lặp '+name)
    names.append(name)
    person=dict(actor=ids[name],x=h['x'],emotion=h['tâm_trạng'],action=h['động_tác'],gaze=h['nhìn'])
    if 'nhịp' in h:person['beats']=h['nhịp']
    people.append(person)
   if not people:raise ValueError('Blender cần một chủ thể')
   if sh['cỡ']=='reaction' and len(people)<2:raise ValueError('Cần người nghe để quay phản ứng')
   if any(abs(a['x']-b['x'])<.54 for j,a in enumerate(people) for b in people[:j]):raise ValueError('Hai vai chồng vị trí')
   speech=sh.get('lời',{})
   who=norm(speech['vai']) if speech else None
   if who and who!='dẫn' and who not in names:raise ValueError('Vai nói ngoài danh sách '+who)
   words=speech.get('câu','').strip()
   if speech and not words:raise ValueError('Lời thoại trống')
   shot=dict(**people[0],companions=people[1:],set=sc['bối_cảnh'],framing=sh['cỡ'],camera=sh['máy'],text=words,silent=not words,duration=sh['giây'],lighting=sc.get('sáng','base'),props=sh.get('đạo_cụ',[]))
   if who:shot['speaker']=ID if who=='dẫn' else ids[who]
   film['shots'].append(shot)
   log.append(dict(start=round(clock,3),end=round(clock+sh['giây'],3),id=len(log),speaker=voices[who] if who else None,text=words,location=sc['nơi'],intent=sc['mục_tiêu'],beat=sh['khoảnh_khắc'],sound=sh['âm_thanh'],frame=sh['cỡ'],cast=names))
   clock+=sh['giây']
 reg.bind(film,ids.values());plan(film)
 return film,dict(shots=log,lines=[r for r in log if r['speaker']])
if __name__=='__main__':
 film,notes=compile_script(json.loads(Path(sys.argv[1]).read_text('utf-8-sig')))
 out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
 for name,v in [('film',film),('director',notes)]:
  (out/(name+'.json')).write_text(json.dumps(v,ensure_ascii=False,indent=2),'utf8')
