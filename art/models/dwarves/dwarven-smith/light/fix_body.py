"""Close the holes Tripo left in the light body of the Dwarven Smith and even its shirt (T206).

blender -b -P fix_body.py -- <body-light.blend from prepare_body.py> <high body.glb> <out dir>
1. Every open rim is welded or filled; a patch wears the texture of the face beside it
   and faces the way the high model does.
2. The shirt gets the blue of the approved concept, back and front alike.
"""
import os, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light'))
from bake import _pixels, export, load_high

src, high_path, out = sys.argv[sys.argv.index('--') + 1:][:3]
SHIRT = np.array([0x40, 0x4a, 0x66]) / 255          # middle blue of concept/character v003
high = load_high(high_path); points = np.empty(len(high.data.vertices) * 3, np.float32); high.data.vertices.foreach_get('co', points); points = points.reshape(-1, 3)
points[:, 2] -= points[:, 2].min(); tree = BVHTree.FromPolygons([Vector(p) for p in points.tolist()], [tuple(p.vertices) for p in high.data.polygons])      # feet on the ground, like the light body
bpy.ops.wm.open_mainfile(filepath=src)
low = next(o for o in bpy.data.objects if o.type == 'MESH')
bm = bmesh.new(); bm.from_mesh(low.data); uv = bm.loops.layers.uv.active


def holes():
    """Open edges as paths of vertices, closed rings cut off (as in the Dwarf Infantry's repair_body.py)."""
    left = [e for e in bm.edges if len(e.link_faces) == 1]; res = []
    while left:
        deg = {}
        for e in left:
            for v in e.verts: deg[v] = deg.get(v, 0) + 1
        path = [next((v for v, n in deg.items() if n % 2), None) or left[0].verts[0]]
        while e := next((e for e in path[-1].link_edges if e in left), None):
            left.remove(e); w = e.other_vert(path[-1])
            if w in path: i = path.index(w); res.append(path[i:]); path = path[:i + 1]
            else: path.append(w)
        if len(path) > 2: res.append(path)
    return res


count = lambda: sum(len(e.link_faces) == 1 for e in bm.edges)
print('open edges', count())
for f in [f for f in bm.faces if f.calc_area() < 1e-9]: bm.faces.remove(f)
rim = [v for v in bm.verts if any(len(e.link_faces) == 1 for e in v.link_edges)]
bmesh.ops.remove_doubles(bm, verts=rim, dist=.005)                         # slits close by themselves
bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5)
new = []; area = 0
for turn in range(6):                                                         # closing one hole can leave a smaller one beside it
    before = len(new)
    for ring in holes():
        while len(ring) >= 3:                                              # shortest diagonal first
            k = min(range(len(ring)), key=lambda j: (ring[j - 1].co - ring[(j + 1) % len(ring)].co).length)
            tri = [ring[k - 1], ring[k], ring[(k + 1) % len(ring)]]; edges = [bm.edges.get(p) for p in (tri[:2], tri[1:], tri[::2])]
            full = turn < 3 and any(e and len(e.link_faces) > 1 for e in edges)
            if not bm.faces.get(tri) and not full and (tri[1].co - tri[0].co).cross(tri[2].co - tri[0].co).length > 2e-9:
                side, shared = next(((e.link_faces[0], e) for e in edges if e and e.link_faces), (None, None))
                f = bm.faces.new(tri); f.smooth = True
                if side:                                                   # wear the texture of the face next to it
                    c = sum((l[uv].uv for l in side.loops), Vector((0, 0))) / len(side.loops)
                    for l, s in zip(f.loops, side.loops): l[uv].uv = c + (s[uv].uv - c) * .6
                f.normal_update(); c = f.calc_center_median(); near = [n for p, n, i, d in tree.find_nearest_range(c, .012)]
                if near and f.normal.dot(sum(near, Vector())) < 0: f.normal_flip()
                new.append(f); area = max(area, f.calc_area())
            del ring[k]
    if len(new) == before and turn > 2: break
print('patches', len(new), 'largest', round(area * 1e4, 2), 'open edges left', count(), 'edges with three faces', sum(len(e.link_faces) > 2 for e in bm.edges))
for f in new:
    if f.calc_area() > 3e-5: print('PATCH', [round(x, 2) for x in f.calc_center_median()], round(f.calc_area() * 1e4, 2))

bsdf = next(n for n in low.data.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
img = bsdf.inputs['Base Color'].links[0].from_node.image
a = _pixels(img); n = a.shape[0]; where = np.full((n, n, 2), np.nan, np.float32)      # x and z of every texel
for f in bm.faces:
    q = [np.array(l[uv].uv) * n for l in f.loops]; p = [(l.vert.co.x, l.vert.co.z) for l in f.loops]
    for i in range(1, len(q) - 1):
        t = np.array([q[0], q[i], q[i + 1]]); x0, y0 = np.maximum(np.floor(t.min(0)).astype(int) - 2, 0); x1, y1 = np.minimum(np.ceil(t.max(0)).astype(int) + 3, n); m = np.vstack([t.T, [1, 1, 1]])
        if x1 <= x0 or y1 <= y0 or abs(np.linalg.det(m)) < 1e-6: continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        w = np.einsum('ij,jkl->ikl', np.linalg.inv(m), np.stack([gx, gy, np.ones(gx.shape)])); ok = (w > -.1).all(0)
        where[y0:y1, x0:x1][ok] = np.einsum('ikl,ij->klj', w, np.array([p[0], p[i], p[i + 1]]))[ok]
bm.to_mesh(low.data); bm.free()
r, g, b = a[..., 0], a[..., 1], a[..., 2]
top = np.nan_to_num(where[..., 1]) > .50                                   # the trousers are bluish too
blue = np.clip((b - np.maximum(r * 1.12, g * 1.03)) / .05, 0, 1) * top
sure = blue > .9; x = np.nan_to_num(where[..., 0]); back = np.clip(.5 - x / .08, 0, 1)
blue = np.maximum(blue, np.clip((b - r * .98) / .03, 0, 1) * top * (back > .9))       # grey stains Tripo left on the back
gain = [SHIRT / np.median(a[sure & k, :3], axis=0) for k in (back < .1, back > .9)]
print('shirt texels', int(sure.sum()), 'gain front', gain[0].round(2), 'back', gain[1].round(2))
k = gain[0] * (1 - back[..., None]) + gain[1] * back[..., None]
a[..., :3] = np.clip(a[..., :3] * (1 + (k - 1) * blue[..., None]), 0, 1)
img.pixels.foreach_set(a.ravel()); img.update(); img.pack()
none = bpy.data.objects.new('none', None); bpy.context.scene.collection.objects.link(none)
export(low, none, out, 'body-light')
