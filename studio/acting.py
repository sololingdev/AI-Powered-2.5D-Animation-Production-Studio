"""Vietnamese dialogue beats. Explicit directions win, unknown lines are flagged."""
import re,unicodedata
from .catalog import MOODS
# label, foundation, gaze, mouth, brow, tilt, pose, rate, language cues
ROWS=[
('longing','Nhớ nhung','sad','side','frown',.72,7,'hug',.43,'nhớ mẹ|nhớ bố|nhớ nhà|nhớ cậu|nhớ quá'),
('guilt','Hối lỗi','sad','closed','grimace',1,13,'hug',.5,'xin lỗi|tại tớ|ân hận|hối hận'),
('brave','Vững lòng','proud','normal','smile',-.22,-5,'hip',1,'hết sợ|không (?:còn )?sợ|dũng cảm'),
('hurt','Tổn thương','sad','tear','flat',.77,10,'guard',.57,'không (?:còn )?vui|tổn thương|làm vỡ|đau lòng'),
('forced','Cười gượng','shy','tear','smirk',.93,8,'down',.59,'cười gượng|cố (?:mỉm )?cười'),
('alarm','Báo động','fear','wide','teeth',-.5,-6,'stop',2,'đừng chạy|dừng lại|coi chừng|cẩn thận'),
('dread','Lo âu','fear','side','o',1,4,'guard',1.3,'lo lắng|bất an|lo quá|lo cho'),
('comfort','An ủi','love','normal','smile',.71,8,'open',.6,'đừng lo|đừng sợ|có tớ|đừng khóc|đừng buồn|không sao đâu'),
('shock','Chết lặng','surprise','tiny','flat',.1,0,'down',.23,'chết lặng|sững sờ|đứng im|sững người'),
('lost','Hốt hoảng','fear','wide','gasp',.95,8,'open',1.9,'biến mất|thất lạc|mất tích'),
('awe','Kinh ngạc','wish','star','gasp',.6,-12,'open',1.15,'kỳ diệu|kì diệu|lung linh|lấp lánh'),
('doubt','Hoài nghi','confused','half','o',-.4,14,'think',.8,'thật sao|chắc chứ|nghi ngờ|hoài nghi'),
('tender','Trìu mến','love','closed','smile',.55,11,'hug',.52,'trìu mến|dịu dàng|ôm lấy'),
('envy','Ghen tị','anger','side','flat',-.87,-5,'hip',.81,'ghen tị|ghen tuông'),
('lonely','Cô đơn','sad','look','flat',.87,4,'hug',.42,'cô đơn|một mình|lẻ loi'),
('cry','Bật khóc','sad','tear','gasp',1.2,12,'hug',1.57,'bật khóc|nức nở|òa khóc'),
('suppress','Nén khóc','sad','tear','grimace',.7,6,'down',.73,'nén khóc|nín khóc|mím môi'),
('rage','Phẫn nộ','anger','sharp','gasp',-1.26,-7,'fist',3,'phẫn nộ|nổi điên|giận dữ'),
('irritated','Khó chịu','anger','half','frown',-.69,3,'hip',1.4,'khó chịu|cáu|bực mình'),
('hope','Hy vọng','wish','look','smile',.7,-10,'hug',.83,'hy vọng|hi vọng|mong sao'),
('gratitude','Biết ơn','love','happy','smile',.55,6,'hug',.81,'cám ơn|cảm ơn|biết ơn'),
('panic','Hoảng loạn','fear','tiny','teeth',1.22,9,'guard',3.1,'hoảng loạn|kinh hãi|hoảng hốt'),
('resolve','Kiên quyết','focus','sharp','flat',-1.1,-2,'fist',1.05,'không bỏ cuộc|quyết tâm|cố lên'),
('disappointed','Hụt hẫng','sad','half','grimace',.56,11,'down',.56,'hụt hẫng|thất vọng'),
('realize','Vỡ lẽ','relief','wide','smile',.4,-8,'point',1.2,'thì ra|hóa ra|hoá ra|nhận ra'),
('hesitate','Ngập ngừng','shy','side','o',.53,10,'think',.78,'ngập ngừng|do dự|phân vân'),
('excited','Phấn khích','joy','star','laugh',-.1,-11,'cheer',2.1,'tuyệt quá|phấn khích|hoan hô'),
('fatigue','Kiệt sức','sleepy','half','flat',.33,13,'down',.39,'kiệt sức|mệt lả'),
('peace','An tâm','calm','closed','smile',.11,-4,'down',.44,'an tâm|yên tâm|không còn buồn|hết buồn'),
('listen','Lắng nghe','neutral','normal','flat',.3,6,'down',.63,'lắng nghe|chú ý')]
ALL=dict(MOODS)
for key,label,parent,eyes,mouth,brow,tilt,pose,rate,words in ROWS:
    ALL[key]=(label,eyes,mouth,brow,tilt,pose,MOODS[parent][6],rate,words)
def sense(line,previous=None):
    text=unicodedata.normalize('NFC',line).casefold().strip()
    if re.search(r'không (còn )?sợ|hết sợ',text):return 'brave'
    if re.search(r'đừng (lo|sợ)|có tớ đây',text):return 'comfort'
    if text.strip(' .!…') in ('tớ ổn mà','mình ổn mà','không sao') and previous in ('hurt','cry','sad','suppress','lost'):return 'forced'
    if re.search('không (còn )?(giận|lo|buồn)|hết giận',text):return 'relief'
    for k,*_,w in ROWS:
        if re.search(r'(?<!\w)(?:'+w+r')(?!\w)',text):return k
    m=[(len(w),k) for k,v in MOODS.items() for w in v[-1].split('|') if w and re.search(r'(?<!\w)'+re.escape(w)+r'(?!\w)',text)]
    if m:return max(m)[1]
    return 'curious' if '?' in text else 'neutral'
def beats(text,prev=None):
    parts=[x for x in re.split(r'\s*(?:,? nhưng | rồi sau đó | sau đó |[;…]|(?<=\])\s*(?=\[))\s*',text,flags=re.I) if x.strip()]
    states=[]
    for part in parts or [text]:
        state=sense(part,prev)
        if not states or state!=states[-1]['emotion']:
            states.append(dict(emotion=state,intensity=1.18 if '!' in part else .56 if 'khẽ' in part or 'nhẹ nhàng' in part else .82))
        prev=state
    return [dict(a,at=round(i/len(states),5)) for i,a in enumerate(states)]
def response(m):
    if m in ('cry','hurt','sad','lost','fear','dread','lonely','longing','guilt','suppress'):return 'comfort','open'
    if m in ('joy','love','excited','proud','brave','relief','gratitude'):return 'joy','open'
    if m in ('anger','rage','alarm'):return 'dread','guard'
    if m in ('curious','confused','doubt'):return 'focus','think'
    return 'listen','down'
