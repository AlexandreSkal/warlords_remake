"""One picture row per pose, from four sides (T214).

blender -b <dir>/runelord.blend -P film.py -- <grip.json> <out dir> <pixels> [pose ...]
"""
import json, math, os, sys
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import poses
grip, out, size, *names = sys.argv[sys.argv.index('--') + 1:]; grip = json.load(open(grip))
bones = json.load(open(os.path.join(HERE, '../../../../pipeline/skeletons/humanoid.json')))['bones']
sc = bpy.context.scene; rig = bpy.data.objects['Armature']; sc.render.resolution_x = sc.render.resolution_y = int(size); sc.view_settings.view_transform = 'Standard'
for e in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
    try: sc.render.engine = e; break
    except TypeError: pass
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (.6, .6, .6, 1); b.inputs[1].default_value = .9
s = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(s); s.data.energy = 2.4; s.rotation_euler = (math.radians(45), 0, math.radians(-30))
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c; c.data.type = 'ORTHO'; c.data.ortho_scale = 2.4
for name in names or poses.POSES:
    turns, info = poses.make(rig, grip, name, bones); poses.apply(rig, turns, bones); print(name, info)
    for i, (az, el) in enumerate(((0, 0), (-90, 0), (35, 38), (205, 38))):
        a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        c.location = Vector((-.1, -.1, 1.0)) + d * 6; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(out, f'{name}-{i}.png'); bpy.ops.render.render(write_still=True)
