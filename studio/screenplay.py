"""Offline screenplay director: dialogue, reusable roles, context and catalog assets."""
import re, unicodedata
from .catalog import PALETTES,SHAPES,HAIR
SET_RULES=[('glade',r'rừng đêm|rừng đom đóm'),('festival',r'hội đèn|phố đèn'),
    ('classroom',r'lớp học|trường học|bảng đen'),('forest',r'khu rừng|rừng|tán cây'),
    ('cafe',r'cà phê|quán nước'),('beach',r'bãi biển|bờ biển'),('space',r'vũ trụ|hành tinh'),
    ('workshop',r'xưởng|robot|sửa chữa'),('reef',r'đáy biển|bể cá|san hô|dưới nước'),
    ('roof',r'sân thượng|trăng|bầu trời đêm'),('studio',r'phòng sách|phòng|thư viện')]
ACTIONS_RULES=[
    ('run',r'\bchạy\b'),('jump',r'\bnhảy\b'),('walk',r'\bđi bộ\b|bước tới|bước đi'),
    ('wave',r'vẫy tay|xin chào'),('nod',r'gật đầu'),('shake_head',r'lắc đầu'),
    ('reach',r'vươn tay|với tay'),('celebrate',r'hoan hô|tuyệt quá')]
PROP_RULES=[('book',r'\bsách\b'),('gift',r'hộp quà|món quà'),('lantern',r'đèn lồng'),('plant',r'chậu cây'),('shell',r'vỏ sò|vỏ ốc'),('robot',r'\brobot\b')]
def match(text,table,default=None):
    return next((name for name,pattern in table if re.search(pattern,text,re.I)),default)
def screenplay(text,title=None,registry=None,memory=None):
    from .registry import Registry
    registry=registry or Registry()
    from .director import classify,plan
    from .acting import beats,response
    memory={} if memory is None else memory
    if not isinstance(text,str) or not text.strip():raise ValueError('Kịch bản trống')
    lines=[line.strip() for line in text.splitlines() if line.strip()]
    cast_order=[];actor_names={};actors={};shots=[];stage='studio';present=[]
    def get_actor(n):
        key=registry.resolve(n)
        if key not in cast_order:cast_order.append(key)
        if len(cast_order)>12:raise ValueError('Tối đa 12 vai trong một kịch bản')
        return key
    from .narration import ID,DEFAULT,LABELS,norm
    has_narrator=False
    for line in lines:
        if line.startswith('#') or re.match(r'(?i)^(cảnh|bối cảnh)\s*:',line):
            raw=line.lstrip('#').strip();new=match(raw,SET_RULES)
            if new is None:raise ValueError('Bối cảnh chưa nằm trong danh mục: '+raw)
            stage=new;present=[];continue
        m=re.match(r'^([^:]{1,35}):\s*(.+)$',line)
        role,content=(m[1].strip(),m[2]) if m else ('Mây',line)
        # A name in an existing registry takes precedence over a prose alias.
        offscreen=norm(role) in LABELS and norm(role) not in registry.lookup
        if offscreen:
            has_narrator=True
            target=re.match(r'^\[([^\]]+)\]\s*(.*)$',content)
            if target:
                role,content=target.groups()
                who=get_actor(role.strip())
            elif present:
                who=shots[-1]['actor']
            else:
                raise ValueError('Ghi rõ vai trên hình ở đầu cảnh, ví dụ Lời dẫn: [Mây] Trời vừa tối.')
            if not content.strip():raise ValueError('Thiếu nội dung lời dẫn')
        else:who=get_actor(role)
        action=match(content,ACTIONS_RULES,'emotion')
        if re.search(r'đừng (?:chạy|nhảy|vẫy|đi)|không (?:chạy|nhảy)',content,re.I):action='idle'
        seq=[k for _,k in sorted((m.start(),k) for k,pattern in ACTIONS_RULES for m in re.finditer(pattern,content,re.I))]
        if action=='idle':seq=[]
        track=beats(content,memory.get(who));mood=track[0]['emotion'];memory[who]=track[-1]['emotion']
        listener,gesture=response(mood)
        # Explicit scene headings take precedence; cues on unlabelled prose may change set.
        if not m:stage=match(content,SET_RULES,stage)
        if who not in present:present=(present+[who])[-2:]
        # Strip bracketed stage directions from spoken text only.
        spoken=re.sub(r'\[[^\]]*\]','',content).strip()
        if not spoken:spoken=' '
        words=spoken.split();parts=[' '.join(words[i:i+12]) for i in range(0,len(words),12)] or ['']
        for part in parts:
            prev=shots[-1] if shots else None
            # Stable roles keep the same side regardless of who speaks.
            others=[a for a in present if a!=who]
            x=-.65 if who==min(present,key=str.casefold) else .65
            companions=[{'actor':a,'emotion':listener,'pose':gesture,'x':-x} for a in others]
            prop=match(content,PROP_RULES)
            sh={'text':part,'set':stage,'actor':who,'speaker':ID if offscreen else who,'emotion':mood,'action':action,'x':x if companions else 0,
                'camera':'pull' if mood in ('joy','surprise') else 'push','duration':max(1.2,.5+len(part.split())*.30),
                'transition':'dissolve' if prev and prev['set']!=stage else 'cut'}
            sh['intensity']=track[0]['intensity']
            if len(track)>1:sh['beats']=track
            if 1<len(seq)<=12:sh['actions']=seq
            if companions:
                sh['companions']=companions;sh['gaze']=1 if x<0 else -1
                for a in companions:a['gaze']=-sh['gaze']
            if prop:sh['props']=[{'kind':prop,'x':1.35,'y':-.3,'scale':1.3}]
            if action in ('walk','run'):sh['to_x']=max(-1.4,min(1.4,sh['x']+.65))
            if stage=='reef':sh['fish']=True
            if 'trăng' in content.lower():sh['moon']=True
            shots.append(sh)
    if not shots:raise ValueError('Chưa có lời thoại hoặc mô tả hành động')
    data={'title':title or shots[0]['text'][:60] or 'Kịch bản Mây','format':'16:9','actors':actors,'shots':shots}
    if has_narrator:data.update(narrator=dict(DEFAULT),speaker_labels=True)
    registry.bind(data,cast_order)
    plan(data)
    return data
