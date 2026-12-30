"""Pictures of the parts of the Gobshooter from their GLBs, on white (T675).

blender -b --factory-startup -P show.py -- <dir with *-high.glb or *-light.glb> high|light <out dir> <part:view,...> [pixels] [wire]
part: body, wheel, bow, winch, seat, goblin or all (both wheels, without the goblin), full (with him). view: front, left, back, right, top, corner, rear.
"""
import math, os, sys
import bpy
from mathutils import Matrix, Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../../../../concepts/orcs/gobshooter')]
from machine_plan import WHEEL_Y
src, kind, out, want, *rest = sys.argv[sys.argv.index('--') + 1:]; px = int(rest[0]) if rest else 1200; os.makedirs(out, exist_ok=True)
want = [w.split(':') for w in want.split(',')]; parts = ['body', 'wheel', 'bow', 'winch', 'seat', 'goblin']; need = {p for p, _ in want}
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; have = {}
for p in parts:
    if not (p in need or ('all' in need and p != 'goblin') or 'full' in need): continue
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{src}/{p}-{kind}.glb'); bpy.context.view_layer.update(); have[p] = [o for o in bpy.data.objects if o not in old and o.type == 'MESH']
if 'wheel' in have:
    c = have['wheel'][0].copy(); s.collection.objects.link(c); c.matrix_world = Matrix.Translation((0, 2 * WHEEL_Y, 0)) @ Matrix.Rotation(math.pi, 4, 'Z') @ have['wheel'][0].matrix_world; have['wheel_r'] = [c]
bpy.context.view_layer.update()
s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 24; s.eevee.use_raytracing = False; s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = px; s.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.92, .92, .92, 1); bg.inputs[1].default_value = .62
lamps = []
for turn, tip, power in ((-35, 48, 3.0), (50, 60, 1.3)): l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(l); l.data.energy = power; l.data.angle = .3; lamps.append((l, turn, tip))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'
VIEWS = {'front': (0, 0), 'left': (0, 90), 'back': (0, 180), 'right': (0, 270), 'corner': (38, 38), 'rear': (38, 218), 'top': (90, 90)}
s.render.image_settings.color_mode = 'RGBA'
for part, view in want:
    show = [o for p, os_ in have.items() for o in os_ if p == part or part == 'full' or (part == 'all' and p != 'goblin')]
    for os_ in have.values():
        for o in os_: o.hide_render = o not in show
    q = [o.matrix_world @ V(c) for o in show for c in o.bound_box]; lo, hi = (V([f(p[i] for p in q) for i in range(3)]) for f in (min, max)); mid = (lo + hi) / 2
    up, turn = (math.radians(a) for a in VIEWS[view]); d = V((math.sin(turn) * math.cos(up), -math.cos(turn) * math.cos(up), math.sin(up))); r = (-d).to_track_quat('-Z', 'Y').to_matrix()
    if view == 'top': r = Matrix((V((0, 1, 0)), V((-1, 0, 0)), V((0, 0, 1)))).transposed().inverted().transposed()
    wide = max(max((p - mid).dot(r.col[i]) for p in q) - min((p - mid).dot(r.col[i]) for p in q) for i in (0, 1)) if view in ('corner', 'rear') else max(hi - lo)
    cam.matrix_world = Matrix.LocRotScale(mid + d * 12, r, None); cam.data.ortho_scale = wide / .88
    for l, a, b in lamps: l.rotation_euler = (math.radians(b), 0, turn + math.radians(a))
    s.render.filepath = f'{out}/{part}-{view}.png'; bpy.ops.render.render(write_still=True)
