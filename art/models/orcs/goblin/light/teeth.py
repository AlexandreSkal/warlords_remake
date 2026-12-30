"""Give the Goblin the row of small teeth between the tusks, which Tripo nearly lost (T669).

    blender -b --factory-startup --python-exit-code 1 -P teeth.py -- <in.glb> <out.glb> <sides of a tooth>

Runs on the high detail body and, after the bake, on the light one: a bake cannot hold teeth of a few millimetres. They stand on the lip of
the mesh they are given and take one ivory texel of the right tusk. Axes: front +X, his left +Y.
"""
import os, sys
import bmesh, bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../dwarves/dwarf-infantry/light'))
from bake import load_high

src, out, sides = sys.argv[sys.argv.index('--') + 1:]; sides = int(sides)
TEETH = (-.0225, .0098, .0030), (-.0150, .0068, .0023), (-.0085, .0058, .0020), (-.0020, .0052, .0019), (.0050, .0060, .0020), (.0125, .0066, .0023), (.0215, .0098, .0030)  # place, height, half width
o = load_high(src); me = o.data
img = next(x for x in me.materials[0].node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'].links[0].from_node.image; S = img.size[0]; px = np.empty(S * S * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(S, S, 4)
bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.active; tree = BVHTree.FromBMesh(bm); best = (0, None)
for f in bm.faces:
    c = f.calc_center_median()
    if not (c.x > .085 and -.058 < c.y < -.03 and .332 < c.z < .352): continue
    q = np.array([l[uv].uv for l in f.loops]); a, b = q[1] - q[0], q[2] - q[0]; m = q.mean(0); rgb = px[int(m[1] * S) % S, int(m[0] * S) % S, :3]; size = abs(a[0] * b[1] - a[1] * b[0])
    if rgb[0] > .85 and rgb[1] > .7 and size > best[0]: best = (size, m)
spot = best[1]; print('ivory', px[int(spot[1] * S), int(spot[0] * S), :3].round(2)); front = lambda y, z: tree.ray_cast(Vector((1, y, z)), Vector((-1, 0, 0)))[0].x
if sides < 6:  # the light mesh: rays that met the tusk left ivory specks on the lip behind it, and the tip of a tusk is one point
    done, tusk = 0, set(); white = lambda c: (c[..., 0] > .60) & (c[..., 0] > c[..., 1] * 1.04) & (c[..., 1] > .48)
    for f in bm.faces:
        if not any(v.co.x > .075 and .018 < abs(v.co.y) < .062 and .325 < v.co.z < .37 for v in f.verts): continue
        for t in ([f.loops[0], a, b] for a, b in zip(f.loops[1:], f.loops[2:])):
            q = np.array([l[uv].uv for l in t]) * S; p = np.array([l.vert.co for l in t]); e, g = q[1] - q[0], q[2] - q[0]; d = e[0] * g[1] - e[1] * g[0]
            if abs(d) < 1e-6: continue
            lo, hi = np.floor(q.min(0)).astype(int) - 2, np.ceil(q.max(0)).astype(int) + 3; x, y = [v.ravel() for v in np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))]; w = np.stack([x + .5, y + .5], 1) - q[0]
            u, v = (w[:, 0] * g[1] - w[:, 1] * g[0]) / d, (e[0] * w[:, 1] - e[1] * w[:, 0]) / d; m = 2 / np.sqrt(abs(d)); k = (u > -m) & (v > -m) & (u + v < 1 + m); x, y, at = x[k] % S, y[k] % S, p[0] + u[k, None] * (p[1] - p[0]) + v[k, None] * (p[2] - p[0])
            c = px[y, x, :3]; is_white = white(c)  # paint of the tusk
            if is_white.mean() > .5: tusk.update(f.verts); continue
            bad = is_white & (abs(at[:, 1]) > .022) & (abs(at[:, 1]) < .046) & (at[:, 2] > .3315) & (at[:, 2] < .356); good = ~is_white & (c[:, 1] > c[:, 0] * .92) & (c[:, 1] > .3)
            if bad.any() and good.any(): px[y[bad], x[bad], :3] = np.median(c[good], 0); done += int(bad.sum())
    img.pixels.foreach_set(px.ravel()); img.update(); img.pack(); print('specks', done)
    tips = []
    for way in (1, -1):
        near = [v for v in tusk if v.co.y * way > .03 and v.co.z < .37 and v.co.x > .08]; top = max(near, key=lambda v: v.co.z); few = [v for v in near if (v.co - top.co).length < .0065]
        at = sum((v.co for v in few), Vector()) / len(few); at.z = top.co.z + .001; tips.append((few, at))
    for few, at in tips: print('tip of', len(few)); bmesh.ops.pointmerge(bm, verts=few, merge_co=at)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
before = len(bm.faces)
for y, h, wide in TEETH:
    wide *= 1 if sides > 5 else 1.3
    lip = min(.3265, max(z for z in np.arange(.318, .331, .0005) if front(y, z) > max(front(y, zz) for zz in np.arange(.318, .331, .0005)) - .004)); x = max(front(y, lip - .001) - .0045, front(y, lip + h * .6) + .0008)
    base = [bm.verts.new((x + np.cos(a) * wide * .8, y + np.sin(a) * wide, lip - .003)) for a in np.arange(sides) * 2 * np.pi / sides]; tip = bm.verts.new((x + .0004, y, lip + h)); rows = [base]
    if sides > 5: rows.append([bm.verts.new((x + (v.co.x - x) * .7, y + (v.co.y - y) * .7, lip + h * .5)) for v in base])
    faces = [(r[i], r[(i + 1) % sides], t[(i + 1) % sides], t[i]) for r, t in zip(rows, rows[1:]) for i in range(sides)] + [(rows[-1][i], rows[-1][(i + 1) % sides], tip) for i in range(sides)]
    if sides > 5: faces.append(tuple(base[::-1]))
    for t in faces:
        f = bm.faces.new(t); f.smooth = True
        for l in f.loops: l[uv].uv = Vector(spot) + (l.vert.co.yz - Vector((y, lip))) * .02
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.to_mesh(me); print('TEETH', len(bm.faces) - before, 'triangles, all', len(bm.faces)); bm.free()
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True)
if '-light' in out: bpy.ops.wm.save_as_mainfile(filepath=out[:-4] + '.blend')
