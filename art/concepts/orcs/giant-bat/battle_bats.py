"""The bat in poses of its clips, seen by the camera of the battle picture, with its shadow, on nothing (T671).
blender -b --factory-startup --python-exit-code 1 -P battle_bats.py -- <giant-bat-clips.blend> <out dir> <clip,frame,azimuth> ...   (pixels: 72 for a metre of the model, times 4)"""
import math, os, sys
import bpy
from mathutils import Vector
src, out, *poses = sys.argv[sys.argv.index('--') + 1:]; os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=src); s = bpy.context.scene; rig = bpy.data.objects['Armature']
s.render.engine = 'CYCLES'; s.cycles.samples = 48; s.cycles.device = 'CPU'; s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'; s.render.resolution_x = s.render.resolution_y = 1600
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .6, .7, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .22
bpy.ops.mesh.primitive_plane_add(size=60); g = bpy.context.object; g.is_shadow_catcher = True
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 5; sun.data.angle = .04; sun.data.color = (1, .84, .62)
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; c.data.type = 'ORTHO'; c.data.ortho_scale = 400 / 72
for i, p in enumerate(poses):
    clip, f, az = p.split(','); rig.animation_data.action = bpy.data.actions[clip]; s.frame_set(int(f)); a, e = math.radians(float(az)), math.radians(38); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    c.location = Vector((0, 0, 1.3)) + d * 20; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); right = c.matrix_basis.to_3x3().col[0]; fwd = Vector((-d.x, -d.y, 0)).normalized(); r = Vector((d.y, -d.x, 0)).normalized() * -1; r = r if r.dot(right) > 0 else -r
    sun.rotation_euler = (r * .85 - fwd * .55 + Vector((0, 0, -1.25))).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = f'{os.path.abspath(out)}/bat-{i}.png'; bpy.ops.render.render(write_still=True)
print('BATS done')
