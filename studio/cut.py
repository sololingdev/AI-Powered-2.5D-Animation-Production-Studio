"""Compile the timed delivery and the literary script; directions never become speech."""
from pathlib import Path
import re,json
ROLES=dict(zip(['MÂY','CÁ NÓC','BÀ NGOẠI','MẸ','BỐ','BÁC TƯ','MC SỰ KIỆN','NGƯỜI DẪN CHUYỆN'],['may','fish','ba','me','bo','tu','mc','dan']))
def seconds(s):
 h,m,t=s.replace(',','.').split(':')
 return 3600*int(h)+60*int(m)+float(t)
def compile_text(script,srt):
 blocks=re.split(r'(?m)^(?:CẢNH \d\d \||05\. CẢNH SAU DANH ĐỀ)',script.split('06. ĐỊNH HƯỚNG MỸ THUẬT,')[0])
 cues=[]
 for p in srt.strip().split('\n\n'):
  n,t,*words=p.splitlines()
  a,b=map(seconds,t.split(' --> '))
  cues.append((a,b,' '.join(words)))
 scenes=[]; lines=[];i=0
 for k,b in enumerate(blocks[1:],1):
  scenes.append(dict(id=k,script=b.strip()))
  who=None
  for m in re.finditer(r'(?m)^('+'|'.join(ROLES)+r')(?: \((.*)\))? *$|^ +“([^”]+)”',b):
   if m[1]:
    who=ROLES[m[1]];note=m[2] or ''
    continue
   v=' '.join(m[3].split())
   if i>=len(cues) or not who:raise ValueError(v)
   start=cues[i][0];phrase=''
   while phrase!=v:
    if i>=len(cues):raise ValueError(v)
    _,stop,w=cues[i];i+=1;phrase=(phrase+' '+w).strip()
    if not v.startswith(phrase):raise ValueError((k,v,phrase))
   lines.append(dict(scene=k,id=len(lines),speaker=who,note=note,text=v,start=start,end=stop))
 if i!=len(cues):raise ValueError(cues[i:])
 return dict(scenes=scenes,lines=lines)
if __name__=='__main__':
 d=Path('tet')
 doc=compile_text(*( (d/p).read_text('utf-8-sig') for p in ['story.txt','source.srt']))
 print(len(doc['scenes']),len(doc['lines']))
 (d/'cut.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2),'utf8')
