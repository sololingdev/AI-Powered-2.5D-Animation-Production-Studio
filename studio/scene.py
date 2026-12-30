"""Blender 4.3+ scene builder. The resulting .blend contains the rigs, animation and packed textures."""
import sys, math, os, random, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from studio.acting import ALL as MOODS
from studio.catalog import POSES
from studio.cinema import compose,LIGHT
from studio.world import WORLD,scenery,prop
from studio.motion import position,sample,smooth,chain,arm_ik
import bpy
from mathutils import Vector
from math import sin,cos,pi,radians as rad
args=sys.argv[sys.argv.index('--')+1:]
base=Path(args[0]).resolve()
cfg=json.loads((base/'timeline.json').read_text(encoding='utf8'))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
fps=sc.render.fps=cfg['fps'];sc.frame_start=1;sc.frame_end=cfg['frames']
sc.render.resolution_x,sc.render.resolution_y=cfg['resolution']
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.compression=14
sc.render.engine='CYCLES'
sc.cycles.samples=cfg.get('samples',2)
sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=False
sc.cycles.max_bounces=0;sc.cycles.transparent_max_bounces=12
sc.cycles.use_light_tree=False;sc.cycles.pixel_filter_type='BLACKMAN_HARRIS';sc.cycles.filter_width=1.22
sc.render.use_persistent_data=True
sc.view_settings.view_transform='Standard'
sc.render.filepath='//frames/f_'
bpy.context.preferences.edit.keyframe_new_interpolation_type='CONSTANT'
rng=random.Random(cfg['seed'])
COL=sc.collection
def group(name):
    global COL
    COL=bpy.data.collections.new(name);sc.collection.children.link(COL)
def obj(name,data=None,loc=(0,0,0),parent=None):
    o=bpy.data.objects.new(name,data);COL.objects.link(o);o.parent=parent;o.location=loc;return o
def rgb(c):
    def lin(x):return x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
    return tuple(lin(int(c[i:i+2],16)/255.) for i in (1,3,5))
def key(o,k,v,f):
    setattr(o,k,v);o.keyframe_insert(data_path=k,frame=f)
def node(nt,kind):return nt.nodes.new('ShaderNode'+kind)
def link(nt,a,b):nt.links.new(a,b)
# Shared illustrated light model: key direction, global tint, optional unshaded face.
g=bpy.data.node_groups.new('Paper light • Key + fill','ShaderNodeTree')
g.interface.new_socket(name='Wash',in_out='OUTPUT',socket_type='NodeSocketColor')
g.interface.new_socket(name='Soft',in_out='OUTPUT',socket_type='NodeSocketColor')
go=g.nodes.new('NodeGroupOutput')
tone=node(g,'RGB').outputs[0];tone.default_value=(1,1,1,1)
lamp=node(g,'VectorMath');lamp.operation='DOT_PRODUCT';lamp.inputs[1].default_value=(-.44,-.63,.64)
link(g,node(g,'NewGeometry').outputs['Normal'],lamp.inputs[0])
scale=node(g,'Math');scale.operation='MULTIPLY_ADD';scale.inputs[1].default_value=.32;scale.inputs[2].default_value=.78
link(g,lamp.outputs[1],scale.inputs[0]);mul=node(g,'VectorMath');mul.operation='SCALE'
link(g,tone,mul.inputs[0]);link(g,scale.outputs[0],mul.inputs['Scale'])
link(g,mul.outputs[0],go.inputs[0]);link(g,tone,go.inputs[1])
mats={}
def mat(c,flat=False):
    if (c,flat) in mats:return mats[c,flat]
    m=bpy.data.materials.new(c);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear()
    out=node(nt,'OutputMaterial');em=node(nt,'Emission');sh=em.outputs[0]
    wash=node(nt,'Group');wash.node_tree=g
    prod=node(nt,'VectorMath');prod.operation='MULTIPLY';link(nt,wash.outputs[int(flat)],prod.inputs[1])
    if c.endswith('.png'):
        tx=node(nt,'TexImage');tx.image=bpy.data.images.load(str(base/'parts'/c),check_existing=True)
        link(nt,tx.outputs[0],prod.inputs[0]);blend=node(nt,'MixShader')
        link(nt,tx.outputs[1],blend.inputs[0]);link(nt,node(nt,'BsdfTransparent').outputs[0],blend.inputs[1])
        link(nt,sh,blend.inputs[2]);sh=blend.outputs[0]
    elif '/' in c:
        bottom,top=c.split('/');tex=node(nt,'TexCoord');sep=node(nt,'SeparateXYZ')
        link(nt,tex.outputs['Generated'],sep.inputs[0]);r=node(nt,'ValToRGB');r.color_ramp.interpolation='EASE'
        r.color_ramp.elements[0].color=(*rgb(bottom),1);r.color_ramp.elements[1].color=(*rgb(top),1)
        link(nt,sep.outputs[2],r.inputs[0]);link(nt,r.outputs[0],prod.inputs[0])
    else:prod.inputs[0].default_value=rgb(c)
    link(nt,prod.outputs[0],em.inputs[0]);link(nt,sh,out.inputs[0])
    try:m.cycles.emission_sampling='NONE'
    except AttributeError:pass
    mats[c,flat]=m;return m
def mesh(name,v,faces,c,loc,parent=None,tex=False,flat=False):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],faces);me.update()
    if tex:
        uv=me.uv_layers.new()
        for i,l in enumerate(me.loops):uv.data[i].uv=[(0,0),(1,0),(1,1),(0,1)][l.vertex_index]
    me.materials.append(mat(c,tex or flat));return obj(name,me,loc,parent)
def card(name,c,side,pos,parent=None,height=None):
    a=side/2;b=(height or side)/2
    return mesh(name,[(-a,0,-b),(a,0,-b),(a,0,b),(-a,0,b)],[(0,1,2,3)],c,pos,parent,True)
def box(name,pos,size,c,parent=None,bev=.025):
    a,b,d=[t*.5 for t in size]
    v=[(x,y,z) for z in [-d,d] for x,y in [(-a,-b),(a,-b),(a,b),(-a,b)]]
    o=mesh(name,v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c,pos,parent)
    if bev:
        mod=o.modifiers.new('Soft edges','BEVEL');mod.width=min(min(size)*.35,bev);mod.segments=3
    return o
def orb(name,pos,size,c,parent=None,flat=False):
    N=20;R=12
    v=[(sin(pi*i/R)*cos(j*2*pi/N),sin(pi*i/R)*sin(j*2*pi/N),cos(pi*i/R)) for i in range(R+1) for j in range(N)]
    polys=[(i*N+j,(i+1)*N+j,(i+1)*N+(j+1)%N,i*N+(j+1)%N) for i in range(R) for j in range(N)]
    o=mesh(name,v,polys,c,pos,parent,flat=flat);o.scale=size
    for p in o.data.polygons:p.use_smooth=True
    return o
def stroke(name,pts,w,c,parent=None,cyclic=False):
    cr=bpy.data.curves.new(name,'CURVE');cr.dimensions='3D';cr.bevel_depth=w;cr.bevel_resolution=2
    spl=cr.splines.new('POLY');spl.points.add(len(pts)-1);spl.use_cyclic_u=cyclic
    for p,q in zip(spl.points,pts):p.co=(*q,1)
    cr.materials.append(mat(c,True));return obj(name,cr,parent=parent)
def hoop(name,pos,r,w,c,parent):
    o=stroke(name,[(r*cos(i*pi/32),0,r*sin(i*pi/32)) for i in range(64)],w,c,parent,True);o.location=pos;return o
def sparkle(x,y,z,r,c,p):
    v=[(r*sin(i*pi/4)*(.28 if i%2 else 1),0,r*cos(i*pi/4)*(.28 if i%2 else 1)) for i in range(8)]
    return mesh('Starlight',v,[tuple(reversed(range(8)))],c,(x,y,z),p,flat=True)
def leaves(p,x,y,z,h,marine=False):
    for k in range(7):
        a=(k-3)*.34;L=h*rng.uniform(.65,1.15)
        c=rng.choice(['#1ecab0','#4de3b3','#229fa1','#1d80a0'] if marine else ['#3cb6a3','#62d392','#279d8c','#267d7f'])
        pos=(x+L*.46*sin(a),y+k*.009,z+L*.42*cos(a))
        o=orb('Frond',pos,(.105*L,.052,L*.55),c,p);o.rotation_euler.y=a
        stroke('Rib',[(x,y-.064,z),(x+L*.68*sin(a),y-.064,z+L*.68*cos(a))],.006,'#97e6af',p)
def bubble(p,x,y,z,r):
    a=obj('Bubble',loc=(x,y,z),parent=p)
    hoop('Rim',(0,0,0),r,.005 if r<.15 else .011,'#9cecff',a)
    orb('Glint',(-r*.42,-.02,r*.61),(r*.18,.01,r*.11),'#f5fffd',a,True)
    return a
origins={'studio':0,'roof':55,'reef':110,**{name:165+55*i for i,name in enumerate(WORLD)}}
stages={};shadows={};extra_shadows={};floaters=[];motes=[]
for bg in sorted({s['set'] for s in cfg['shots']}):
    group('SET • '+bg);p=stages[bg]=obj('Stage '+bg,loc=(origins[bg],0,0))
    if cfg.get('backdrop'):
        card('User reference','reference.png',13,(0,2.25,1.2),p,height=13*cfg['resolution'][1]/cfg['resolution'][0])
    sky=WORLD[bg][0] if bg in WORLD else {'roof':'#ed8575/#222058','studio':'#944952/#251b50','reef':'#08446a/#51e7df'}[bg]
    box('Backdrop',(0,6,1),(40,.1,13),sky,p,0)
    for k in range(106):
        x=rng.uniform(-6,6);z=rng.uniform(.3,5.7);r=rng.uniform(.012,.048)
        sparkle(x,5.75,z,r,'#c3f6ff' if bg=='reef' else '#fff6bf',p)
    floor=WORLD[bg][1] if bg in WORLD else {'roof':'#554373','studio':'#ae5650','reef':'#00627a'}[bg]
    box('Floor',(0,.2,-.12),(28,13,.22),floor,p,0)
    if cfg.get('backdrop'):pass
    elif bg in WORLD:scenery(bg,p,globals(),rng)
    elif bg=='reef':
        for i in range(12):
            x=rng.uniform(-6,6)
            mesh('Shaft',[(x,0,5),(x+.32,0,5),(x-1.15,0,0),(x-1.98,0,0)],[(0,1,2,3)],'#256685/#5cded8',(0,5.4,0),p,flat=True)
        for i in range(32):
            x=rng.uniform(-4,4); y=rng.uniform(.55,3.8);z=rng.uniform(.05,3.5)
            o=bubble(p,x,y,z,rng.uniform(.032,.14));floaters.append((o,z,i))
        for i in range(30):
            x=rng.uniform(-5,5)
            orb('Coral rock',(x,2.5,rng.uniform(-.5,0)),(.75,.7,rng.uniform(.42,1.3)),rng.choice(['#14517b','#175478','#166693']),p)
        for i in range(-5,6):
            leaves(p,i*.84,1.46,.01,rng.uniform(.6,1.4),True)
        for i in [-1,1]:
            for j in range(5):
                x=i*(.95+j*.16)
                stroke('Coral',[(x,.66,0),(x+.14*i,.64,.43),(x,.61,.65+j*.08)],.06,'#ff826a',p)
            leaves(p,i*.93,-1.1,.0,.86,True)
        for i in range(40):
            orb('Pebble',(rng.uniform(-3,3),rng.uniform(-1.8,1),0),(.14,.13,.066),rng.choice(['#119898','#ffc076','#f77876','#286b9a']),p)
    else:
        for i in range(3):
            y=5.1-i*.72
            for j in range(-11,12):
                x=.62*j;h=rng.uniform(.6,2.4)-i*.3
                box('Town',(x,y,h*.5),(.59,.38,h+.5),['#856092','#584687','#373566'][i],p,.018)
                for k in range(4):
                    box('Lit window',(x+(.12 if k%2 else -.12),y-.201,h-.08-.21*(k//2)),(.09,.032,.11),rng.choice(['#f7bb7e','#e29691','#967ec2']),p,.009)
        for i in range(-8,10):box('Floorboards',(0,i*.41,-.035),(16,.396,.065),floor,p,.012)
        if bg=='roof':
            for i in range(-11,12):box('Railing',(i*.43,1.9,.48),(.044,.055,.98),'#26254b',p)
            box('Rail',(0,1.9,.97),(13,.104,.083),'#302550',p)
            for i in [-1,1]:
                box('Planter',(i*1.41,1.23,.18),(.91,.65,.4),'#cc6258',p,.06)
                leaves(p,i*1.39,1.17,.36,1.12)
                leaves(p,i*1.08,-.95,0,.72)
        else:
            for i in [-1,1]:
                box('Wall',(i*3.58,2.71,1.8),(5.35,.25,5.6),'#864850/#513f6c',p)
                box('Trim',(i*.92,2.56,2),(.12,.19,4.75),'#ffad6a',p)
                for j in range(4):
                    z=.57+.64*j
                    box('Shelf',(i*1.82,2.2,z),(1.67,.57,.096),'#da855a',p)
                    for k in range(8):
                        h=rng.uniform(.25,.56)
                        o=box('Journal',(i*(1.13+k*.17),2.21,z+h/2+.05),(.144,.28,h),rng.choice(['#ee774f','#d46486','#3abca6','#fbbe5e','#575387']),p)
                        box('Label',(o.location.x,2.057,z+.17),(.104,.014,.024),'#ffe1ac',p)
            for z in [.42,1.48,3.18]:box('Window',(0,2.57,z),(2,.1,.069),'#e69563',p)
            for i in [-1,1]:
                leaves(p,i*1.16,.3,0,.87)
            for i,r in enumerate([1.25,1.13,1.02,.94]):
                orb('Woven rug',(0,0,.002+i*.001),(r,r*.7,.009),['#502851','#ffab69','#934572','#dc7765'][i],p,True)
        cord=[(j*.24,1.49,2.99+.128*(j*.24)**2) for j in range(-14,15)]
        stroke('Cable',cord,.014,'#251945',p)
        for x,y,z in cord[::2]:
            orb('Lantern',(x,y,z-.086),(.065,.065,.089),'#ffbd54',p)
            orb('Lamp',(x,y-.035,z-.092),(.047,.044,.062),'#fff1a2',p,True)
    shadows[bg]=orb('Contact shadow',(0,0,.022),(.58,.34,.007),'#133251' if bg=='reef' else '#422449',p,True)
    count=max((len(s.get('companions',[])) for s in cfg['shots'] if s['set']==bg),default=0)
    extra_shadows[bg]=[orb('Companion shadow',(0,0,-80),(.46,.24,.006),'#133251' if bg=='reef' else '#422449',p,True) for _ in range(count)]
group('CAST • props')
shot_props={}
for shot in cfg['shots']:
    for i,pr in enumerate(shot.get('props',[])):
        p=obj('Prop • '+pr['kind'],loc=(0,0,-80))
        p.scale=(pr.get('scale',1),)*3;prop(pr['kind'],p,globals())
        shot_props[shot['index'],i]=(p,pr)
moon=obj('Moon')
for i,(r,c) in enumerate([(.606,'#966da0'),(.54,'#dd8497'),(.473,'#ffc065'),(.407,'#fff1a0')]):
    orb('Halo',(0,-i*.025,0),(r,.021,r),c,moon,True)
for x,z,r in [(-.18,.16,.078),(-.06,.24,.036),(.21,-.12,.057)]:orb('Moon dust',(x,-.101,z),(r,.01,r),'#ffdc83',moon,True)
pet=obj('Cá Nóc')
bubble(pet,0,0,0,.419)
card('Puffer','fish.png',.72,(0,-.024,0),pet)
def rig(name,profile):
    group('RIG • '+name)
    o=obj(name,bpy.data.armatures.new(name));o.show_in_front=True
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    def bone(n,x,y,z,parent=None):
        b=o.data.edit_bones.new(n);b.head=(x,y,z);b.tail=(x,y+.1,z)
        if parent:b.parent=o.data.edit_bones[parent]
    bone('Chest',0,0,.55);bone('Head',0,-.085,1.17,'Chest')
    for sign in (-1,1):
        bone('Arm'+str(sign),sign*.221,-.04+.003*sign,1.073,'Chest')
        bone('Elbow'+str(sign),sign*.221,-.122+.003*sign,.81,'Arm'+str(sign))
        bone('Leg'+str(sign),sign*.122,.03+.003*sign,.61)
        bone('Foot'+str(sign),sign*.122,.01+.003*sign,.29,'Leg'+str(sign))
    bpy.ops.object.mode_set(mode='OBJECT');o.select_set(False)
    for b in o.pose.bones:b.rotation_mode='XYZ'
    def part(n,texture,w,b,z=0,y=0,x=0):
        a=card(n,texture+'.png',w,(x,y-.1,z),o)
        a.parent_type='BONE';a.parent_bone=b;return a
    from studio.design import proportions
    w,h=proportions(profile)
    chest=part('Hoodie',name+'/body',.91,'Chest',.303)
    chest.scale=(w,1,h)
    o['character_id']=name;o['profile_lock']=cfg.get('identities',{}).get(name,{}).get('lock','legacy')
    o['rig_style']=profile.get('rig','human')
    part('Face',name+'/head',1.65,'Head',.552)
    for sign in (-1,1):
        for b,im,z,w in [('Arm','upper',-.127,.45),('Elbow','lower',-.114,.425),('Leg','leg',-.155,.48),('Foot','foot',-.088,.433)]:
            part(b+str(sign),name+'/'+im,w,b+str(sign),z)
    emotions={a['emotion'] for s in cfg['shots'] for a in [s,*s.get('companions',[])] if a['actor']==name}
    emotions.update(b['emotion'] for s in cfg['shots'] for a in [s,*s.get('companions',[])] if a['actor']==name for b in a.get('beats',[]))
    eyes={(e,k):part(e+str(k),f'eye_{e}_{k}',1.65,'Head',.552,-.012) for e in emotions for k in [0,1]}
    mouths={m:part(m,'lip_'+m,1.65,'Head',.552,-.024) for m in ({MOODS[e][2] for e in emotions}|set(cfg['lips'])|({'flat'} if any(cfg.get(k) for k in ('voice','words','phonemes')) else set())) if m}
    effects={v:part(v,'fx_'+v,.427,'Head',1.024,-.044,.64) for v in {MOODS[e][6] for e in emotions} if v!='none'}
    for ob in [*eyes.values(),*mouths.values(),*effects.values()]:
        key(ob,'hide_render',True,1);key(ob,'hide_viewport',True,1)
    return o,eyes,mouths,effects
cast={n:rig(n,pr) for n,pr in cfg['cast'].items()}
def angle(b,degree,f):
    key(b,'rotation_euler',(0,rad(degree),0),f)
def ease(t,kind):
    return dict(linear=t,smooth=t*t*(3-2*t),out=1-(1-t)**3,**{'in':t*t, 'back':1+2.7*(t-1)**3+1.7*(t-1)**2})[kind]
def visible(dic,which,f):
    for k,o in dic.items():
        if o.hide_render!=(k!=which):
            key(o,'hide_render',k!=which,f);key(o,'hide_viewport',k!=which,f)
group('CAMERAS')
active=None
starts=[]
for shot in cfg['shots']:
    idx=shot['index'];start,end=shot['start'],shot['end']
    starts.append((start+end)//2+1)
    name=f"{idx:02d} • {shot['emotion']}"
    cam=obj(name,bpy.data.cameras.new(name))
    cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36;cam.data.lens=49;cam.data.clip_end=40
    marker=sc.timeline_markers.new(name,frame=start+1);marker.camera=cam
    if not active:active=sc.camera=cam
    bg=shot['set'];ox=origins[bg];hero=shot['actor'];e=shot['emotion'];m=MOODS[e]
    size=cfg['cast'][hero]['size'];X=shot['x'];A=shot['intensity'];P=shot['pose']
    for (index,j),(p,pr) in shot_props.items():
        target_loc=(ox+pr.get('x',0),pr.get('y',.1),0) if index==idx else (0,0,-80)
        key(p,'location',target_loc,start+1);key(p,'location',target_loc,end)
    performers=[shot,*shot.get('companions',[])]
    present={p['actor'] for p in performers}
    for n,(o,*_) in cast.items():
        if n not in present:key(o,'location',(0,0,-90),start+1);key(o,'location',(0,0,-90),end)
    for shadow in extra_shadows[bg][len(performers)-1:]:key(shadow,'location',(0,0,-80),start+1);key(shadow,'location',(0,0,-80),end)
    for t0 in range(start,end):
        f=t0+1;u=(t0-start)/(end-start-1);t=(t0-start)/fps
        q=ease(u,shot['easing']);spring=sin(t*14)*math.exp(-5*t)
        breath=sin(t*4+idx);arc=sin(pi*u)
        for number,performer in enumerate(performers):
            e=performer['emotion'];m=MOODS[e];X=position(performer,u);A=performer['intensity'];P=performer['pose']
            if performer.get('beats'):
                beat=next(b for b in reversed(performer['beats']) if u>=b['at'])
                e=beat['emotion'];m=MOODS[e];P=m[5];A=beat.get('intensity',A)
            act,motion_data=chain(performer,t,u,(end-start-1)/fps);emote=1 if act=='emotion' else .32
            size=cfg['cast'][performer['actor']]['size']
            rigob,eyes,mouths,fx=cast[performer['actor']];bones=rigob.pose.bones
            wave=sin(pi*min(1,max(0,t-number*.12)/.74))**2
            bounce=(.035*max(0,wave)**2 if e in ['joy','play'] else 0)*A*emote+motion_data['lift']
            sway=0.
            shadow=shadows[bg] if number==0 else extra_shadows[bg][number-1]
            key(shadow,'location',(X+sway,0,.023),f)
            key(shadow,'scale',(.46*size*max(.15,1-bounce),.24*size*max(.15,1-bounce),.006),f)
            key(rigob,'location',(ox+X+sway,0,.033-.031*size+bounce),f)
            key(rigob,'scale',(size,)*3,f)
            angle(bones['Chest'],A*(.28*breath+1.1*spring)*emote+motion_data['chest'],f)
            key(bones['Chest'],'scale',(1-.013*breath*A,1,1+(.019*breath+.046*spring)*A),f)
            tilt=A*(max(-5,min(5,m[4]*.45))*smooth(t/.38))*emote
            gaze=performer.get('gaze',0)
            key(bones['Head'],'rotation_euler',(rad(motion_data['head'] if act=='nod' else 0),rad(tilt),rad(gaze*7+(motion_data['head'] if act=='shake_head' else 0))),f)
            if gaze:
                for eye in eyes.values():key(eye,'location',(.028*gaze,-.112,.552),f)
            elif any(o.animation_data for o in eyes.values()):
                for eye in eyes.values():key(eye,'location',(0,-.112,.552),f)
            for j,sign in enumerate((-1,1)):
                ss=str(sign)
                a,b=POSES[P][j],POSES[P][j+2]
                if act in ('walk','run'):a,b=12,8
                if performer.get('continuous') and idx>1 and cfg['shots'][idx-2]['set']==bg:
                    prev=next((p for p in [cfg['shots'][idx-2],*cfg['shots'][idx-2].get('companions',[])] if p['actor']==performer['actor']),None)
                    if prev:
                        blend=smooth(t/.25);a=POSES[prev['pose']][j]*(1-blend)+a*blend;b=POSES[prev['pose']][j+2]*(1-blend)+b*blend
                motion=A*(7*wave+24*spring)*emote
                if P=='wave' and sign==1:motion+=A*26*sin(13*t)
                angle(bones['Arm'+ss],-sign*(a+motion*.56+(motion_data['reach'] if sign==1 or act=='celebrate' else 0))+motion_data['swing']*sign*.65,f)
                angle(bones['Elbow'+ss],-sign*(b+motion),f)
                target=performer.get('reach_target')
                if target and (1 if target[0]>=0 else -1)==sign:
                    shoulder,elbow=arm_ik(*target,sign)
                    angle(bones['Arm'+ss],shoulder,f);angle(bones['Elbow'+ss],elbow,f)
                angle(bones['Leg'+ss],-sign*(2+min(.22,bounce)*87+motion_data['swing']),f);angle(bones['Foot'+ss],-sign*min(.25,bounce)*64,f)
            blink=int(.0<((t-.6-idx*.115)%2.48)<.105)
            visible(eyes,(e,blink),f);
            speaking=not shot.get('silent') and performer['actor']==shot.get('speaker',hero) and any(cfg.get(k) for k in ('voice','words','phonemes'))
            visible(mouths,(cfg['lips'][t0] or 'flat') if speaking else m[2],f)
            visible(fx,m[6] if A>.04 and shot.get('framing','classic')=='classic' else '',f)
            if m[6] in fx:
                accent=fx[m[6]];v=min(1,t*6)*(.84+spring*.65+.12*wave)*min(1.3,A+.2)
                key(accent,'scale',(max(.001,v),)*3,f)
                key(accent,'location',((-.635 if shot['moon'] and X>-.25 else .57),-.144,1.138+.058*wave),f)
                angle(accent,wave*10,f)
        if any('held_by' in prop for prop in shot.get('props',[])):
            sc.frame_set(f)
            for j,pr in enumerate(shot['props']):
                if 'held_by' not in pr:continue
                ob=cast[pr['held_by']][0];bone=ob.pose.bones['Elbow'+str(pr.get('hand',1))]
                v=ob.matrix_world @ bone.matrix @ Vector((0,0,-.22))
                key(shot_props[idx,j][0],'location',(v.x,v.y-.12,v.z-.18*pr.get('scale',1)),f)
        size=cfg['cast'][hero]['size'];X=position(shot,u);A=shot['intensity']
        key(pet,'location',(ox+.54+.105*sin(3*t),-.26,.99+.16*sin(3*t+.4)) if shot['fish'] else (0,0,-80),f)
        angle(pet,9*sin(t*3),f)
        key(moon,'location',(ox+.79,1.32,2.38+.065*sin(t*2)) if shot['moon'] else (0,0,-80),f)
        for scene_name,a,x,y,z,i in motes:
            if bg==scene_name:
                phase=t0/fps*1.5+i*1.7
                key(a,'location',(x+.14*sin(phase),y,z+.16*cos(phase*.73)),f)
                key(a,'scale',(.74+.48*cos(phase*2),)*3,f)
        for j,pr in enumerate(shot.get('props',[])):
            if 'held_by' not in pr:
                item=shot_props[idx,j][0]
                px=pr.get('x',0);pz=pr.get('height',0)+pr.get('float',0)*(.5+.5*sin(t*3))
                if 'flight' in pr:
                    ex,ez,arch=pr['flight'];progress=smooth((u-.25)/.72)
                    px+=(ex-px)*progress;pz+=(ez-pz)*progress+arch*sin(pi*progress)
                key(item,'location',(ox+px,pr.get('y',.1),pz),f)
                key(item,'rotation_euler',(0,rad(pr.get('spin',0))*t,0),f)
        for o,z,i in floaters:
            if bg=='reef':key(o,'location',(o.location.x,o.location.y,(z+t0/fps*(.25+.02*(i%6)))%4.4),f)
        light=shot['light']*(1+A*(.04*breath+.14*spring));warm=shot['warmth']
        strength,color=LIGHT[shot.get('lighting','base')]
        light*=strength;warm=max(-1,min(1,warm+color))
        key(tone,'default_value',(light*(1+.28*warm),light*(1+.038*warm),light*(1-.27*warm),1),f)
        key(lamp.inputs[1],'default_value',(-.52+.25*q,-.68,.52+.15*arc),f)
        kind=shot['camera'];move=shot['move']
        zoom=shot['zoom']*(1+move*dict(push=.19*q,pull=.19*(1-q),snap=.23*min(1.2,ease(min(1,3*u),'back'))).get(kind,0))
        yaw=rad(shot['orbit']*(2*q-1)*move if kind=='orbit' else 0 if kind=='still' else shot['orbit']*.13)
        pitch=rad(shot['pitch']+(9*move*(2*q-1) if kind=='tilt' else 0))
        roll=shot['roll']+(move*11*(2*q-1) if kind=='roll' else 0)
        pan=move*.245*(2*q-1) if kind=='pan' else 0
        jitter=shot['shake']*sin(55*t)*math.exp(-3*t)
        x=ox+pan+X*.39+.074*jitter
        distance=(3.94 if cfg['format']=='9:16' else 3.78)*49/36/zoom
        if len(performers)>1 or any('to_x' in p for p in performers):
            left=min(position(p,u)-.85*cfg['cast'][p['actor']]['size'] for p in performers)
            right=max(position(p,u)+.85*cfg['cast'][p['actor']]['size'] for p in performers)
            x=ox+(left+right)/2+pan*.35+.074*jitter
            aspect=cfg['resolution'][0]/cfg['resolution'][1]
            distance=max(distance,(right-left)*1.16*49/(36*aspect))
            size=max(cfg['cast'][p['actor']]['size'] for p in performers)
        lift=max(chain(p,t,u,(end-start-1)/fps)[1]['lift'] for p in performers)
        distance*=1+.25*lift
        target=Vector((x,0,1.14*size+.58*lift+.39*(zoom-1)+.015*arc*move*(kind!='still')))
        mode=shot.get('framing','classic')
        if mode!='classic':
            detail=None;depth=0
            if mode=='insert':
                item,pr=shot_props[idx,0];depth=item.location.y
                detail=(item.location.x-ox,item.location.z+(.82 if pr['kind'] in ['balloon','kite'] else .24)*pr.get('scale',1),pr.get('scale',1))
            people=[(position(p,u),cfg['cast'][p['actor']]['size']) for p in performers]
            cx,cz,field=compose(mode,people,cfg['resolution'][0]/cfg['resolution'][1],zoom,lift,pan,detail)
            distance=field*49/36;target=Vector((ox+cx+.035*jitter,depth,cz))
            yaw=max(-.23,min(.23,yaw));roll=max(-6,min(6,roll));pitch=max(-.19,min(.19,pitch))
        if shot.get('aperture'):
            dof=cam.data.dof;dof.use_dof=True;dof.aperture_fstop=max(.8,shot['aperture'])
            key(dof,'focus_distance',distance-(0 if mode=='insert' else .18),f)
        key(cam,'location',target+Vector((distance*sin(yaw)*cos(pitch),-distance*cos(yaw)*cos(pitch),distance*sin(pitch))),f)
        rot=(target-cam.location).to_track_quat('-Z','Y').to_euler()
        rot.rotate_axis('Z',rad(roll+1.8*jitter));key(cam,'rotation_euler',rot,f)
sc.frame_set(1);sc.camera=active
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(base/'film.blend'))
print('MAY25 OK',sc.frame_end,'frames',len(sc.objects),'objects',flush=True)
