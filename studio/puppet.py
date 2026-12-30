"""Procedural paper pieces for the Blender armature. No external image service."""
import math, colorsys
from PIL import Image,ImageDraw,ImageColor,ImageFont
from .catalog import *
from .acting import ALL as MOODS
INK='#1e1c3b'; WHITE='#fff9e8'
def mix(c,d,t):
    return '#%02x%02x%02x'%tuple(round(a*(1-t)+b*t) for a,b in zip(ImageColor.getrgb(c),ImageColor.getrgb(d)))
class Art:
    def __init__(self):
        self.img=Image.new('RGBA',(640,640)); self.d=ImageDraw.Draw(self.img)
    def dot(self,x,y,r,c,ry=None,w=0,ink=INK):
        ry=ry or r
        self.d.ellipse((x-r,y-ry,x+r,y+ry),fill=c,outline=ink if w else None,width=w)
    def path(self,pts,c,w):
        self.d.line(pts,c,w,joint='curve')
        for x,y in (pts[0],pts[-1]):self.dot(x,y,w/2,c)
    def curve(self,p,q,r,c,w):
        self.path([tuple(round((1-t)**2*a+2*(1-t)*t*b+t*t*d) for a,b,d in zip(p,q,r)) for t in [i/20 for i in range(21)]],c,w)
    def box(self,xy,r,c,w=0,ink=INK):
        self.d.rounded_rectangle(xy,r,c,ink if w else None,w)
    def poly(self,pts,c,w=0):
        self.d.polygon(pts,c)
        if w:self.path(pts+[pts[0]],INK,w)
    def heart(self,x,y,r,c):
        self.poly([(x+r*math.sin(t)**3,y-r*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/16) for t in [i*.062832 for i in range(100)]],c)
    def star(self,x,y,r,c,n=5):
        self.poly([(x+math.sin(i*math.pi/n)*r*(.43 if i%2 else 1),y-math.cos(i*math.pi/n)*r*(.43 if i%2 else 1)) for i in range(n*2)],c)
    def save(self,path,sz=512):
        self.img.resize((sz,sz),Image.Resampling.LANCZOS).save(path,compress_level=2)
def costume(out,a):
    shirt,pants,accent,skin,hair=a['colors']
    dark=mix(shirt,INK,.32); pale=mix(shirt,WHITE,.32); shadow=mix(skin,'#a53335',.26)
    p=Art()
    for x in [105,535]:
        p.dot(x,360,54,skin,57,11);p.dot(x,360,31,shadow)
    shape=a['shape']
    def face(x,y,w,h,c):
        if shape=='square':p.box((x-w,y-h,x+w,y+h),130,c)
        else:p.dot(x,y,w,c,h)
    w,h=(211,239) if shape=='oval' else (230,213)
    if shape in FACES:
        style,n=shape.split('-');n=int(n)
        w,h={'soft':(218,207),'heart':(219,215),'pear':(215,235),'long':(198,233),'wide':(236,202)}[style]
        w+=n*3;h+=n*2
        def face(x,y,w,h,c):
            power={'soft':.77,'heart':1.,'pear':1.,'long':.86,'wide':.69}[style]
            pts=[]
            for j in range(96):
                t=j*math.pi/48;u=math.sin(t);v=math.cos(t)
                pts.append((x+w*math.copysign(abs(u)**power,u)*(1+{'heart':-.2,'pear':.2}.get(style,0)*v),y+h*math.copysign(abs(v)**power,v)))
            p.poly(pts,c)
    face(320,331,w+11,h+11,INK);face(320,331,w,h,shadow);face(320,319,w-3,h-7,skin)
    if a['hair']=='bun':
        for x in (162,478):
            p.dot(x,112,92,hair,w=10);p.dot(x-19,68,35,mix(hair,'#9075cc',.35),15)
    p.dot(318,240,253,hair,170,12)
    face(320,352,w-1,h-24,skin)
    p.dot(318,177,225,hair,83)
    for x,y,rx,ry in [(120,249,48,82),(527,236,46,90),(420,190,75,65),(226,172,104,78)]:
        p.dot(x,y,rx,hair,ry)
    if a['hair']=='spike':p.poly([(87,217),(50,84),(178,129),(230,27),(330,122),(460,32),(521,183)],hair)
    elif a['hair']=='wave':
        p.curve((304,152),(302,14),(405,61),hair,31)
        p.curve((290,154),(260,48),(212,61),hair,22)
    else:p.path([(174,163),(319,119),(471,163)],accent,16)
    p.curve((128,197),(165,117),(256,123),mix(hair,'#a994fe',.28),20)
    p.dot(277,122,10,mix(hair,'#a994fe',.35))
    if a.get('star_pin'):p.star(485,196,37,accent);p.star(528,166,16,WHITE,4)
    for x in [170,470]:
        p.dot(x,422,48,mix(skin,'#ff5770',.53),23)
        for u in (-13,1,15):p.path([(x+u-2,425),(x+u+3,418)],mix(skin,WHITE,.5),4)
    p.dot(320,401,9,shadow,6)
    from .design import features,garment
    features(p,a)
    p.save(out/'head.png',640)
    p=Art()
    p.box((109,64,531,577),119,dark,18)
    p.box((131,82,499,529),108,shirt)
    p.box((143,463,497,550),36,dark)
    p.path([(158,485),(480,485)],pale,6)
    p.box((86,49,554,190),70,dark,15); p.box((110,57,525,154),48,shirt)
    p.poly([(198,99),(318,218),(450,99)],accent,10)
    p.box((216,285,424,438),43,dark,8)
    if a.get("star_pin"):p.star(320,362,56,accent)
    for x in [213,422]:p.path([(x,159),(x,234)],WHITE,12);p.dot(x,237,11,INK)
    if a.get('outfit','hoodie')!='hoodie':p=Art();garment(p,a)
    p.save(out/'body.png',384)
    for name in ['upper','lower','leg','foot']:
        p=Art()
        if name in ('upper','lower'):
            p.box((165,49,475,589),145,shirt,22)
            p.path([(221,200),(221,340)],pale,19)
            if name=='lower':
                p.box((167,233,474,348),38,dark,17)
                p.dot(320,459,146,skin,151,21);p.dot(214,422,64,skin,74,16);p.dot(248,435,61,skin)
        else:
            p.box((150,42,490,590),94,pants,24)
            p.path([(223,124),(223,384)],mix(pants,'#ada3ff',.37),17)
            if name=='foot':
                p.box((101,303,537,565),99,shirt,20)
                p.box((83,463,556,571),48,WHITE,20)
                p.path([(254,378),(388,378)],WHITE,24)
        p.save(out/(name+'.png'),192)
def eyes(name,blink=False):
    p=Art(); _,kind,_,slope,*_=MOODS[name]
    for s in (-1,1):
        x=320+s*87;y=354
        k='closed' if blink or (kind=='wink' and s==1) else kind
        if k in ('happy','closed','half'):
            p.curve((x-40,y),(x,y+(-54 if k=='happy' else 30 if k=='closed' else 0)),(x+40,y),INK,14)
        elif k=='heart':p.heart(x,y,54,'#e82665');p.dot(x-19,y-16,10,WHITE)
        elif k=='star':p.dot(x,y,54,INK);p.star(x,y,43,'#ffcf45')
        else:
            r=54 if k in ('tiny','wide') else 46
            p.dot(x,y,r,WHITE,r+4,9)
            u=x+(17 if k in ('side','look') else 0)
            v=y+(12 if k=='side' else -9 if k=='look' else 1)
            pr=15 if k=='tiny' else 34 if k in ('tear','wide') else 29
            p.dot(u,v,pr,INK,pr+5)
            p.dot(u+4,v+pr*.55,pr*.6,'#594a88',pr*.25)
            p.dot(u-9,v-12,10,WHITE);p.dot(u+9,v-1,4,WHITE)
            if k=='tear':
                p.box((x-35,y+21,x+35,y+35),7,'#73dcfa');p.dot(x+s*27,409,12,'#87e9ff',23)
        by=293-(11 if k in ('wide','tiny','look') else 0)+(s*9 if name in ('confused','curious') else 0)
        p.curve((x-34*s,by-14*slope),(x,by-14),(x+34*s,by+14*slope),INK,12)
    return p
def mouth(m):
    p=Art(); x,y=320,451
    if m in ['smile','smirk','frown','flat','grimace','M']:
        p.curve((x-38,y),(x,y+dict(smile=37,smirk=22,frown=-34,flat=0,grimace=-20,M=1)[m]),(x+38,y+(-14 if m=='smirk' else 8 if m=='grimace' else 0)),INK,11)
    elif m in ('teeth','E','F'):
        p.box((x-46,y-14,x+46,y+16),14,WHITE,8)
        if m=='teeth':p.path([(x-36,y),(x+36,y)],INK,4)
        if m=='F':p.dot(x,y+10,31,'#d66762',9)
    else:
        w,h={'o':(16,18),'O':(24,30),'U':(17,23),'A':(35,35),'gasp':(31,42),'laugh':(49,34)}[m]
        p.dot(x,y,w,INK,h);p.dot(x,y+.44*h,.61*w,'#ff7477',h*.35)
        if m=='laugh':p.box((x-33,y-22,x+33,y-10),6,WHITE)
    return p
def accent(kind):
    p=Art(); gold='#ffd253'
    if kind=='heart':p.heart(317,329,227,'#ff4272');p.dot(222,228,45,'#ffabbd',26)
    if kind in ('sun','star','spark'):
        p.star(288,325,207,gold,5 if kind=='star' else 4)
        p.star(494,158,92,WHITE,4);p.star(471,474,65,'#ff9264',4)
    if kind in ('cross','anger'):
        for i in [-1,1]:
            for j in [-1,1]:p.curve((320+i*37,320+j*195),(320+i*32,320+j*48),(320+i*182,320+j*33),'#ff515c',55)
    if kind in ('drop','rain'):
        for x,y,r in ([(320,385,122)] if kind=='drop' else [(183,367,72),(367,252,69),(448,488,56)]):
            p.poly([(x-r,y),(x,y-2*r),(x+r,y)],'#58caff');p.dot(x,y,r,'#58caff');p.dot(x-r*.35,y,r*.25,WHITE)
    if kind in ('question','bang','sleep'):
        font=ImageFont.truetype(str(__import__('pathlib').Path(__file__).resolve().parents[1]/'assets/fonts/Nunito_700Bold.ttf'),470)
        p.d.text((320,280),dict(question='?',bang='!',sleep='z')[kind],font=font,anchor='mm',fill=gold,stroke_width=17,stroke_fill=INK)
    return p
def fish():
    p=Art()
    p.poly([(421,321),(601,168),(562,320),(604,465)],'#ff9265',16)
    p.dot(281,306,220,'#ff9243',197,16)
    p.dot(266,334,194,'#ffd257',167);p.dot(248,390,157,'#ffe9a0',109)
    for x in [175,302]:
        p.dot(x,286,50,WHITE,61,10);p.dot(x-16,285,27,INK,39);p.dot(x-20,273,10,WHITE)
    p.dot(228,370,17,INK,22);p.dot(358,363,34,'#ff9059',17)
    p.dot(427,349,62,'#ff8246',39,9)
    for x,y in [(138,194),(193,156),(272,149),(348,180),(414,246)]:p.dot(x,y,13,'#dd6237')
    return p
def generate(folder,actors):
    folder.mkdir(exist_ok=True,parents=True)
    for key,actor in actors.items():
        dest=folder/key;dest.mkdir(exist_ok=True);costume(dest,dict(actor,star_pin=key=="main"))
    for name in MOODS:
        for b in [0,1]:eyes(name,b).save(folder/f'eye_{name}_{b}.png')
    for m in set(v[2] for v in MOODS.values())|set('MAEOUF'):mouth(m).save(folder/f'lip_{m}.png',384)
    for a in set(v[6] for v in MOODS.values()):accent(a).save(folder/f'fx_{a}.png',192)
    fish().save(folder/'fish.png',384)
