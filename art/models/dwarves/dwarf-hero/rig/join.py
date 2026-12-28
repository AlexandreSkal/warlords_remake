"""Join the light body, head band, hammer and standard of the Dwarf Hero in one mesh with one texture set (T583, method of T212).

blender -b --factory-startup --python-exit-code 1 -P join.py -- <dir with the *.glb of model/light> <out dir> [--shape]
Metres, 1.50 m tall, facing -Y, T-pose. There are no finger bones: both hands are closed, the right one round the
hammer, the left one round the standard. Writes hero-joined.blend and .glb; the vertex attribute `part` marks the
pieces: 0 body, 1 head band, 2 hammer, 3 standard. grip.json has the line of both hafts. --shape stops before the bake.
"""
import json, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
import join_unit as ju

R = .0245                                                        # radius of both hafts in the hands; 0.028 and 0.029 in model/light, too thick for his fingers
HOLD = {'hammer': .17, 'standard': .84}                          # height of the hand on each piece, from its lower end
src, out, *more = sys.argv[sys.argv.index('--') + 1:]
os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)


def bring(file):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, file)); found = {}
    for o in [o for o in set(bpy.data.objects) - old if o.type == 'MESH']:
        m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); found[o.name.split('_')[0]] = o
    return found


O = bring('light-set.glb'); body, band = O['body'], O['headband']
for k in ('hammer', 'standard'): bpy.data.objects.remove(O[k])
hammer, standard = bring('hammer-light.glb')['hammer'], bring('standard-light.glb')['standard']      # these stand upright on 0, front -Y
for o in (body, band): o.data.transform(ju.rot(-90, 'Z'))
for o in (body, band, hammer, standard): ju.weld(o)
print('triangles', {o.name: ju.count(o) for o in (body, band, hammer, standard)})

# --- head band: in model/light it stands 1 cm to his left and loose at the brow; close it round the head -----------------------
def fit_band(clear=.004):
    """Move every point of the band out or in by a smooth amount for its direction, its upper and its lower edge each by their own, so that it leans with the skull."""
    c0 = Vector((0, .02, 0)); tree = lambda o: BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(q.vertices) for q in o.data.polygons]); head, ring = tree(body), tree(band)
    way = lambda a: Vector((np.sin(a), -np.cos(a), 0)); angles = np.radians(np.arange(0, 360, 10)); mids, need = [], []
    def skin(a, z): return (head.ray_cast(c0 + way(a) * .4 + Vector((0, 0, z)), -way(a))[0] - c0 - Vector((0, 0, z))).length
    for a in angles:
        hits = [(z, (q - c0 - Vector((0, 0, z))).length) for z in np.arange(1.37, 1.47, .002) for q in [ring.ray_cast(c0 + Vector((0, 0, z)), way(a))[0]] if q]
        hits = [h for h in hits if h[0] > max(hits)[0] - .038]; zs = [z for z, _ in hits]; inner = min(r for _, r in hits); mids.append((min(zs) + max(zs)) / 2)
        need.append([skin(a, mids[-1] + e) + clear - inner for e in (-.018, .018)])
    base = lambda a: np.stack([np.ones_like(a), np.cos(a), np.sin(a), np.cos(2 * a), np.sin(2 * a), np.cos(3 * a)], -1); B = base(angles); need = np.array(need)
    k = np.linalg.lstsq(B, need, rcond=None)[0]; k[0] += np.percentile(need - B @ k, 85, axis=0); level = np.linalg.lstsq(B, np.array(mids), rcond=None)[0]
    for v in band.data.vertices:
        d = Vector((v.co.x, v.co.y - c0.y, 0)); a = np.arctan2(d.x, -d.y); low, high = base(np.array(a)) @ k; h = v.co.z - float(base(np.array(a)) @ level); t = min(max(h / .036 + .5, 0), 1); r = d.length + low * (1 - t) + high * t
        if h < -.026: r = max(r, skin(a, v.co.z) + .007)          # the cheek plates pass outside the beard
        v.co += d.normalized() * float(r - d.length)
    print('band: lower edge', (B @ k)[:, 0].round(3).min(), (B @ k)[:, 0].round(3).max(), 'upper edge', (B @ k)[:, 1].round(3).min(), (B @ k)[:, 1].round(3).max())


fit_band()

# --- hands, measured on the left one ---------------------------------------------------------------------------------------
thumb = lambda c: c.y < (-.012 if c.x < .69 else -.027) and c.x < .745 and c.z < 1.135
HAND = dict(is_thumb=thumb, wrist=.645, knuckle=.708, mid=.036, r=R, slant=8, most=200, thumb=(62, 18), thumb_root=(.672, -.018), start=(.650, .690), cuts=(.004, .036, .070))
GRIP = {s: ju.bend_hand(body, s, **HAND) for s in 'rl'}

# --- hafts, slimmed where nothing but the haft is; both pieces point forward out of the thumb side ----------------------------
def place(o, side, name, front, slim):
    """front: own direction that looks away from the fingers' knuckles, forward when he stands with the forearm ahead."""
    g = GRIP[side]; along, away = Vector(g['along']), Vector(g['away']); lo, hi, r0 = slim
    for v in o.data.vertices:
        c = v.co
        if lo <= c.z <= hi and np.hypot(c.x, c.y) < r0 * 1.12: c.x *= R / r0; c.y *= R / r0
    f = Vector(front); own = Matrix((f, Vector((0, 0, 1)).cross(f), (0, 0, 1))).transposed(); goal = Matrix((away, along.cross(away), along)).transposed()
    p = ju.points(o); top, low = p[:, 2].max(), p[:, 2].min()
    o.data.transform(Matrix.Translation(g['at']) @ (goal @ own.inverted()).to_4x4() @ Matrix.Translation((0, 0, -HOLD[name])))
    GRIP[name] = {'front': list(along), 'edge': list(away), 'at': g['at'], 'head': float(top - HOLD[name]), 'butt': float(low - HOLD[name])}


place(hammer, 'r', 'hammer', (-1, 0, 0), (.0399, .90, .0290))            # striking face ahead, spike behind
place(standard, 'l', 'standard', (0, -1, 0), (.1799, 2.20, .0305))       # the front of the banner ahead

# --- one mesh without what nobody can see --------------------------------------------------------------------------------------
ju.drop_hidden((body, band), lambda c: c.z > 1.38 and abs(c.x) < .2)       # only under the head band: elsewhere a pose may open the view
o = ju.join([body, band, hammer, standard], 'DwarfHero')
json.dump(GRIP, open(os.path.join(out, 'grip.json'), 'w'), indent=1)
if '--shape' in more: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'hero-shape.blend')); sys.exit()
ju.one_texture(o, 'hero', 2048, 1024, lambda c, part: 1.6 if part == 0 and c.z > 1.22 and abs(c.x) < .12 and c.y < .02 else False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'hero-joined.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'hero-joined.glb'), export_format='GLB', export_tangents=True)
c = ju.points(o); print('SAVED', ju.count(o), 'triangles', len(o.data.vertices), 'vertices', c.min(0).round(3), c.max(0).round(3))
