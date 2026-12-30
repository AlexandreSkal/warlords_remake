"""Light wing of the Pegasus: a closed sheet with the outline of the feathers, its relief baked from the high model (T607).

blender -b --factory-startup --python-exit-code 1 -P make_wing.py -- <wing-high.glb> <out dir> [step in m of the model]
The feathers of the high wing are loose blades with gaps, which fall to pieces when they are reduced.
"""
import os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../dwarves/dwarf-infantry/light'))
from bake import _pixels, bake_from_high, export, load_high

src, out, *step = sys.argv[sys.argv.index('--') + 1:]; STEP = float(step[0]) if step else .0185; TEAM = np.array([0x3A, 0x54, 0x83]) / 255
high = load_high(src); p = np.array([v.co for v in high.data.vertices]); tree = BVHTree.FromPolygons([Vector(v) for v in p], [tuple(f.vertices) for f in high.data.polygons])
N = 700; lo, hi = p[:, :2].min(0) - .01, p[:, :2].max(0) + .01; cell = (hi - lo).max() / N; shape = np.ceil((hi - lo) / cell).astype(int); on = np.zeros(shape, bool); k = ((p[:, :2] - lo) / cell).astype(int); on[k[:, 0], k[:, 1]] = True
def grow(a, n):
    for _ in range(n): b = a.copy(); b[1:] |= a[:-1]; b[:-1] |= a[1:]; b[:, 1:] |= a[:, :-1]; b[:, :-1] |= a[:, 1:]; a = b
    return a
on = ~grow(~grow(on, 5), 5)                                      # gaps closed, tips of the feathers kept
# walk round the outline, then keep only the corners that matter
ring, start = [], tuple(np.argwhere(on)[0]); at, d = start, 0; WAYS = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]
while True:
    ring.append(at)
    for i in range(8):
        t = (d + 6 + i) % 8; q = (at[0] + WAYS[t][0], at[1] + WAYS[t][1])
        if on[q]: at, d = q, t; break
    if at == start and len(ring) > 5: break
ring = np.array(ring, float) * cell + lo + cell / 2
def simple(a, tol):
    if len(a) < 3: return a
    v = a[-1] - a[0]; e = abs(v[0] * (a[:, 1] - a[0, 1]) - v[1] * (a[:, 0] - a[0, 0])) / max(np.hypot(*v), 1e-9); i = int(e.argmax()); return np.array([a[0], a[-1]]) if e[i] < tol else np.concatenate([simple(a[:i + 1], tol)[:-1], simple(a[i:], tol)])
half = int(np.hypot(*(ring - ring[0]).T).argmax()); edge = np.concatenate([simple(ring[:half + 1], .0032)[:-1], simple(np.concatenate([ring[half:], ring[:1]]), .0032)[:-1]]); print('outline', len(ring), '->', len(edge))
gx, gy = np.meshgrid(np.arange(lo[0], hi[0], STEP), np.arange(lo[1], hi[1], STEP * 1.35), indexing='ij'); grid = np.stack([gx + (np.arange(gx.shape[1]) % 2) * STEP / 2, gy], -1).reshape(-1, 2)
deep = ~grow(~on, int(STEP * .55 / cell)); k = ((grid - lo) / cell).astype(int); ok = (k < shape).all(1) & (k >= 0).all(1); grid = grid[ok][deep[tuple(k[ok].T)]]
n = len(edge); flat, _, tris, *_ = delaunay_2d_cdt([Vector(v) for v in (*edge, *grid)], [(i, (i + 1) % n) for i in range(n)], [list(range(n))], 1, 1e-6); flat = np.array(flat); assert len(flat) == n + len(grid)
def surface(q, up):
    """Height of the feathers round this place, the middle of what several rays hit."""
    z = [h[0].z for a in np.linspace(0, 6.28, 7)[:-1] for r in (.2, .5) if (h := tree.ray_cast(Vector((q[0] + r * STEP * np.cos(a), q[1] + r * STEP * np.sin(a), up)), Vector((0, 0, -up))))[0]]; return float(np.median(z)) if z else None
top, low = [surface(q, 1) for q in flat], [surface(q, -1) for q in flat]; V, back = [], {}
for i, q in enumerate(flat):
    a, b = top[i], low[i]
    if a is None: j = min((j for j in range(len(flat)) if top[j] is not None), key=lambda j: np.hypot(*(flat[j] - q))); a, b = top[j], low[j]
    V.append((*q, (a + b) / 2 if i < n and q[1] > .004 else a))
for i, q in enumerate(flat):
    if i < n: back[i] = i
    else: back[i] = len(V); V.append((*q, low[i]))
F = [tuple(t) for t in tris] + [tuple(back[i] for i in t[::-1]) for t in tris]
me = bpy.data.meshes.new('wing_light'); me.from_pydata(V, [], F); o = bpy.data.objects.new('wing_light', me); bpy.context.scene.collection.objects.link(o); me.validate()
size = (hi - lo).max(); uv = me.uv_layers.new(name='UVMap').data; w = (hi - lo)[0] / size
for f in me.polygons:
    s = 0 if f.index < len(tris) else 1
    for l, v in zip(f.loop_indices, f.vertices): c = (np.array(V[v][:2]) - lo) / size; uv[l].uv = ((c[0] if s == 0 else 2 * w - c[0] + .02) * .97 + .01, c[1] * .97 + .01)
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth()
if me.polygons[0].normal.z < 0: me.flip_normals()
bake_from_high(high, o, out, 2048, .012, .030, angle=80)
img = next(i for i in bpy.data.images if i.name.endswith('_color')); a = _pixels(img); c = a[..., :3].copy(); blue = np.clip((c[..., 2] - np.maximum(c[..., 0], c[..., 1]) * 1.25) / .06, 0, 1); sure = blue > .9; grey = c @ np.array([.3, .59, .11], np.float32)
if sure.sum() > 1000: a[..., :3] = np.clip(c + (TEAM * np.clip(grey / grey[sure].mean(), .5, 1.5)[..., None] - c) * blue[..., None], 0, 1); img.pixels.foreach_set(a.ravel()); img.update(); img.pack()
export(o, high, out, 'wing-light'); print('WING', len(me.polygons), 'triangles')
