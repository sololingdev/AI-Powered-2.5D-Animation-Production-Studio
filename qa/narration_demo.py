"""Create a non-destructive captioned cut of the original Vừng and Bắp film."""
from pathlib import Path
import sys,copy
root=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(root))
from studio.director import read,plan,dump
from studio.narration import ID,DEFAULT
from studio.vault import pinned,select
from studio.dialogue import compile_track
from studio.projects import atomic_json

src=root/'projects/portrait'
out=root/'projects/narration'
film=read(src/'film.json')
film.update(narrator=DEFAULT,cover=4,music_level=.44,title='Đường về của sao • Đêm hội đèn')
a,b,c,d,e,f=film['shots']
a.update(action_speed=.42,pose='down',intensity=.54)
b.update(pose='point',action_speed=.42,ambience='night')
c.update(pose='down',action='idle',duration=2.6)
c['companions'][0].update(pose='down',action_speed=.45)
d.update(pose='open',action_speed=.35)
e.update(pose='down',action='nod',action_speed=.43,duration=2.6)
e['companions'][0].update(pose='down',action='celebrate',action_speed=.64)
f.update(pose='down',action='nod',action_speed=.34)
f['companions'][0].update(pose='down',action='idle')
opening=dict(actor='Vung',speaker=ID,set='festival',lighting='dusk',text='Đêm hội đèn, có hai bạn nhỏ bị lạc.',framing='wide',camera='pull',action='walk',x=-.85,to_x=.12,emotion='curious',duration=3.2,props=copy.deepcopy(a['props']),cue='none',ambience='night')
ending=copy.deepcopy(f)
ending.update(action_speed=.50,speaker=ID,text='Và ánh sao dẫn cả hai về nhà.',camera='pull',framing='wide',action='idle',emotion='love',duration=3.3,ambience='night',cue='none')
ending.pop('beats')
ending['companions'][0].update(emotion='joy')
ending['props'].append(dict(kind='star',x=0,height=2.47,y=.1,scale=.75,float=.07,spin=14))
film['shots']=[opening,a,b,c,d,e,f,ending]
pinned(plan(film),select(read(src/'cast.json')))
out.mkdir(exist_ok=True)
atomic_json(out/'film.json',film)
cues={str(i):dict(actor=ID,voice=DEFAULT['voice'],text=s['text'],file=f'dan-{i:02}.wav') for i,s in enumerate(film['shots'],1) if s['speaker']==ID}
atomic_json(out/'cues.json',cues)
dub=compile_track(film,out/'dub',cues,out,allow_silent=True)
atomic_json(out/'dub/film.json',dub)
assert plan(dub)['frames']==333
assert not any(s['silent'] for s in dub['shots'] if s['speaker']==ID)
print('Verified source cast and generated',out)
