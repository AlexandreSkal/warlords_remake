"""Sheet of pictures of some GLB, one row each: blender -b -P show.py -- <out.png> <size> <angles, 0 is the front> <zoom[:height]> <glb>... (T655)."""
import bpy,sys,math,os
from mathutils import Vector
out,size,azs,zoom,*gl=sys.argv[sys.argv.index('--')+1:]
size=int(size); azs=[float(a) for a in azs.split(',')]; zz=zoom.split(':'); z=float(zz[0]); cz=float(zz[1]) if len(zz)>1 else 0
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
s.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
s.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(.62,.62,.62,1); b.inputs[1].default_value=1
s.render.resolution_x=s.render.resolution_y=size
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera=cam; cam.data.type='ORTHO'
sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); sun.data.energy=2.6; s.collection.objects.link(sun)
n=0
for g in gl:
    before=set(s.objects); bpy.ops.import_scene.gltf(filepath=g); new=[o for o in s.objects if o not in before]; me=[o for o in new if o.type=='MESH']
    pts=[o.matrix_world@v.co for o in me for v in o.data.vertices][::7]; lo=Vector(min(p[i] for p in pts) for i in range(3)); hi=Vector(max(p[i] for p in pts) for i in range(3)); c=(lo+hi)/2; d=max(hi-lo); c.z+=cz*d
    cam.data.ortho_scale=d*1.06/z
    for az in azs:
        a=math.radians(az); v=Vector((math.cos(a),math.sin(a),.12 if az%90 else 0)).normalized(); cam.location=c+v*d*4; q=(-v).to_track_quat('-Z','Y'); cam.rotation_euler=q.to_euler(); sun.rotation_euler=(math.radians(48),0,a+math.radians(60))
        s.render.filepath='%s.%03d.png'%(out,n); bpy.ops.render.render(write_still=True); n+=1
    for o in new: bpy.data.objects.remove(o)
os.system('montage %s -tile %dx -geometry +4+4 %s && rm %s'%(' '.join('%s.%03d.png'%(out,i) for i in range(n)),len(azs),out,' '.join('%s.%03d.png'%(out,i) for i in range(n))))
