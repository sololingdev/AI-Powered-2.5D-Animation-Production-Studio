"""Executed inside Blender; verify all declared actors and props at scene midpoints."""
import bpy,json,sys,math
from pathlib import Path
cfg=json.loads(Path(sys.argv[sys.argv.index('--')+1]).read_text())
s=bpy.context.scene
for shot in cfg['shots']:
    f=(shot['start']+shot['end'])//2+1;s.frame_set(f)
    people=[shot,*shot.get('companions',[])]
    for a in people:
        ob=bpy.data.objects[a['actor']]
        assert ob.type=='ARMATURE' and ob.location.z>-.5,(f,a['actor'],ob.location[:])
    for a in people:
        ob=bpy.data.objects[a['actor']]
        if 'to_x' in a:
            s.frame_set(shot['start']+1);x0=ob.location.x
            s.frame_set(shot['end']);x1=ob.location.x
            assert abs((x1-x0)-(a['to_x']-a['x']))<.13,(f,a['actor'],x0,x1)
            s.frame_set(f)
        if a.get('action')=='jump':
            s.frame_set(shot['start']+1);z0=ob.location.z;s.frame_set(f)
            assert ob.location.z-z0>.4,(f,ob.location.z,z0)
    if shot.get('speaker')=='@narrator':
        assert '@narrator' not in bpy.data.objects
        assert not any(cfg['lips'][shot['start']:shot['end']])
    elif not shot.get('silent') and any(cfg.get(k) for k in ('voice','words','phonemes')):
        # Timed mouth shapes are present on the speaking rig; silence uses flat.
        speaker=shot.get('speaker',shot['actor']);rig=bpy.data.objects[speaker]
        name=cfg['lips'][f-1] or 'flat'
        assert any(o.name.split('.')[0]==name and not o.hide_render for o in rig.children),(f,name)
    for actor in set(cfg['cast'])-{a['actor'] for a in people}:
        assert bpy.data.objects[actor].location.z<-20,(f,actor)
    visible=[o for o in s.objects if o.name.startswith('Prop • ') and o.location.z>=-.01]
    assert len(visible)==len(shot.get('props',[])),(f,len(visible),shot.get('props'))
    for ob in visible:assert abs(ob.location.x-bpy.data.objects[shot['actor']].location.x)<5,(f,ob.name,ob.location[:])
print('Blender scene state: PASS')
from bpy_extras.object_utils import world_to_camera_view
for sh in cfg['shots']:
    actors=[sh,*sh.get('companions',[])]
    for f in range(sh['start']+1,sh['end']+1):
        s.frame_set(f)
        for a in actors:
            ob=bpy.data.objects[a['actor']]
            if cfg.get('identities'):assert ob['profile_lock']==cfg['identities'][a['actor']]['lock']
        mode=sh.get('framing','classic')
        if mode in ('classic','insert'):continue
        for a in (actors if mode in ('wide','two') else actors[1:2] if mode=='reaction' and len(actors)>1 else actors[:1]):
            ob=bpy.data.objects[a['actor']]
            face=next(o for o in ob.children if o.name.split('.')[0]=='Face')
            pos=world_to_camera_view(s,s.camera,face.matrix_world.translation)
            assert .05<pos.x<.95 and .08<pos.y<.93 and pos.z>0,(f,mode,pos)
print('Rig lock & projected face centers: PASS')
# Confirm what Blender actually uses, including embedded image bytes. A retained ID alone is insufficient.
parts=Path(sys.argv[sys.argv.index('--')+1]).parent/'parts'
for actor in cfg.get('identities',{}):
    ob=bpy.data.objects[actor]
    verified=set()
    for child in ob.children:
        mat=child.active_material
        if not mat or '/' not in mat.name:continue
        assert mat.name.startswith(actor+'/'),(actor,child.name,mat.name)
        textures=[n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE']
        assert len(textures)==1 and textures[0].packed_file
        assert textures[0].packed_file.data==(parts/mat.name).read_bytes(),(actor,child.name)
        verified.add(mat.name.split('/')[1])
    assert verified=={k+'.png' for k in ('head','body','upper','lower','leg','foot')},(actor,verified)
print('Embedded rig texture mapping & content: PASS')
