"""Parametric cutout styles. Presets are combinations, not individual drawings."""
FACES=[f'{form}-{i}' for form in ['soft','heart','pear','long','wide'] for i in range(6)]
STYLES=[f'{cut}-{i}' for cut in ['bob','crop','curl','fringe','braid','tuft','bunpair','cap','crest','locks'] for i in range(6)]
CLOTHES=[f'{cut}-{i}' for cut in ['jacket','robe','overalls','coat','tunic','sailor','sweater','vest','dress','suit'] for i in range(8)]
EXTRAS=[f'{cut}-{i}' for cut in ['pin','flower','glasses','bow','crown','band','leaf','goggles','ears','gem'] for i in range(10)]
BODIES=[f'{cut}-{i}' for cut in ['slim','broad','small','tall','round'] for i in range(3)]
RIGS=['human','robot','cat','rabbit','bear','fox','frog','owl','mouse','alien']
FIELDS=dict(outfit=['hoodie',*CLOTHES],accessory=['none',*EXTRAS],body=['classic',*BODIES],rig=RIGS)
def proportions(a):
    if a.get('body','classic')=='classic':return 1,1
    name,i=a['body'].split('-')
    w,h={'slim':(.82,1),'broad':(1.19,1),'small':(.86,.88),'tall':(.96,1.12),'round':(1.18,.93)}[name]
    return w+(int(i)-1)*.05,h+(int(i)-1)*.03
def features(p,a):
    import math
    c,ink,g,skin,hair=a['colors'];black='#201c38'
    rig=a.get('rig','human')
    if rig!='human':
        for sign in [-1,1]:
            x=320+sign*165
            if rig in ('cat','fox'):
                top=24 if rig=='fox' else 54
                p.poly([(x-75,199),(x+sign*49,top),(x+72,198)],hair,10)
                p.poly([(x-35,170),(x+sign*38,top+38),(x+34,170)],g)
            elif rig in ('bear','rabbit','mouse'):
                r={'bear':78,'mouse':104,'rabbit':57}[rig];h=132 if rig=='rabbit' else r
                p.dot(x,143,r,hair,h,10);p.dot(x,143,.62*r,g,.71*h)
            elif rig=='robot':
                p.box((x-115,274,x+115,383),29,g,10);p.path([(x,162),(x,54)],black,14);p.dot(x,48,28,c,w=8)
            elif rig=='frog':
                p.dot(x,156,84,c,w=10);p.dot(x,154,50,g)
            elif rig=='owl':p.poly([(x,42),(x+sign*128,166),(x-40*sign,181)],g,9)
            else:p.path([(x,190),(x-sign*80,55)],hair,22);p.star(x-sign*80,50,44,g)
        if rig=='owl':p.poly([(288,395),(352,395),(320,433)],g,5)
    if a['hair'] in STYLES:
        style,n=a['hair'].split('-');n=int(n);k=32+n*4
        for j in range(2+n):
            x=219+j*202/(1+n);p.curve((x-28,173),(x-9,233),(x+22,204),hair,32)
        for s in (-1,1):
            x=320+s*207
            if style=='bob':p.box((x-40,213,x+40,420+n*13),32,hair,8)
            if style=='crop':p.path([(x,221),(x,290+n*7)],hair,k)
            if style in ('curl','braid','locks'):
                for j in range(3+n):p.dot(x+int(18*math.sin(j*2)),219+j*(30 if style=='curl' else 45),k if style!='locks' else 27,hair,w=6)
            if style=='bunpair':p.dot(x-s*30,117,k+26,hair,w=9)
            if style in ('tuft','crest'):p.poly([(260,134),(320+s*(n*14+45),15),(390,142)],hair,7)
            if style=='fringe':p.poly([(195,167),(320+s*k,267),(450,167)],hair)
            if style=='cap':p.box((90,148,554,201+n*4),29,c,8)
        p.curve((153,153),(255,79),(305,112),g,8)
    if a.get('accessory','none')=='none':return
    style,n=a['accessory'].split('-');n=int(n);r=25+2*n
    x=170+n*5
    if style in ('glasses','goggles'):
        for dx in (-87,87):p.d.ellipse((320+dx-64,300-n,320+dx+64,408+n),outline=black if style=='glasses' else g,width=8+n)
        p.path([(298,350),(342,350)],black,9)
    if style=='pin':p.star(x,212,r,g,5)
    if style=='gem':p.poly([(320,127-r),(320+r,127),(320,127+r),(320-r,127)],g,7)
    if style=='band':p.curve((113,222),(310,80),(523,213),g,r)
    if style=='crown':p.poly([(224,129),(198,63),(268,97),(320,58-n*5),(377,97),(440,58),(412,129)],g,6)
    if style=='flower':
        for j in range(5):p.dot(x+r*math.cos(j*1.257),175+r*math.sin(j*1.257),r*.6,g)
        p.dot(x,175,r*.5,c)
    if style=='leaf':p.dot(x,172,r,g,r*1.7);p.path([(x,131),(x,218)],ink,6)
    if style in ('bow','ears'):
        for sign in (-1,1):
            if style=='bow':p.poly([(x,204),(x+sign*1.6*r,204-r),(x+sign*1.6*r,204+r)],g,6)
            else:p.dot(320+sign*244,345,r,c,r*1.5,6)
def garment(p,a):
    c,d,g,_,_=a['colors'];ink='#211d37'
    style,num=a['outfit'].split('-');n=int(num)
    if style in ('dress','robe','coat','tunic'):
        p.poly([(163,76),(475,76),(580,552),(60,552)],c,16)
    else:p.box((109,64,531,577),45 if style=='suit' else 100,c,15)
    if style in ('jacket','vest','coat','suit'):
        p.box((252,78,385,540),20,d)
        for sign in [-1,1]:
            p.poly([(320+sign*139,96),(320+sign*60,282),(320,148)],g,8)
            if style=='jacket':p.box((320+sign*132-51,336,320+sign*132+51,428),11,g,6)
        if style=='suit':p.poly([(320,129),(359,308),(320,366),(281,308)],c)
    if style=='overalls':
        p.box((136,235,504,555),41,d,9)
        for x in [203,434]:p.path([(x,90),(x,277)],d,60);p.dot(x,262,22,g)
    if style in ('robe','sailor','tunic'):
        p.path([(161,83),(320,276),(476,83)],g,45)
        if style=='robe':p.path([(144,335),(494,335)],d,68)
        if style=='sailor':p.dot(320,273,46,d)
    if style in ('sweater','dress'):p.curve((186,121),(320,211),(450,121),d,46)
    for j in range(1+n%4):
        y=492-j*42;p.path([(154,y),(480,y)],g if n<4 else d,14 if n<4 else 25)
    if n>=4:p.star(320,311,50,g,5)
