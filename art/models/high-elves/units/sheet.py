"""Review sheet of models: one row for each GLB, seen from front, left, back, three quarters and the camera of the game.

blender -b --factory-startup -P sheet.py -- <out.png> <model.glb> [...] [views=front,left,back,quarter,game] [zoom=x,y,z,size]
Axes: front +X, up +Z. `zoom` looks at a point (in the measures of the model) with that width instead of the whole.
"""
import bpy, math, os, subprocess, sys, tempfile
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; opt = dict(x.split('=', 1) for x in a if '=' in x); out, *src = [x for x in a if '=' not in x]
V = {'front': (0, 0), 'left': (90, 0), 'back': (180, 0), 'right': (-90, 0), 'quarter': (38, 12), 'game': (20, 38), 'top': (0, 89.9), 'under': (0, -60)}
views = opt.get('views', 'front,left,back,quarter,game').split(','); tmp = tempfile.mkdtemp(); shots = []
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x = s.render.resolution_y = int(opt.get('size', 640)); s.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (.62, .64, .67, 1); b.inputs[1].default_value = .9
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 2.6; sun.data.angle = .2
for k, f in enumerate(src):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); new = [o for o in bpy.data.objects if o not in old]
    p = [o.matrix_world @ Vector(c) for o in new if o.type == 'MESH' for c in o.bound_box]; lo, hi = (Vector([g(q[i] for q in p) for i in range(3)]) for g in (min, max)); mid = (lo + hi) / 2; r = (hi - lo).length
    cam.data.ortho_scale = max(hi - lo) * 1.06
    if 'zoom' in opt: z = [float(v) for v in opt['zoom'].split(',')]; mid = Vector(z[:3]); cam.data.ortho_scale = z[3]
    print('MODEL', os.path.basename(f), 'triangles', sum(len(q.vertices) - 2 for o in new if o.type == 'MESH' for q in o.data.polygons), 'size', [round(v, 3) for v in hi - lo], 'middle', [round(v, 3) for v in mid])
    for v in views:
        az, el = (math.radians(x) for x in V[v]); d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        cam.location = mid + d * (r * 2 + 1); cam.data.clip_end = r * 5 + 5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        sun.rotation_euler = (-(d + Vector((0, 0, .9)) + Vector((-d.y, d.x, 0)) * -.6)).to_track_quat('-Z', 'Y').to_euler()
        shots.append(f'{tmp}/{k}-{v}.png'); s.render.filepath = shots[-1]; bpy.ops.render.render(write_still=True)
    for o in new: bpy.data.objects.remove(o)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
subprocess.run(['magick', 'montage', *shots, '-tile', f'{len(views)}x', '-geometry', '+2+2', out], check=True)
