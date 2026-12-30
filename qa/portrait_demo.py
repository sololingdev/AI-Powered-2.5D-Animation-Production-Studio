"""Produce a real film with two deliberately approved original fixtures."""
from pathlib import Path
import sys,subprocess
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from studio import vault as V,portrait as P
from studio.director import read,dump,plan
from fixtures32 import fixture
import may
d=root/'projects/portrait';d.mkdir(exist_ok=True)
def prepare():
    book=V.migrate({k:dict(name=name,voice=k,look={}) for k,name in [('Vung','Vừng'),('Bap','Bắp')]},'Studio QA','Hai vai minh họa')
    for key,i in [('Vung',20),('Bap',29)]:
        path=d/(key+'.png');fixture(i,1)[0].save(path)
        spec=dict(op='draft',book=book,id=key,refs=[V.reference(path.read_bytes(),path.name,'Phim thử',None)])
        draft=P.operations(spec)
        (d/(key+'-sheet.png')).write_bytes(P.un(draft['sheet']))
        book=P.operations({**spec,'op':'approve','confirmed':True,'by':'Studio QA','reason':'Mẫu kiểm thử kỹ thuật, chưa qua chấm mù','token':draft['token']})['book']
    dump(d/'cast.json',book)
    def shot(key,text,duration,framing,camera,moods,action,**extra):
        return dict(actor=key,speaker=key,text=text,duration=duration,framing=framing,camera=camera,emotion=moods[0],beats=[dict(at=round(j/len(moods),3),emotion=m) for j,m in enumerate(moods)],action=action,**extra)
    def duo(other,mood,action):
        v=1 if other=='Bap' else -1
        return dict(x=-.89*v,gaze=v,companions=[dict(actor=other,x=.89*v,gaze=-v,emotion=mood,action=action)])
    star=dict(kind='star',scale=1.2,x=0,height=1.08,y=-.32,float=.065)
    steps=[
        shot('Vung','Bắp ơi, tớ lạc đường rồi!',2.5,'medium','push',['surprise','sad'],'shake_head',set='festival',lighting='dusk',props=[dict(kind='lantern',held_by='Vung',hand=1)]),
        shot('Bap','Suỵt… Có gì nhấp nháy bên kia kìa.',2.7,'two','orbit',['curious','surprise'],'nod',set='festival',lighting='moon',**duo('Vung','curious','idle')),
        shot('Vung','Một ngôi sao lạc đường!',2.4,'two','pull',['curious','joy'],'reach',set='glade',lighting='lantern',props=[{**star,'x':.10,'height':2.98,'flight':[0,1.08,.16],'spin':110}],transition='dissolve',**duo('Bap','surprise','nod')),
        shot('Bap','Mình đưa bạn ấy về trời nhé!',2.5,'medium','pan',['focus','love'],'nod',set='glade',lighting='gold',gaze=-.6),
        shot('Vung','Một… hai… ba!',2.4,'two','push',['focus','wish','joy'],'celebrate',set='glade',lighting='lantern',props=[{**star,'flight':[.1,3.8,.14],'spin':160}],**duo('Bap','joy','celebrate')),
        shot('Bap','Kìa, cả khu rừng sáng lên rồi!',2.8,'two','pull',['surprise','joy'],'wave',set='glade',lighting='gold',props=[dict(kind='lantern',held_by='Vung',hand=1)],**duo('Vung','love','nod'))]
    film=V.adopt(dict(title='Đường về của sao',fps=15,format='16:9',beat=False,music='@moon',music_level=.52,speaker_labels=True,shots=steps),V.select(book))
    dump(d/'film.json',film)
    dump(d/'smoke.json',V.adopt(dict(title='Hai vai',fps=12,shots=[dict(steps[1],duration=.9)]),V.select(book)))
if __name__=='__main__':
    if not (d/'cast.json').exists() or '--prepare' in sys.argv:prepare()
    src=d/'film.json';V.pinned(plan(read(src)),V.select(read(d/'cast.json')))
    output=may.pipeline(src,'render','demo',threads=10)
    print(output,flush=True)
    for k,row in read(src)['identities'].items():
        for name,sha in row['passport']['portrait']['hashes'].items():
            assert V.digest((output/'parts'/k/(name+'.png')).read_bytes())==sha
    subprocess.run([may.blender(),'-b',str(output/'film.blend'),'-t','2','--python-exit-code','1','-P',str(root/'qa/inspect_blend.py'),'--',str(output/'timeline.json')],check=True)
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(output/'video.mp4'),'-f','null','-'],check=True)
    print('Demo validated',output)
