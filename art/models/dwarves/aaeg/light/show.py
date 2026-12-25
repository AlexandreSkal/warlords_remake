"""Pictures of the Eagle to check by eye (T345).

blender -b -P show.py -- <model.glb> <out prefix> <view[:pixels[:zoom[:x,y,z]]]> ...

Views: front left back right top bottom game (38 degrees, from the front corner) gameback. zoom 2 shows half as much;
x,y,z is the middle of the picture. Front +X, up +Z. Prints nothing but errors.
"""
import math, sys
import bpy
from mathutils import Vector

src, out, *views = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); s = bpy.context.scene
p = [o.matrix_world @ Vector(c) for o in s.objects if o.type == 'MESH' for c in o.bound_box]; lo, hi = (Vector(f(q[k] for q in p) for k in range(3)) for f in (min, max))
try: s.render.engine = 'BLENDER_EEVEE'
except TypeError: s.render.engine = 'BLENDER_EEVEE_NEXT'
s.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (.62, .62, .62, 1); b.inputs[1].default_value = .8
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 2.2; sun.rotation_euler = (math.radians(35), math.radians(20), 0)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'
t = math.radians(38); c = math.cos(t)
way = dict(front=(1, 0, 0), left=(0, 1, 0), back=(-1, 0, 0), right=(0, -1, 0), top=(-1e-4, 0, 1), bottom=(-1e-4, 0, -1), game=(c * .8, c * .6, math.sin(t)), gameback=(-c * .8, c * .6, math.sin(t)))
for v in views:
    name, px, zoom, at = (v.split(':') + ['768', '1', ''][len(v.split(':')) - 1:])[:4]
    d = Vector(way[name]).normalized(); mid = Vector(map(float, at.split(','))) if at else (lo + hi) / 2
    cam.location = mid + d * 5; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cam.data.ortho_scale = max(hi - lo) * 1.06 / float(zoom)
    s.render.resolution_x = s.render.resolution_y = int(px); s.render.filepath = f'{out}-{name}{"" if zoom == "1" else "-near"}.png'; bpy.ops.render.render(write_still=True)
