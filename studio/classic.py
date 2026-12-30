"""Adapter for the repository's original episode 1. Only modify a working copy."""
import ast,sys,shutil,re
from .director import ROOT,dump,plan
from . import audio,post

def shot_table():
    src=ROOT/'legacy/2.5D_scripts/blender/build_scene.py'
    tree=ast.parse(src.read_text(encoding='utf8'))
    for node in tree.body:
        if isinstance(node,ast.Assign) and getattr(node.targets[0],'id','')=='SHOTS':return ast.literal_eval(node.value)
    raise ValueError('Không có SHOTS của tập 1')

def classic(quality,threads,only_preview):
    from may import blender,runlog,SIZES
    if not blender():raise ValueError('Cần Blender')
    src=ROOT/'legacy/2.5D_scripts/blender'
    dest=ROOT/'build'/('classic-'+quality)
    dest.mkdir(parents=True,exist_ok=True)
    for n in ['build_scene.py','make_chars.py','make_textures.py','ep1_anim.py']:
        code=(src/n).read_text(encoding='utf8')
        code=code.replace('bpy.data.materials.new(name); nt','bpy.data.materials.new(name); m.use_nodes=True; nt')
        code=re.sub(r"'C:/Windows/Fonts/[^']+?\.ttf'",lambda _:repr(str(ROOT/'assets/fonts/Nunito_700Bold.ttf')),code)
        (dest/n).write_text(code,encoding='utf8')
    for n in ['make_chars.py','make_textures.py']:
        runlog([sys.executable,str(dest/n)],dest,'classic.log')
    settings=dest/'settings.py'
    w,samples=SIZES[quality];h=w*16//9
    settings.write_text(f'''import bpy
s=bpy.context.scene
s.render.resolution_percentage=100
s.render.resolution_x={w}
s.render.resolution_y={h}
s.eevee.taa_render_samples={samples}
s.render.use_freestyle={quality in ['hd','full']}
s.eevee.use_shadows={quality in ['hd','full']}
for cam in bpy.data.cameras: cam.dof.use_dof={quality in ['hd','full']}
for light in bpy.data.lights:light.use_shadow={quality in ['hd','full']}
bpy.data.objects['bk_glow'].scale=(.0001,)*3
bpy.data.objects['CAM_s18'].delta_location=(-.10,-.26,.21)
sky=bpy.data.objects['n_sky']
for f,x,z,k in [(880,-60,24,1),(885,0,-5,1.95)]:
    sky.location.x=x
    sky.location.z=z
    sky.scale=(k,)*3
    for a in ['location','scale']:sky.keyframe_insert(data_path=a,frame=f)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(__import__('pathlib').Path(__file__).parent/'classic.blend'))
''',encoding='utf8')
    import os
    previous=os.environ.get('EP');os.environ['EP']='1'
    try:runlog([blender(),'-b','-t',str(threads),'--python-exit-code','1','-P',str(dest/'build_scene.py'),'-P',str(settings)],dest,'classic.log')
    finally:
        if previous is None:os.environ.pop('EP',None)
        else:os.environ['EP']=previous
    cfg=plan({'title':'Tập 1 • Classic','beat':False,'shots':[dict(text='',duration=b-a,cue='none') for _,a,b in shot_table()]})
    cfg.update(resolution=[w,h],frames=512,seconds=34.1);cfg['shots'][-1]['end']=512
    audio.mix(cfg,src,dest);dump(dest/'timeline.json',cfg)
    (dest/'frames').mkdir(exist_ok=True)
    targets=[post.mid(s) for s in cfg['shots']] if only_preview else range(1,513)
    missing=[i for i in targets if not post.valid(post.frame(dest,i),(w,h))]
    if missing:
        runlog([blender(),'-b',str(dest/'classic.blend'),'-t',str(threads),'-o','//original/f_####','-F','PNG','-f',','.join(str((n-1)*2) for n in missing)],dest,'classic.log')
        for i in missing: (dest/'original'/f'f_{(i-1)*2:04d}.png').replace(post.frame(dest,i))
    post.board(cfg,dest)
    if not only_preview:post.export(cfg,dest)
    print(dest)
