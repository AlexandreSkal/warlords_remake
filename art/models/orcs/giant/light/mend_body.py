"""Mend the body Tripo made for the Giant, without a second run (T674).

    blender -b --factory-startup --python-exit-code 1 -P mend_body.py -- <decoded.glb> <out dir>

- The spikes on the shoulder plates came out melted, one split in two, all of them metal: each is found as what stands out of its plate, pressed flat
  into the gold, and set again as a clean horn at the same place, as high as the better one of the pair (`TWINS`).
- His right eye was scrambled: a mirrored piece of the left half of the face takes its place. Both eyes go from pale to deep amber.
- Each hand had a sixth finger: drawn into the palm.
- The wear of the gold lay in deep pits: half as deep.
Axes: front +X, his left +Y, up +Z. Writes body-mended.glb (all), body-shape.glb (without horns, what make_light.py reduces) and horns-light.glb (its `add=`).
"""
import math, os, sys
from collections import defaultdict
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

src, out = sys.argv[sys.argv.index('--') + 1:]; os.makedirs(out, exist_ok=True)
EYE = np.array((.0195, .333))                                     # y, z of his left eye
PIECE, REACH = np.array((.020, .331)), np.array((.0145, .020))   # the piece of face, an oval whose rim has nearly the same colours on both sides
EDGE = .080, .124, .150                                          # y, off the middle, of the back edge of the shoulder plates: from, to, and as far as the clean plate beside it
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
o = next(x for x in bpy.context.scene.objects if x.type == 'MESH'); M = o.matrix_world.copy(); o.parent = None; o.data.transform(M); o.matrix_world.identity(); me = o.data
for x in list(bpy.data.objects):
    if x != o: bpy.data.objects.remove(x)
bpy.context.view_layer.objects.active = o; o.select_set(True)
if me.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-6); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.shade_smooth()

n = len(me.vertices); p = np.empty(n * 3); me.vertices.foreach_get('co', p); p = p.reshape(-1, 3); me.calc_loop_triangles(); m = len(me.loop_triangles)
tri, loop = np.empty(m * 3, int), np.empty(m * 3, int); me.loop_triangles.foreach_get('vertices', tri); me.loop_triangles.foreach_get('loops', loop); tri, loop = tri.reshape(-1, 3), loop.reshape(-1, 3)
uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
image = {k: next(i for i in bpy.data.images if i.name.startswith(k)) for k in ('Color', 'Normal', 'ORM')}; size = image['Color'].size[0]; pic = {}
for k, i in image.items(): a = np.empty(size * size * 4, np.float32); i.pixels.foreach_get(a); pic[k] = a.reshape(size, size, 4)


def texels(faces, grow=1.5):
    """The texels under these triangles, `grow` texels wider."""
    mask = np.zeros((size, size), bool)
    for q in uv[loop[faces]] * size:
        x0, y0 = np.maximum(np.floor(q.min(0) - grow).astype(int), 0); x1, y1 = np.minimum(np.ceil(q.max(0) + grow).astype(int) + 1, size)
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); e = np.roll(q, -1, 0) - q; turn = np.sign(e[0, 0] * e[1, 1] - e[0, 1] * e[1, 0]) or 1; inside = np.ones(gx.shape, bool)
        for k in range(3): inside &= turn * (e[k, 0] * (gy - q[k, 1]) - e[k, 1] * (gx - q[k, 0])) > -grow * max(np.hypot(*e[k]), 1e-6)
        mask[y0:y1, x0:x1] |= inside
    return mask


mid = np.clip((uv[loop].mean(1) * size).astype(int), 0, size - 1); metal = pic['ORM'][mid[:, 1], mid[:, 0], 2]; vm, vc = np.zeros(n), np.zeros(n)
for k in range(3): np.add.at(vm, tri[:, k], metal); np.add.at(vc, tri[:, k], 1)
vm /= np.maximum(vc, 1)

# --- spikes: what stands out of a smooth surface laid through each plate ---------------------------------------------------
def powers(q): x, y, z = q.T; return np.stack([x ** i * y ** j * z ** k for i in range(5) for j in range(5) for k in range(2) if i + j + k <= 5], 1)


horns = {1: [], -1: []}; flat = np.zeros(n, bool); moved = p.copy()
for s in (1, -1):
    C = np.array([-.03, s * .17, .14]); v = p - C; r = np.linalg.norm(v, axis=1); q = v / r[:, None]; i = np.flatnonzero((p[:, 1] * s > .097) & (p[:, 1] * s < .285) & (p[:, 2] > .215) & (p[:, 2] < .40) & (vm > .4))
    F = powers(q[i] * [1, s, 1]); w = np.ones(len(i))
    for _ in range(40):
        c = np.linalg.solve(F.T @ (F * w[:, None]) + 1e-6 * np.eye(F.shape[1]), F.T @ (r[i] * w)); h = r[i] - F @ c; w = np.where(h > .003, (.003 / np.maximum(h, 1e-6)) ** 2, 1) * np.where(h < -.012, .05, 1)
    H = np.full(n, -1.); H[i] = h; R = np.zeros(n); R[i] = F @ c; parent = np.arange(n)
    def root(a):
        while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for t in tri[(H > .0075)[tri].all(1)]:
        a = root(t[0])
        for b in t[1:]: parent[root(b)] = a
    parts = defaultdict(list)
    for j in np.flatnonzero(H > .0075): parts[root(j)].append(j)
    for k in parts.values():
        k = np.array(k)
        if len(k) < 40 or H[k].max() < .0165 or p[k, 2].mean() < .27: continue
        low = k[H[k] < .0115]; b = p[low].mean(0); way = (b - C) / np.linalg.norm(b - C); foot = C + way * (np.linalg.norm(b - C) - .0095); tip = p[k[H[k] > H[k].max() - .0025]].mean(0); wide = max(np.linalg.norm(p[low] - b, axis=1).mean() * 1.2, .0072)
        horns[s].append(dict(foot=foot, way=way, tip=tip, r=min(wide, .0112), tall=np.linalg.norm(tip - foot))); near = i[(np.linalg.norm(p[i] - foot, axis=1) < .055) & (np.linalg.norm(np.cross(p[i] - foot, way), axis=1) < wide + .030)]
        stands = near[(H[near] > .0022) & (np.linalg.norm(np.cross(p[near] - foot, (tip - foot) / np.linalg.norm(tip - foot)), axis=1) < wide * 1.75)]; flat[stands] = True; moved[stands] = C + q[stands] * R[stands][:, None]
for a in horns[-1]:                                              # a melted one is as high as its twin on the other shoulder
    for b in horns[1]:
        if np.linalg.norm(a['foot'] * [1, -1, 1] - b['foot']) < .017:
            k = max(a['tall'], b['tall']); print('twins', a['foot'].round(3), round(a['tall'], 3), round(b['tall'], 3))
            for x in (a, b): x['tip'] = x['foot'] + (x['tip'] - x['foot']) * k / x['tall']; x['tall'] = k
# two melted lumps on the back edge of each plate, over the strap: taken off, no horn there
colour = pic['Color'][mid[:, 1], mid[:, 0], :3]; centre = p[tri].mean(1); orange = (colour[:, 0] > .45) & (colour[:, 2] > colour[:, 0] * .30) & (colour[:, 2] < colour[:, 0] * .62) & (colour[:, 1] < colour[:, 0] * .80)
links = np.unique(np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1), axis=0)


def grow(sel, rings):
    for _ in range(rings): sel = sel.copy(); sel[tri[sel[tri].any(1)]] = True
    return sel


def close_over(sel, q, turns=1500):
    """The points of `sel` laid as a skin stretched over the hole they leave."""
    i = np.flatnonzero(sel); at = np.full(n, -1); at[i] = np.arange(len(i)); e = links[sel[links].any(1)]; q = q.copy(); a, b = np.concatenate([e, e[:, ::-1]]).T; keep = sel[a]; a, b = at[a[keep]], b[keep]; count = np.bincount(a, minlength=len(i))[:, None]
    for _ in range(turns): q[i] = np.stack([np.bincount(a, q[b, k], len(i)) for k in range(3)], 1) / count
    return q


BACK = lambda q: (q[:, 0] < -.088) & (abs(q[:, 1]) > .055) & (abs(q[:, 1]) < .118) & (q[:, 2] > .237) & (q[:, 2] < .300)
lump = np.zeros(n, bool); lump[tri[orange & (metal > .45) & (colour[:, 0] > .52) & BACK(centre)]] = True; leather = np.zeros(n, bool); leather[tri[(metal < .30) & BACK(centre)]] = True
lump = grow(lump, 3) & ~leather; moved = close_over(lump, moved); flat |= lump; print('lumps', int(lump.sum()))
for s in (1, -1): horns[s] = [h for h in horns[s] if not BACK(h['foot'][None])[0]]
feet = np.zeros(n, bool)
for h in horns[1] + horns[-1]:                                   # and the torn rims round the feet of the others
    d = p - h['foot']; feet |= (np.linalg.norm(np.cross(d, h['way']), axis=1) < h['r'] * 1.75) & (d @ h['way'] > -.004) & (vm > .4) & (abs(p[:, 1]) > .097)
moved = close_over(feet, moved); flat |= feet


# the thorn and the lump on the back edge of each plate: nothing there may stand out farther than the clean plate a finger's breadth beside it
strap = np.zeros(n, bool); strap[tri[(metal < .30) & ~orange & (colour[:, 0] < colour[:, 2] * 1.75)]] = True; golden_ = ~strap  # the lump by the buckle is no metal, but neither leather
for s in (1, -1):
    y = moved[:, 1] * s; d = moved[:, [0, 2]] - (-.03, .14); far, a = np.hypot(*d.T), np.arctan2(d[:, 1], -d[:, 0])
    i = np.flatnonzero((y > EDGE[1]) & (y < EDGE[2]) & (a > .72) & (a < 1.55) & (vm > .4) & (far > .125) & (far < .20)); at = np.linspace(.76, 1.5, 19)
    clean = np.array([np.percentile(far[i[abs(a[i] - t) < .05]], 70) for t in at]); line = np.polyfit(at, clean, 3); top = np.polyval(line, np.clip(a, .76, 1.5)) + .001 - .008 * np.clip((.112 - y) / .024, 0, 1)  # the rim rolls in
    k = golden_ & (y > EDGE[0]) & (y < EDGE[1]) & (a > .76) & (a < 1.5) & (far > top) & (far < .205); out_ = (far - top)[k].max(); w = (top / np.maximum(far, 1e-6))[k][:, None]; moved[np.ix_(k, [0, 2])] = (-.03, .14) + d[k] * w
    soft = grow(k, 1) & golden_
    for _ in range(12): moved = np.where(soft[:, None], close_over(soft, moved, 1), moved)
    flat |= k; print('back edge pressed', int(k.sum()), 'stood out', out_.round(4), 'profile', clean.round(3))

# a sixth finger on the side of the little one of each hand: drawn in until the edge of the palm is closed over it
for s, lower in ((1, 0), (-1, .0024)):
    a, b = p[:, 1] * s, p[:, 0] - lower                          # along the arm; to the back, smaller is farther out
    finger = (a > .4285) & (a < .50) & (b < -.0690 + (a - .4310) * .906) & (b < -.0593 - (a - .4417) * .174)
    finger = grow(finger, 5); moved[finger, 1] = s * np.minimum(a[finger], .438); moved[finger, 0] = np.maximum(moved[finger, 0], -.068); moved = close_over(finger, moved, 5000); print('sixth finger', int(finger.sum()), 'points')
print('horns', len(horns[1]), len(horns[-1]), 'flattened points', int(flat.sum()))
me.vertices.foreach_set('co', moved.ravel()); p = moved
gold = flat[tri].any(1) & ((metal > .45) | orange); mask = texels(np.flatnonzero(gold), 2.5); ring = np.zeros(n, bool); ring[tri[gold]] = True
plate = (abs(p[tri].mean(1)[:, 1]) > .11) & (p[tri].mean(1)[:, 2] > .24) & (metal > .75) & ~gold; c = np.median(pic['Color'][mid[plate, 1], mid[plate, 0], :3], 0); grain = np.random.default_rng(4).normal(size=(size // 8, size // 8)).repeat(8, 0).repeat(8, 1)
pic['Color'][mask, :3] = np.clip(c * (1 + .05 * grain[mask][:, None]), 0, 1); pic['ORM'][mask, 1:3] = np.median(pic['ORM'][mid[plate, 1], mid[plate, 0], 1:3], 0); pic['Normal'][mask, :3] = (.5, .5, 1)


def around(a, r):
    """The mean of a picture in a square of 2r+1 texels."""
    t = np.pad(a.astype(np.float64), r + 1, mode='edge').cumsum(0).cumsum(1); k = 2 * r + 1; return ((t[k:, k:] - t[:-k, k:] - t[k:, :-k] + t[:-k, :-k]) / k ** 2)[:size, :size]


rgb = pic['Color'][..., :3]; golden = (rgb[..., 0] > .45) & (rgb[..., 0] > rgb[..., 2] * 1.7) & (pic['ORM'][..., 2] > .7); rgb0 = np.median(rgb[golden], 0); near = np.clip((around(golden, 12) - .35) / .25, 0, 1)
level = rgb.max(2); lift = (near * np.clip((.55 - level) / .25, 0, 1) * .8)[..., None]; pic['Color'][..., :3] = rgb * (1 - lift) + rgb0 * .72 * lift                    # black holes in the gold become dull gold
pic['ORM'][..., 2] = np.maximum(pic['ORM'][..., 2], lift[..., 0] * 1.1); pic['ORM'][..., 1] = pic['ORM'][..., 1] * (1 - lift[..., 0]) + .5 * lift[..., 0]; print('gold lifted on', round((lift > .3).mean(), 3))
deep = pic['ORM'][..., 2] > .6; a = pic['Normal'][..., :3] * 2 - 1; a[deep, :2] *= .5; a /= np.linalg.norm(a, axis=2, keepdims=True); pic['Normal'][..., :3] = a * .5 + .5

# --- a free corner of the picture for the horns ----------------------------------------------------------------------------
used = np.zeros((size, size), bool); corner = uv[loop]
for i in range(9):                                               # the triangles are small: points over each, grown by four texels, cover it
    for j in range(9 - i): q = np.clip(((corner[:, 0] * i + corner[:, 1] * j + corner[:, 2] * (8 - i - j)) / 8 * size).astype(int), 0, size - 1); used[q[:, 1], q[:, 0]] = True
for _ in range(4): used[1:] |= used[:-1].copy(); used[:-1] |= used[1:].copy(); used[:, 1:] |= used[:, :-1].copy(); used[:, :-1] |= used[:, 1:].copy()
total = np.pad(used.astype(int).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
for B in (96, 64, 48, 32):
    empty = total[B:, B:] - total[:-B, B:] - total[B:, :-B] + total[:-B, :-B]; y, x = np.unravel_index(empty.argmin(), empty.shape)
    if empty.min() == 0: break
print('free corner', x, y, 'side', B, 'picture', size, 'used', round(used.mean(), 2))
assert empty.min() == 0, 'no free corner'
t = np.linspace(0, 1, B)[:, None, None]; g = np.random.default_rng(2).normal(size=(B, B // 4)).repeat(4, 1)[..., None]
horn = np.where(t < .3, np.array([.34, .20, .13]) * (1 - t / .3) + np.array([.56, .36, .23]) * t / .3, np.array([.56, .36, .23]) * (1 - (t - .3) / .7) + np.array([.74, .54, .37]) * (t - .3) / .7) * (1 + .05 * g)
pic['Color'][y:y + B, x:x + B, :3] = np.clip(horn, 0, 1); pic['ORM'][y:y + B, x:x + B, :3] = (1, .62, 0); pic['Normal'][y:y + B, x:x + B, :3] = (.5, .5, 1)

# --- eyes ------------------------------------------------------------------------------------------------------------------
centre = p[tri].mean(1); front = centre[:, 0] > .02
def round_eye(side, r): return np.flatnonzero(front & (np.hypot(centre[:, 1] - side * EYE[0], (centre[:, 2] - EYE[1]) * 1.25) < r))
ball = round_eye(1, .0065); mask = texels(ball); c = pic['Color'][mask][:, :3]; warm = np.clip((c[:, 0] / np.maximum(c[:, 1], .01) - 1.18) / .25, 0, 1)[:, None]; bright = c.max(1, keepdims=True)
pic['Color'][mask, :3] = c * (1 - warm) + warm * np.clip(bright * 1.1, .25, .9) * np.array([.86, .47, .10])
oval = lambda q, side: np.hypot((q[:, 1] - side * PIECE[0]) / REACH[0], (q[:, 2] - PIECE[1]) / REACH[1])
gone, copy = np.flatnonzero(front & (oval(centre, -1) < .80)), np.flatnonzero(front & (oval(centre, 1) < 1.07))
# what lies around the piece takes its colour at the rim and goes back to its own farther out: his right cheek was much redder
turn = lambda q, side: np.arctan2((q[:, 2] - PIECE[1]) / REACH[1], (side * q[:, 1] - PIECE[0]) / REACH[0]); shade = pic['Color'][mid[:, 1], mid[:, 0], :3]; BIN = 36; step = np.zeros((BIN, 3))
def rim(side):
    i = np.flatnonzero(front & (abs(oval(centre, side) - 1.04) < .10)); a = turn(centre[i], side); at = (np.arange(BIN) + .5) / BIN * 2 * np.pi - np.pi; w = np.exp(-(np.angle(np.exp(1j * (at[:, None] - a))) / .22) ** 2) + 1e-9; return w @ shade[i] / w.sum(1, keepdims=True)
step = rim(1) - rim(-1); print('largest step of colour at the rim', abs(step).max().round(3)); before = pic['Color'][..., :3].copy()
for f in np.flatnonzero(front & (oval(centre, -1) > .75) & (oval(centre, -1) < 1.9)):
    q = uv[loop[f]] * size; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 2, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 3, size); gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
    d = np.linalg.det(np.c_[q, np.ones(3)])
    if abs(d) < 1e-6: continue
    w = np.stack([gx, gy, np.ones(gx.shape)], -1) @ np.linalg.inv(np.c_[q, np.ones(3)]); inside = (w > -.35).all(-1); at3 = np.clip(w[inside], 0, 1) @ p[tri[f]]; o3 = oval(at3, -1); fade = np.clip((1.85 - o3) / .85, 0, 1); fade = fade * fade * (3 - 2 * fade)
    t = (turn(at3, -1) + np.pi) / (2 * np.pi) * BIN - .5; i = np.floor(t).astype(int); add = step[i % BIN] * (1 - (t - i))[:, None] + step[(i + 1) % BIN] * (t - i)[:, None]; r, c = np.nonzero(inside); old = before[y0 + r, x0 + c]
    skin = np.clip((old.max(1) - .20) / .10, 0, 1); pic['Color'][y0 + r, x0 + c, :3] = np.clip(old + add * (fade * skin)[:, None], 0, 1)
for k, i in image.items(): i.pixels.foreach_set(pic[k].ravel()); i.update(); i.pack()
was = BVHTree.FromPolygons([Vector(v) for v in p], [tuple(t) for t in tri[front]])


def mesh(name, verts, faces, uvs):
    x = bpy.data.meshes.new(name); x.from_pydata([tuple(v) for v in verts], [], faces); x.uv_layers.new(name=me.uv_layers.active.name).data.foreach_set('uv', np.array(uvs, float).ravel()); x.materials.append(me.materials[0]); x.shade_smooth(); x.update()
    y = bpy.data.objects.new(name, x); bpy.context.scene.collection.objects.link(y); return y


ids, at = np.unique(tri[copy][:, ::-1], return_inverse=True); q = p[ids] * [1, -1, 1]; keep = np.clip((1.0 - oval(q, -1)) / .35, 0, 1); keep = keep * keep * (3 - 2 * keep)
for v, k in zip(q, keep):                                        # its rim lies on the face that was there
    hit = was.ray_cast((1, v[1], v[2]), (-1, 0, 0))[0]
    if hit and abs(hit.x - v[0]) < .008: v[0] = v[0] * k + (hit.x + .0001) * (1 - k)
patch = mesh('eye', q, at.reshape(-1, 3).tolist(), uv[loop[copy][:, ::-1]].reshape(-1, 2))
# the studs of the wrist bands: flat in the shape make_light.py reduces, which gets them from the picture
knob = np.zeros(n, bool); knob[tri[orange & (abs(centre[:, 1]) > .33) & (abs(centre[:, 1]) < .42)]] = True;
sunk = p.copy(); knobs = grow(knob, 3)


def sleeve(s):
    """A smooth sleeve through what of the band has no stud; the studs are laid on it."""
    y = p[:, 1] * s; ys = y[knob & (p[:, 1] * s > 0)]; lo, hi = ys.min() - .006, ys.max() + .006; i = np.flatnonzero((y > lo) & (y < hi) & (abs(p[:, 0]) < .12)); line = np.array([np.polyfit(y[i], p[i, k], 1) for k in (0, 2)]); at = np.stack([np.polyval(line[k], y[i]) for k in (0, 1)], 1); d = p[i][:, [0, 2]] - at
    r, t = np.hypot(*d.T), np.arctan2(d[:, 1], d[:, 0]); v = (y[i] - lo) / (hi - lo) * 2 - 1; F = np.stack([g * v ** j for j in range(4) for g in [np.ones(len(t))] + [h(t * o) for o in (1, 2, 3, 4) for h in (np.cos, np.sin)]], 1); free = ~knobs[i] & (np.array([np.bincount(tri.ravel(), minlength=n)[i] > 0])[0]); w = free * 1.
    for _ in range(20): c = np.linalg.lstsq(F * w[:, None], r * w, rcond=None)[0]; w = free * np.where(abs(r - F @ c) > .002, .1, 1)
    out_ = knobs[i] & (r > F @ c); k = i[out_]; sunk[k, 0] = at[out_, 0] + np.cos(t[out_]) * (F @ c)[out_]; sunk[k, 2] = at[out_, 1] + np.sin(t[out_]) * (F @ c)[out_]; print('studs laid flat', len(k), 'points, sleeve of', (F @ c).min().round(3), 'to', (F @ c).max().round(3))


sleeve(1); sleeve(-1)
import bmesh
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
for i in np.flatnonzero((oval(p, -1) < 1) & (p[:, 0] > .02)): bm.verts[i].co.x -= .0008 * min(1, (1 - oval(p[i:i + 1], -1)[0]) / .08)  # what was there stays under the rim and closes its gaps
bm.faces.ensure_lookup_table(); poly = np.empty(m, int); me.loop_triangles.foreach_get('polygon_index', poly); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in set(poly[gone].tolist())], context='FACES'); bm.to_mesh(me); bm.free()


def horn_mesh(name, sides, rings):
    verts, faces, uvs = [], [], []; place = lambda a, t: ((x + 3 + (B - 6) * a) / size, (y + 3 + (B - 6) * t) / size)
    for h in horns[1] + horns[-1]:
        foot, tip = Vector(h['foot']) - Vector(h['way']) * .004, Vector(h['tip']); bend = Vector(h['foot']) + (Vector(h['way']) * .75 + (tip - foot).normalized() * .25) * h['tall'] * .5; steps = rings if h['tall'] > .028 or rings > 2 else 1; first = len(verts); side = Vector((0, 0, 1)).cross(Vector(h['way'])).normalized()
        for j in range(steps):
            t = j / steps * (1.1 if steps == 2 else 1); c = foot * (1 - t) ** 2 + bend * 2 * t * (1 - t) + tip * t * t; d = ((bend - foot) * (1 - t) + (tip - bend) * t).normalized(); a = d.cross(side).normalized(); b = a.cross(d); r = h['r'] * (1 - t) ** .75
            for i in range(sides): w = 2 * math.pi * i / sides; verts.append(c + (b * math.cos(w) + a * math.sin(w)) * r)
        verts.append(tip); top = len(verts) - 1
        for j in range(steps):
            for i in range(sides):
                k = (i + 1) % sides; u0, u1 = abs(2 * i / sides - 1), abs(2 * (i + 1) / sides - 1); t0, t1 = j / steps, (j + 1) / steps; q = [first + j * sides + i, first + j * sides + k]
                if j == steps - 1: faces.append((*q, top)); uvs += [place(u0, t0), place(u1, t0), place((u0 + u1) / 2, 1)]
                else: faces.append((*q, q[1] + sides, q[0] + sides)); uvs += [place(u0, t0), place(u1, t0), place(u1, t1), place(u0, t1)]
    a, b, c = (np.array(verts[i]) for i in faces[0][:3]); mid_ = np.mean([verts[i] for i in range(sides)], 0)
    if np.dot(np.cross(b - a, c - a), a - mid_) < 0:
        k = 0
        for i, f in enumerate(faces): uvs[k:k + len(f)] = uvs[k:k + len(f)][::-1]; k += len(f); faces[i] = f[::-1]
    return mesh(name, verts, faces, uvs)


def save(name, things):
    bpy.ops.object.select_all(action='DESELECT')
    for x in things: x.select_set(True)
    bpy.context.view_layer.objects.active = things[0]
    if len(things) > 1: bpy.ops.object.join()
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, name + '.glb'), use_selection=True, export_format='GLB', export_image_format='JPEG', export_jpeg_quality=95)


light, full = horn_mesh('horns_light', 5, 2), horn_mesh('horns', 16, 12); print('light horns', sum(len(f.vertices) - 2 for f in light.data.polygons), 'triangles')
save('horns-light', [light]); was = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', was); now = was.reshape(-1, 3).copy(); shift = {tuple(a.round(5)): b for a, b in zip(p[grow(knob, 3)], sunk[grow(knob, 3)])}
for i in np.flatnonzero(abs(now[:, 1]) > .32): now[i] = shift.get(tuple(now[i].round(5)), now[i])
o.data.vertices.foreach_set('co', now.ravel()); o.data.update(); shape = o.copy(); shape.data = o.data.copy(); bpy.context.scene.collection.objects.link(shape); o.data.vertices.foreach_set('co', was); o.data.update(); eye = patch.copy(); eye.data = patch.data.copy(); bpy.context.scene.collection.objects.link(eye)
save('body-shape', [shape, eye]); bpy.data.objects.remove(shape); save('body-mended', [o, patch, full])
