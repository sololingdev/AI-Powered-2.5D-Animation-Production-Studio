from .catalog import *
from .acting import ALL as MOODS
import os,re,json,math,unicodedata,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def dump(p,obj):
    Path(p).write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def pick(v,opts,k):
    if v not in opts:raise ValueError(f'{k}: {v!r} ngoài {list(opts)}')
    return v
def num(v,a,b,k):
    if type(v) not in [float,int] or not a<=v<=b:raise ValueError(f'{k} cần nằm trong {a}…{b}')
    return v
def classify(text):
    from .acting import sense
    return sense(text)
def direct(text):
    shots=[];bg='studio'
    for phrase in re.split(r'(?<=[.!?…])\s+|[\r\n]+',text.strip()):
        words=phrase.split()
        while words:
            t=' '.join(words[:12]);words=words[12:];i=len(shots)
            for pat,b in [('nhà|phòng|bàn|kệ|xưởng','studio'),('trăng|trời|sao đêm|mây|sân thượng','roof'),('cá|bể|biển|nước|san hô','reef'),('rừng|cây cổ thụ','forest'),('lớp học|trường học|bảng đen','classroom'),('cà phê|quán nước','cafe'),('bãi biển|bờ biển','beach'),('vũ trụ|hành tinh','space'),('xưởng|robot|sửa chữa','workshop')]:
                if re.search(pat,t,re.I):bg=b
            mood=classify(t)
            fish=bg=='reef'
            cam={'anger':'snap','love':'orbit','sad':'pull','fear':'tilt','joy':'pull'}.get(mood,CAMS[i%5])
            shots.append(dict(text=t,emotion=mood,set=bg,fish=fish,x=-.27 if fish else 0,moon='trăng' in t.lower(),camera=cam,
               transition=('dissolve' if i and shots[-1]['set']!=bg else 'cut'),duration=max(1.5,.46+len(t.split())*.32)))
    return {'title':shots[0]['text'][:60] if shots else '', 'shots':shots}
def ai(topic,providers=None):
    endpoint=os.environ.get('MAY_AI_URL','')
    if not providers and not endpoint.startswith(('https://','http://localhost:','http://127.0.0.1:')):raise ValueError('Cần MAY_AI_URL HTTPS hoặc localhost')
    system=f"""Viết phim ngắn tiếng Việt. Chỉ trả JSON với title, actors (tùy chọn, ID Latin), shots.
Cảnh 1.2–4 giây, tối đa 10 từ/cảnh, có mở/kết. Mỗi cảnh có text, set, emotion, camera, duration, transition.
Danh mục bối cảnh {SETS}; cảm xúc {list(MOODS)}; camera {CAMS}; chuyển {CUTS}; hành động {ACTIONS}; đạo cụ {PROPS}.
Có thể dùng actor (main hoặc ID actors), speaker, companions (actor, emotion, pose, x, action), props (kind,x,y,scale), moon, fish, action, to_x.
Không tạo tên file, đường dẫn hoặc lệnh. Không invent danh mục. Với 2 vai, đặt x=-0.65 và x=0.65."""
    body={'model':os.environ.get('MAY_AI_MODEL',''),'messages':[{'role':'system','content':system},{'role':'user','content':topic}]}
    hdr={'Content-Type':'application/json'}
    if os.getenv('MAY_AI_KEY'):hdr['Authorization']='Bearer '+os.environ['MAY_AI_KEY']
    if providers:
        from .providers import request_chat
        raw=request_chat(providers,body['messages'])
    else:
        req=urllib.request.Request(endpoint,data=json.dumps(body).encode(),headers=hdr)
        with urllib.request.urlopen(req,timeout=80) as r: raw=json.load(r)['choices'][0]['message']['content']
    data=json.loads(re.sub(r'^```(?:json)?\s*|\s*```$','',raw.strip()))
    allowed={'text','set','emotion','camera','duration','transition','moon','fish','actor','speaker','companions','props','pose','action','x','to_x','action_speed','continuous','beats','actions','reach_target','gaze'}
    if not isinstance(data,dict) or not isinstance(data.get('shots'),list) or not 1<=len(data['shots'])<=60:raise ValueError('AI trả dữ liệu không hợp lệ')
    result={'title':str(data['title'])[:100],'shots':[{k:v for k,v in sh.items() if k in allowed} for sh in data['shots']]}
    if data.get('actors'):
        if not isinstance(data['actors'],dict) or len(data['actors'])>12:raise ValueError('AI trả danh sách nhân vật không hợp lệ')
        result['actors']={k:{a:b for a,b in v.items() if a in ('palette','shape','hair','size','colors')} for k,v in data['actors'].items()}
    plan(result)
    return result

def actor(p):
    colors=p.get('colors',PALETTES[pick(p.get('palette','berry'),PALETTES,'palette')])
    if len(colors)!=5 or not all(re.fullmatch('#[0-9a-fA-F]{6}',x) for x in colors):raise ValueError('Cần 5 mã màu #RRGGBB')
    return dict(**{k:pick(p.get(k,v[0]),v,k) for k,v in FIELDS.items()},colors=colors,shape=pick(p.get('shape','round'),SHAPES,'shape'),hair=pick(p.get('hair','wave'),HAIR,'hair'),size=num(p.get('size',1),.55,1.25,'size'))
def plan(project):
    extra=set(project)-set(DEFAULT)-set(FIELDS)-{'shots','colors','voice','words','phonemes','width','cover','cast_lock','identities','backdrop','speaker_labels','narrator'}
    if extra: raise ValueError('Trường dự án không rõ: '+str(extra))
    cfg={**DEFAULT,**project}
    if not isinstance(cfg['title'],str) or not isinstance(cfg['shots'],list):raise ValueError('Cần tên phim và danh sách shots')
    cfg.setdefault('speaker_labels',False)
    for k in ['beat','captions','speaker_labels']:
        if type(cfg[k])!=bool:raise ValueError(k+' phải là boolean')
    fps=pick(cfg['fps'],[12,15,24,25,30],'fps')
    pick(cfg['format'],['9:16','16:9','1:1'],'format')
    for k in ['music_level','sfx_level','voice_level','intensity']:num(cfg[k],0,2,k)
    num(cfg['bpm'],40,220,'bpm')
    if type(cfg['seed'])!=int:raise ValueError('seed cần là số nguyên')
    cast={'main':actor(cfg)}
    for key,v in cfg['actors'].items():
        if key.lower()=='main' or not re.fullmatch('[A-Za-z][A-Za-z0-9_-]{0,30}',key):raise ValueError('Tên nhân vật không hợp lệ')
        cast[key]=actor(v)
    if not project.get('shots'):raise ValueError('Thiếu phân cảnh')
    from .narration import ID,profile
    if 'narrator' in cfg or any(isinstance(item,dict) and item.get('speaker')==ID for item in project['shots']):
        cfg['narrator']=dict(profile(cfg))
    timeline=[];cursor=0;elapsed=0; beat=60/cfg['bpm']
    for i,raw in enumerate(project['shots']):
        bad=set(raw)-set(SHOT)-{'silent','ambience','framing','lighting','aperture','pose','intensity','cue_time','start','end','index','companions','speaker','props','action','to_x','action_speed','continuous','beats','actions','reach_target','gaze'}
        if bad:raise ValueError(f'Cảnh {i+1}: khóa lạ {bad}')
        s={**SHOT,**raw}; s['index']=i+1
        if not isinstance(s['text'],str) or len(s['text'])>240:raise ValueError('Giới hạn 240 ký tự/cảnh')
        for k,opts in dict(emotion=MOODS,set=SETS,camera=CAMS,transition=CUTS,cue=CUES,actor=cast,easing=['smooth','linear','in','out','back']).items():pick(s[k],opts,k)
        pick(s.get('ambience','none'),['none','wind','surf','night'],'ambience')
        for k in ['fish','moon','silent']:
            s.setdefault(k,False)
            if type(s[k])!=bool:raise ValueError(k+' phải là boolean')
        s.setdefault('intensity',cfg['intensity']);s.setdefault('pose',MOODS[s['emotion']][5])
        pick(s['pose'],POSES,'pose')
        companions=s.get('companions',[])
        if not isinstance(companions,list) or len(companions)>3:raise ValueError('Tối đa 3 nhân vật phụ/cảnh')
        def motion_fields(a,src):
            if 'actions' in src:
                seq=src['actions']
                if not isinstance(seq,list) or not 1<=len(seq)<=12:raise ValueError('Cần 1–12 hành động')
                a['actions']=[pick(x,ACTIONS,'action') for x in seq]
            if 'reach_target' in src:
                x,z=src['reach_target'];a['reach_target']=[num(x,-.49,.49,'x'),num(z,-.49,.49,'z')]
            if 'gaze' in src:a['gaze']=num(src['gaze'],-1,1,'gaze')
            if 'beats' in src:
                last=-1
                for j,b in enumerate(src['beats']):
                    at=num(b['at'],0,1,'at')
                    if (not j and at!=0) or at<=last:raise ValueError('Mốc cảm xúc không tăng')
                    pick(b['emotion'],MOODS,'emotion');num(b.get('intensity',.82),0,2,'intensity');last=at
                a['beats']=src['beats']
            if 'action' in src:a['action']=pick(src['action'],ACTIONS,'action')
            if 'to_x' in src:a['to_x']=num(src['to_x'],-1.65,1.65,'to_x')
            if 'action_speed' in src:a['action_speed']=num(src['action_speed'],.25,2.5,'action_speed')
            if 'continuous' in src:
                if type(src['continuous'])!=bool:raise ValueError('continuous phải là boolean')
                a['continuous']=src['continuous']
        motion_fields(s,s)
        used={s['actor']};normalized=[]
        for person in companions:
            if not isinstance(person,dict) or set(person)-{'actor','emotion','pose','intensity','x','action','to_x','action_speed','continuous','beats','actions','reach_target','gaze'}:raise ValueError('Nhân vật phụ không hợp lệ')
            name=pick(person.get('actor'),cast,'actor')
            if name in used:raise ValueError('Nhân vật không được xuất hiện hai lần trong một cảnh')
            used.add(name)
            emotion=pick(person.get('emotion','neutral'),MOODS,'emotion')
            normalized.append(dict(actor=name,emotion=emotion,pose=pick(person.get('pose',MOODS[emotion][5]),POSES,'pose'),
                intensity=num(person.get('intensity',cfg['intensity']),0,2,'intensity'),x=num(person.get('x',.72),-1.65,1.65,'x')))
            motion_fields(normalized[-1],person)
        if companions:s['companions']=normalized
        if len({k.casefold() for k in used})!=len(used):raise ValueError('Trùng mã diễn viên')
        from .registry import fingerprint
        looks=[fingerprint({k:v for k,v in cast[a].items() if k!='size'}) for a in used]
        if len(set(looks))!=len(looks):raise ValueError('Hai vai cùng tạo hình trong cảnh '+str(i+1))
        if 'speaker' in s:pick(s['speaker'],used|{ID},'speaker')
        from .cinema import LIGHT,FRAMING
        pick(s.get('lighting','base'),LIGHT,'lighting');pick(s.get('framing','classic'),FRAMING,'framing')
        num(s.get('aperture',0),0,64,'aperture')
        props=s.get('props',[])
        if s.get('framing')=='insert' and (not props or 'held_by' in props[0]):raise ValueError('Cận vật cần đạo cụ tự do')
        if not isinstance(props,list) or len(props)>6:raise ValueError('Tối đa 6 đạo cụ/cảnh')
        for prop in props:
            if not isinstance(prop,dict) or set(prop)-{'kind','x','y','scale','held_by','hand','height','float','spin','flight'}:raise ValueError('Đạo cụ không hợp lệ')
            for k,lo,hi in [('height',0,5),('float',0,1),('spin',-360,360)]:num(prop.get(k,0),lo,hi,k)
            if 'held_by' in prop and any(prop.get(k) for k in ('height','float','spin','flight')):raise ValueError('Đạo cụ cầm tay chỉ theo tay')
            if 'flight' in prop:
                x,z,arc=prop['flight'];num(x,-3,3,'flight.x');num(z,0,5,'flight.z');num(arc,-1,2,'flight.arc')
                if arc<0 and min(z,prop.get('height',0))+arc<0:raise ValueError('Đạo cụ bay dưới sàn')
            pick(prop.get('kind'),PROPS,'prop')
            if 'held_by' in prop:pick(prop['held_by'],used,'held_by');pick(prop.get('hand',1),(-1,1),'hand')
            num(prop.get('x',0),-3,3,'prop.x');num(prop.get('y',.1),-1,3,'prop.y');num(prop.get('scale',1),.4,2,'prop.scale')


        for k,ab in dict(duration=(.4,60),zoom=(.65,1.55),pitch=(-22,22),roll=(-25,25),orbit=(-32,32),move=(0,2),intensity=(0,2),shake=(0,1),light=(.15,2.5),warmth=(-1,1),fade=(0,2),lead=(-.4,.4),x=(-1.65,1.65)).items():num(s[k],*ab,k)
        elapsed+=s['duration']
        end=round((round(elapsed/beat)*beat if cfg['beat'] else elapsed)*fps)
        if end-cursor<max(3,round(.3*fps)):raise ValueError(f'Cảnh {i+1} quá ngắn sau căn nhịp, tăng duration hoặc tắt beat')
        s.update(start=cursor,end=end);cursor=end
        s['fade']=min(s['fade'],(s['end']-s['start'])/fps*.45)
        s['cue_time']=num(s.get('cue_time',.15),0,1,'cue_time')
        if s['cue']=='auto':s['cue']={'joy':'bubble','anger':'knock','love':'bubble','surprise':'click','focus':'keys','sad':'none','curious':'tap'}.get(s['emotion'],'paper')
        if timeline and timeline[-1]['set']==s['set']:
            previous={p['actor']:p for p in [timeline[-1],*timeline[-1].get('companions',[])]}
            for person in [s,*s.get('companions',[])]:
                if person.get('continuous') and person['actor'] in previous:
                    prev=previous[person['actor']]
                    person['x']=prev.get('to_x',prev['x'])
        timeline.append(s)
    cfg.update(shots=timeline,cast=cast,frames=cursor,seconds=cursor/fps)
    from .registry import verify
    verify(cfg)
    return cfg
