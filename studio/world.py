"""Original, procedural scene kits; no external assets required."""
from math import sin,cos,pi
WORLD={
    'forest':('#b6d6a4/#367d76','#77a46e'),
    'classroom':('#f4dca0/#9ec8c7','#c79b76'),
    'cafe':('#f8c67c/#754c72','#9a6a56'),
    'beach':('#fbcf9c/#6dcdd3','#f4c58c'),
    'space':('#523276/#171d45','#35365f'),
    'workshop':('#d9b4a1/#587d8d','#8b9b9c')}
PROPS=['book','gift','lantern','plant','shell','robot']
def scenery(bg,p,A,rng):
    box,orb,stroke,leaves,sparkle,mesh=(A[k] for k in ('box','orb','stroke','leaves','sparkle','mesh'))
    if bg in ('glade','festival'):return evening(bg,p,A,rng)
    if bg=='forest':
        for layer,y,co in [(0,4.6,'#426f70'),(1,2.9,'#397b65'),(2,1.8,'#467f60')]:
            for i in range(-6,7):
                x=i*.91+(layer%2)*.42;h=rng.uniform(1.8,3.5)
                box('Trunk',(x,y,h*.43),(.18,.22,h),'#78624b',p)
                for dx,dz,r in [(-.36,.12,.62),(.32,.26,.68),(0,.65,.73)]:
                    orb('Tree canopy',(x+dx,y,h+dz),(r,.48,r),co,p)
        for i in range(-4,5):
            leaves(p,i*.73,1.15,0,.72);orb('Moss stone',(i*.82,1.6,.07),(.3,.22,.16),'#88ba88',p)
        for i in [-1,1]:
            for j in range(4):
                x=i*(.94+j*.14);orb('Mushroom cap',(x,-.45,.22+.025*j),(.12,.105,.085),'#e89a79',p)
                box('Mushroom stem',(x,-.45,.08),(.055,.055,.16),'#f4dda7',p)
    elif bg=='classroom':
        box('Back wall',(0,3.4,2.1),(16,.18,5.4),'#f8dfac',p)
        box('Board frame',(0,3.17,2.37),(4.9,.16,2.34),'#805a48',p)
        box('Chalk board',(0,3.06,2.37),(4.62,.08,2.08),'#3a746d',p)
        for i in [-1,1]:
            for j in range(3):box('Chalk line',(i*1.15,2.995,2.78-j*.24),(1.23,.02,.035),'#d0e2c5',p)
            for j in range(3):
                x=i*(1.42+j*1.35);box('Desk top',(x,1.58,.75),(.95,.62,.13),'#ad7452',p)
                for dx in [-.35,.35]:box('Desk leg',(x+dx,1.58,.36),(.09,.09,.72),'#587b7a',p)
        for i in [-1,1]:
            box('Window frame',(i*3.5,3.05,2.4),(1.5,.13,1.9),'#ad7753',p);box('Window glass',(i*3.5,2.96,2.4),(1.28,.07,1.68),'#a8e0e4',p)
    elif bg=='cafe':
        box('Coffee wall',(0,3.6,2),(16,.17,5),'#a4737d',p)
        box('Counter',(0,2.5,.68),(4.8,.82,1.36),'#634b56',p)
        box('Counter top',(0,2.5,1.39),(5,.96,.15),'#dbb18b',p)
        for i in range(-3,4):
            box('Cup',(i*.6,2.48,1.62),(.19,.20,.26),'#ffd4ac',p,.04)
            box('Cup lid',(i*.6,2.48,1.78),(.24,.24,.055),'#c78c70',p)
        for i in [-1,1]:
            for z in [2.1,2.7]:
                box('Shelf',(i*1.6,3.18,z),(2.1,.44,.12),'#deb28b',p)
                for j in range(4):box('Jar',(i*(.92+.43*j),3.11,z+.27),(.25,.22,.42),'#d5a56d' if j%2 else '#8ab5ab',p,.04)
            orb('Pendant',(i*1.45,1.85,3.31),(.32,.32,.16),'#ffd58b',p,True)
            stroke('Pendant cable',[(i*1.45,1.85,3.35),(i*1.45,1.85,5)],.014,'#49374b',p)
    elif bg=='beach':
        for j,c in enumerate(['#87d5d6','#57b7bf','#4ca2b7']):
            box('Sea band',(0,5-j*.8,.05),(22,.7,.18),c,p,0)
        orb('Sun',(-2.6,5.35,3.6),(.72,.06,.72),'#ffe5a0',p,True)
        for i in [-1,1]:
            x=i*1.75
            stroke('Palm trunk',[(x,1.9,0),(x+i*.2,1.9,1.1),(x+i*.4,1.9,2.35)],.11,'#b38260',p)
            for j in range(7):
                a=j*2*pi/7;orb('Palm leaf',(x+i*.4+.54*cos(a),1.9+.12*sin(a),2.35+.32*sin(a)),(.67,.13,.19),'#438e77',p).rotation_euler.y=-a
            for j in range(5):orb('Shell',(i*(.85+j*.23),-.6,.04),(.08,.06,.045),'#f3a67e',p)
    elif bg=='space':
        for i in range(36):
            sparkle(rng.uniform(-7,7),4.5,rng.uniform(.1,4.7),rng.uniform(.025,.09),'#e2e3ff',p)
        for x,z,r,c in [(-2.9,3.05,.8,'#bb92df'),(2.2,2.7,.53,'#73cad1')]:
            orb('Planet',(x,4.4,z),(r,.1,r),c,p,True)
            stroke('Orbit ring',[(x+r*1.45*cos(k*pi/32),4.2,z+r*.32*sin(k*pi/32)) for k in range(64)],.024,'#ffe0b0',p,True)
        for i in range(-6,7):
            box('Landing tile',(i*.6,1.2,.02),(.56,.55,.06),'#68648e',p)
    elif bg=='workshop':
        box('Workshop wall',(0,3.4,1.9),(16,.20,5),'#8199a1',p)
        box('Bench',(0,2.45,.85),(5.15,.77,.19),'#b48264',p)
        for i in [-1,1]:
            box('Bench leg',(i*2,2.45,.4),(.2,.3,.8),'#505e69',p)
            for j in range(4):
                x=i*(.58+j*.39);box('Tool handle',(x,3.15,2.2),(.07,.07,.43),'#e9bf78',p)
                orb('Tool head',(x,3.13,2.48),(.14,.065,.105),'#405767',p)
        for i in range(-2,3):
            box('Storage bin',(i*.83,2.46,1.12),(.65,.51,.4),'#d18e69' if i%2 else '#5a9696',p)
def prop(kind,parent,A):
    box,orb,stroke,leaves=(A[k] for k in ('box','orb','stroke','leaves'))
    if kind=='star':
        for r,c,y in [(.252,'#fca750',0),(.212,'#ffe683',-.014)]:
            pts=[(r*sin(i*pi/5)*(.48 if i%2 else 1),y,r*cos(i*pi/5)*(.48 if i%2 else 1)) for i in range(10)]
            A['mesh']('Wish',pts,[tuple(reversed(range(10)))],c,(0,0,.25),parent,flat=True)
        for d in [-1,1]:orb('Star eye',(d*.052,-.029,.26),(.017,.011,.026),'#693953',parent,True)
    elif kind in ('kite','balloon'):
        stroke('Thread',[(0,0,0),(-.12,0,.38),(0,0,.78)],.009,'#ffdfbc',parent)
        if kind=='kite':
            for d in [-1,1]:A['mesh']('Kite',[(0,0,0),(.24*d,0,.38),(0,0,.61)],[(0,1,2)],'#ff8076' if d>0 else '#ffda7c',(0,0,.78),parent,flat=True)
        else:orb('Balloon',(0,0,.99),(.21,.18,.26),'#ee7a97',parent)
    elif kind=='book':
        box('Book',(0,0,.19),(.42,.24,.32),'#729da8',parent);box('Pages',(0,-.007,.19),(.34,.25,.25),'#fff0c9',parent);box('Spine',(-.19,0,.19),(.055,.26,.33),'#496e82',parent)
    elif kind=='gift':
        box('Gift',(0,0,.2),(.38,.4,.4),'#e99489',parent);box('Ribbon X',(0,-.205,.2),(.055,.015,.41),'#ffe2a2',parent);box('Ribbon Y',(0,-.207,.2),(.39,.016,.055),'#ffe2a2',parent)
        for sign in [-1,1]:orb('Bow',(sign*.09,0,.43),(.10,.06,.055),'#ffe2a2',parent)
    elif kind=='lantern':
        box('Lantern base',(0,0,.045),(.25,.25,.09),'#69516d',parent)
        orb('Glowing glass',(0,0,.22),(.13,.13,.16),'#ffe29c',parent,True)
        box('Lantern cap',(0,0,.39),(.26,.26,.08),'#836079',parent)
    elif kind=='plant':
        box('Pot',(0,0,.12),(.25,.25,.24),'#d78d74',parent,.05);leaves(parent,0,0,.24,.52)
    elif kind=='shell':
        orb('Shell',(0,0,.13),(.22,.14,.12),'#f0ad99',parent)
        for x in [-.12,0,.12]:stroke('Ridge',[(x,-.12,.08),(x*.7,-.14,.19)],.009,'#f9d4b4',parent)
    elif kind=='robot':
        box('Robot body',(0,0,.20),(.29,.20,.29),'#91b9c2',parent,.04);box('Robot head',(0,0,.43),(.35,.22,.23),'#c5d9da',parent,.04)
        for i in [-1,1]:orb('Robot eye',(i*.08,-.12,.44),(.038,.018,.045),'#385c71',parent)
        stroke('Antenna',[(0,0,.54),(0,0,.65)],.018,'#476777',parent);orb('Antenna light',(0,0,.67),(.041,.04,.041),'#efb85f',parent,True)

WORLD.update(glade=('#cb809b/#192752','#3f526b'),festival=('#ed987e/#292355','#534567'))
PROPS.extend(['star','kite','balloon'])
def evening(bg,p,A,rng):
    box,orb,stroke,sparkle=(A[k] for k in ('box','orb','stroke','sparkle'))
    for j,col in enumerate(('#625586','#44527b','#284465')):
        for i in range(-4,5):
            orb('Ridge',(i*1.95+j*.53,5.5-j*.73,0),(1.9,.35,rng.uniform(1.6,3.1)-.43*j),col,p)
    orb('Lune',(-2.85,5.55,3.45),(.53,.04,.53),'#ffdea9',p,True)
    if bg=='festival':
        for i in range(-7,8):
            x=i*.7;z=.88+.45*cos(i*2)
            box('House',(x,3,z/2),(.64,.54,z),'#513658',p)
            for d in [-1,1]:
                box('Tile',(x+d*.2,3,z+.1),(.52,.85,.08),'#b05468',p).rotation_euler.y=d*.51
                box('Window',(x+d*.14,2.71,z-.23),(.15,.05,.21),'#ffd297',p)
        for i in range(-10,11):
            box('Plank',(i*.48,.04,-.04),(.466,3.8,.08),'#815465',p)
        stroke('Cord',[(i*.4,1.5,3+.38*(i/9)**2) for i in range(-14,15)],.014,'#352446',p)
        for i in range(-7,8):
            x=i*.7;z=2.8+.38*(x/3.6)**2
            orb('Silk',(x,1.5,z),(.135,.13,.185),('#ff8469','#ffd888','#ffada6')[i%3],p,True)
            box('Gold tassel',(x,1.5,z-.22),(.031,.04,.15),'#ffd588',p)
    else:
        for d in (-1,1):
            for i in range(3):
                x=d*(2.6+i*.78);y=1+i*.55
                stroke('Willow',[(x,y,0),(x+.26*d,y,1.5),(x,y,2.67),(x-.65*d,y,4.3)],.24,'#392f55',p)
                stroke('Branch',[(x,y,1.78),(x-.53*d,y,2.55),(x-1.48*d,y,2.76)],.085,'#392f55',p)
                for j in range(9):
                    orb('Willow crown',(x+d*rng.uniform(-1.6,.8),y,3.58+rng.uniform(-.36,.85)),(.78,.42,.55),('#194657','#255a64','#33797a')[j%3],p)
                for j in range(6):
                    orb('Bough',(x-d*(.46+j*.19),y,2.65+.16*sin(j)),(.154,.07,.08),'#60ad90',p).rotation_euler.y=.58*(-1)**j
        for i in range(-9,10):
            orb('Heather',(i*.53,2,.05),(.58,.42,.32+.21*sin(i*2)),'#285967',p)
    for i in range(30):
        x=rng.uniform(-4,4);y=rng.uniform(.48,2.5);z=rng.uniform(.34,2.95)
        a=sparkle(x,y,z,rng.uniform(.018,.06),'#ffea95',p)
        A['motes'].append((bg,a,x,y,z,i))
    for d in (-1,1):
        for i in range(13):
            x=d*rng.uniform(1.68,3.75);h=rng.uniform(.11,.56)
            orb('Grass',(x,-.54,h*.38),(.072,.09,h*.73),('#336874','#408b94','#245066')[i%3],p).rotation_euler.y=rng.uniform(-.7,.7)
            if i%2:orb('Bloom',(x,-.62,h),(.062,.06,.07),'#ffb794',p,True)
