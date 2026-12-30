"""Bend a rigged unit in five rough poses, to see bad weights before there are clips (T643).

blender -b --python-exit-code 1 -P poses.py -- <unit> <rig dir> <out prefix> [scale=2.7]
T, relaxed, stride, squat, blow over the head: <prefix>-f-<pose>.png from the front, -b- from behind. The poses are no animation. scale: metres the picture
shows; more for a long weapon.
"""
import bpy,sys,math,os,runpy
import numpy as np
from mathutils import Matrix,Vector
unit,src,out=sys.argv[sys.argv.index('--')+1:][:3]; bpy.ops.wm.open_mainfile(filepath=f'{src}/{unit}.blend'); rig=bpy.data.objects['Armature']; s=bpy.context.scene
s.render.engine='BLENDER_EEVEE'; s.render.resolution_x,s.render.resolution_y=560,640; s.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.64,.62,1)
sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); s.collection.objects.link(sun); sun.data.energy=2.6; sun.rotation_euler=(math.radians(45),0,math.radians(35))
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera=c; c.data.type='ORTHO'; c.data.ortho_scale=float(next((a[6:] for a in sys.argv if a.startswith('scale=')),2.7))
P={'T':{},
 'relaxed':{'upperarm_l':('Y',68),'upperarm_r':('Y',-68),'lowerarm_l':('X',-22),'lowerarm_r':('X',-22)},
 'stride':{'thigh_l':('X',-32),'calf_l':('X',12),'thigh_r':('X',24),'calf_r':('X',30),'upperarm_l':('XY',(28,66)),'upperarm_r':('XY',(-28,-66)),'lowerarm_l':('X',-20),'lowerarm_r':('X',-35),'spine_02':('Z',8)},
 'squat':{'pelvis_at':(0,.12,-.24),'thigh_l':('X',-72),'calf_l':('X',88),'thigh_r':('X',-72),'calf_r':('X',88),'spine_01':('X',18),'spine_02':('X',12),'upperarm_l':('Z',-70),'upperarm_r':('Z',70),'head':('X',-14)},
 'blow':{'upperarm_l':('YZ',(-52,-50)),'upperarm_r':('YZ',(52,50)),'lowerarm_l':('Z',-45),'lowerarm_r':('Z',45),'spine_02':('X',-14),'thigh_l':('X',-18),'calf_l':('X',14)}}
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import hang
U=runpy.run_path(os.path.join(os.environ.get('KIT_UNITS',os.path.join(HERE,'..')),unit,'rig/unit.py'))['U']; body=next(o for o in bpy.data.objects if o.type=='MESH')
def points(): return np.array([v.co for v in body.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices])
def world(b,axes,v):
    pb=rig.pose.bones[b]; R=Matrix.Identity(3); v=v if isinstance(v,tuple) else (v,)
    for a,d in zip(axes,v): R=Matrix.Rotation(math.radians(d),3,a)@R
    m=pb.bone.matrix_local.to_3x3(); pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=(m.inverted()@R@m).to_quaternion()
for n,p in P.items():
    for pb in rig.pose.bones: pb.matrix_basis=Matrix()
    for b,v in p.items():
        if b=='pelvis_at': pb=rig.pose.bones['pelvis']; pb.location=pb.bone.matrix_local.to_3x3().inverted()@Vector(v)
        else: world(b,*v)
    if 'hang' in U: rig.animation_data_clear(); hang.swing(U,rig,body,1,False,points)
    for k,az in (('f',28),('b',205)):
        a=math.radians(az); d=Vector((math.sin(a)*.95,-math.cos(a)*.95,.32)).normalized(); c.location=Vector((0,0,.98))+d*8; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); s.render.filepath=f'{out}-{k}-{n}.png'; bpy.ops.render.render(write_still=True)
