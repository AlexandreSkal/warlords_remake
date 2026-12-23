"""Render every action of a rigged FBX to an MP4 preview (3/4 view, grey background).

blender -b -P render_clip.py -- rigged.(fbx|blend) out_dir
A .blend from assemble_unit.py renders the body with its gear. Writes <out_dir>/<action>.mp4 (720p, scene fps). Used for the Hub animation slots.
"""
import bpy, sys, math, os, shutil, subprocess, tempfile
from mathutils import Vector

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
if src.endswith('.blend'):
    bpy.ops.wm.open_mainfile(filepath=src)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=src)
scene = bpy.context.scene
arm = next(o for o in scene.objects if o.type == 'ARMATURE')
mesh = scene.objects.get('body') or next(o for o in scene.objects if o.type == 'MESH')
height = mesh.dimensions.z
scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items.keys() else 'BLENDER_EEVEE'
scene.render.resolution_x, scene.render.resolution_y = 1280, 720
scene.render.image_settings.file_format = 'PNG'  # Blender 5.x: frames, then ffmpeg
world = bpy.data.worlds.new('w'); scene.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.8, 0.8, 0.8, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); scene.collection.objects.link(sun)
sun.data.energy = 3; sun.rotation_euler = (math.radians(50), 0, math.radians(30))
bpy.ops.mesh.primitive_plane_add(size=height * 8)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); scene.collection.objects.link(cam)
scene.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = height * 2.2
target = Vector((0, 0, height * 0.5))
# 3/4 view from above, like an RTS camera (Tripo rigs face -Y after FBX import).
cam.location = target + Vector((height * 3, -height * 3, height * 3))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
os.makedirs(out, exist_ok=True)
for action in bpy.data.actions:
    arm.animation_data.action = action
    scene.frame_start, scene.frame_end = map(int, action.frame_range)
    name = action.name.split('|')[-1].split('.')[0]
    frames = tempfile.mkdtemp()
    scene.render.filepath = os.path.join(frames, 'f')
    bpy.ops.render.render(animation=True)
    target_file = os.path.join(out, name + '.mp4')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', str(scene.render.fps),
                    '-start_number', str(scene.frame_start), '-i', os.path.join(frames, 'f%04d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', target_file], check=True)
    shutil.rmtree(frames)
    print('CLIP', name, scene.frame_start, scene.frame_end, scene.render.fps, target_file)
