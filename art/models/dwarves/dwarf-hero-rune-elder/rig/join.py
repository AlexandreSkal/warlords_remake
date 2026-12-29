"""Join the light body and the standard of the Rune Elder in one mesh with one texture set; his rod stays a mesh of its own (T604, method of T583).

blender -b --factory-startup --python-exit-code 1 -P join.py -- <dir with body-, weapon- and standard-light.glb> <out dir> [--shape]
Metres, 1.50 m tall, facing -Y, T-pose. No finger bones: both hands are closed, the right one round the rod, the left one round
the standard. Writes elder-joined.blend; the vertex attribute `part` marks the pieces of the body mesh: 0 body, 1 standard.
The object RuneRod has its origin where the hand closes, haft +Z to the head, as every weapon ("Sockets" in art/pipeline/README.md).
grip.json has the line of both hafts. --shape stops before the bake.
"""
import json, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
import join_unit as ju
from bake import _pixels

R = .0245                                                        # radius of both hafts in the hands; 0.032 and 0.029 in model/light
HOLD = {'rod': .165, 'standard': .84}                            # height of the hand on each piece, from its lower end
ROD, TEAM = .80, np.array([0x2F, 0x5F, 0xA8]) / 255 * .8         # length of the rod; blue of the race, as in make_light.py
src, out, *more = sys.argv[sys.argv.index('--') + 1:]
os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)


def bring(piece, name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, piece + '-light.glb')); new = set(bpy.data.objects) - old
    o = next(o for o in new if o.type == 'MESH'); m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); o.name = name
    for e in new - {o}: bpy.data.objects.remove(e)
    ju.weld(o); return o


body, rod, standard = bring('body', 'body'), bring('weapon', 'RuneRod'), bring('standard', 'standard')
body.data.transform(ju.rot(-90, 'Z')); c = ju.points(body); s = 1.5 / np.ptp(c[:, 2]); body.data.transform(Matrix.Scale(s, 4) @ Matrix.Translation((0, 0, -c[:, 2].min())))
rod.data.transform(ju.rot(-90, 'X')); c = ju.points(rod); s = ROD / np.ptp(c[:, 2]); rod.data.transform(Matrix.Scale(s, 4) @ Matrix.Translation((0, 0, -c[:, 2].min())))      # upright on 0, head up
print('triangles', {o.name: ju.count(o) for o in (body, rod, standard)})


def clean_panel():
    """The blue panel of the light model has a worn patch low on it: even out its colour, shine and relief."""
    nt = body.data.materials[0].node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    img = bs.inputs['Base Color'].links[0].from_node.image; nm = bs.inputs['Normal'].links[0].from_node.inputs['Color'].links[0].from_node.image
    a, q = _pixels(img), _pixels(nm); assert a.shape == q.shape; k = np.clip((a[..., 2] - np.maximum(a[..., 0], a[..., 1]) * 1.25) / .06, 0, 1) * np.clip((a[..., 2] - .22) / .06, 0, 1); k = k[..., None]      # not the dark cloth, which is bluish too
    fold = np.clip((a[..., :3] @ np.array([.3, .59, .11]) / (TEAM @ np.array([.3, .59, .11]))), .93, 1.12)[..., None]
    a[..., :3] = a[..., :3] * (1 - k) + TEAM * fold * k; img.pixels.foreach_set(a.ravel()); img.update(); img.pack()
    q[..., :3] = q[..., :3] * (1 - k * .75) + np.array([.5, .5, 1]) * k * .75; nm.pixels.foreach_set(q.ravel()); nm.update(); nm.pack()
    r = next(i for i in bpy.data.images if i.name.endswith('_orm') and i.size[0] == img.size[0] and 'body' in i.name); w = _pixels(r); w[..., :3] = w[..., :3] * (1 - k) + np.median(w[k[..., 0] > .9][:, :3], axis=0) * k; r.pixels.foreach_set(w.ravel()); r.update(); r.pack(); print('texels of the panel', int((k > .9).sum()))


clean_panel()

# the robe behind the blue panel nearly touches it and would come through in a step: 1.5 cm more room between them
tree = BVHTree.FromPolygons([v.co for v in body.data.vertices], [tuple(p.vertices) for p in body.data.polygons]); moved = 0
for v in body.data.vertices:
    c = v.co
    if abs(c.x) < .107 and .21 < c.z < .69 and c.y < -.125 and tree.ray_cast(c + Vector((0, -.002, 0)), Vector((0, -1, 0)))[0]: c.y += .015 * min((.69 - c.z) / .10, 1); moved += 1
lining = 0
for v in body.data.vertices:                                     # and 1.2 cm between the robe and its lining behind, above the hem
    c = v.co; ray = Vector((c.x, c.y, 0)).normalized()
    if c.y > .05 and .205 < c.z < .42:
        hit = tree.ray_cast(c + ray * .003, ray)
        if hit[0] and hit[3] < .08: v.co = c - ray * .012; lining += 1
print('robe behind the panel', moved, 'lining', lining)

# --- hands, measured on the left one: palm to x 0.72, fingers to 0.813, the thumb beside them ---------------------------------
thumb = lambda c: c.y < -.040 and c.x < .748 and not (.716 < c.x < .748 and c.z > 1.105 and c.y > -.050)
HAND = dict(is_thumb=thumb, wrist=.636, knuckle=.687, mid=.014, r=R, slant=8, most=200, thumb=(62, 18), thumb_root=(.660, -.046), start=(.643, .676), cuts=(.004, .030, .058, .086), finger=(1.088, .017))
for v in body.data.vertices:                                     # finger tips rounder: the corners at both sides would stand out of the fist as spikes
    c = v.co; t = min(max((abs(c.x) - .74) / .06, 0), 1)
    if t and not thumb(Vector((abs(c.x), c.y, c.z))): c.y += (.014 - c.y) * .28 * t
GRIP = {s: ju.bend_hand(body, s, **HAND) for s in 'rl'}


def slim(o, lo, hi, r0, r1=R):
    """Bring what is only haft from radius r0 to r1."""
    for v in o.data.vertices:
        c = v.co
        if lo <= c.z <= hi and np.hypot(c.x, c.y) < r0 * 1.25: c.x *= r1 / r0; c.y *= r1 / r0


def place(side, name, o, front):
    """Matrix from the piece, upright on 0, into the hand. front: its own direction that looks away from the knuckles."""
    g = GRIP[side]; along, away = Vector(g['along']), Vector(g['away']); f = Vector(front)
    own = Matrix((f, Vector((0, 0, 1)).cross(f), (0, 0, 1))).transposed(); goal = Matrix((away, along.cross(away), along)).transposed(); z = ju.points(o)[:, 2]
    GRIP[name] = {'front': list(along), 'edge': list(away), 'at': g['at'], 'head': float(z.max() - HOLD[name]), 'butt': float(z.min() - HOLD[name])}
    return Matrix.Translation(g['at']) @ (goal @ own.inverted()).to_4x4()


slim(rod, .045, .48, .0320); slim(standard, .1799, 2.20, .0290)
m = place('r', 'rod', rod, (1, 0, 0)); rod.data.transform(Matrix.Translation((0, 0, -HOLD['rod']))); rod.data.name = 'RuneRod'; rod.matrix_world = m
m = place('l', 'standard', standard, (0, -1, 0)); standard.data.transform(m @ Matrix.Translation((0, 0, -HOLD['standard'])))
o = ju.join([body, standard], 'RuneElder'); json.dump(GRIP, open(os.path.join(out, 'grip.json'), 'w'), indent=1)
print('SHAPE', ju.count(o), '+', ju.count(rod), 'triangles')
if '--shape' in more: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'elder-shape.blend')); sys.exit()
rod.hide_render = True
ju.one_texture(o, 'elder', 2048, 1024, lambda c, part: 1.6 if part == 0 and c.z > 1.20 and abs(c.x) < .16 and c.y < 0 else False)
rod.hide_render = False; rod.data.materials[0].name = 'M_RuneRod'; rod.data.uv_layers[0].name = 'UVMap'
for n in rod.data.materials[0].node_tree.nodes:
    if n.type == 'NORMAL_MAP': n.uv_map = 'UVMap'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'elder-joined.blend'), compress=True)
c = ju.points(o); print('SAVED', ju.count(o), 'triangles', len(o.data.vertices), 'vertices', c.min(0).round(3), c.max(0).round(3))
