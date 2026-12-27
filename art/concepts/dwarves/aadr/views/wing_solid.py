"""The edges of the Dragon's wing, from a solid that wears its drawn upper side and underside (T500).

    blender -b -P wing_solid.py -- <wing front.png> <wing back.png> <out folder>

Both pictures are 2048 px after finish_views.py, the wing at the same place. Bones and knuckles were
measured on the front (0..1 of the wing's box); heights come from the approved strict front (VA02):
wrist highest, tip and rear points hanging. Writes left (seen from the tip), right (from the root) and
leading (the front edge from ahead), all at the scale of front.png.
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

front, back, out = map(Path, sys.argv[sys.argv.index("--") + 1:][:3])
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def load(path):
    im = bpy.data.images.load(str(path.resolve()))
    w, h = im.size
    return im, np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1, :, :3]


def spread(im, px, times=70):
    """Carry the colours of the wing outwards, so no white of the page lands on its edges."""
    a, ok = px.copy(), px.min(2) < .85
    for _ in range(3):
        ok[1:-1, 1:-1] &= ok[:-2, 1:-1] & ok[2:, 1:-1] & ok[1:-1, :-2] & ok[1:-1, 2:]
    for _ in range(times):
        for axis, step in ((0, 1), (0, -1), (1, 1), (1, -1)):
            new = np.roll(ok, step, axis) & ~ok
            a[new] = np.roll(a, step, axis)[new]
            ok |= new
    im.pixels = np.dstack([a, np.ones(ok.shape, np.float32)])[::-1].ravel()
    im.pack()


fim, fpx = load(front)
bim, bpx = load(back)
spread(fim, fpx)
spread(bim, bpx)
S = fpx.shape[0]
mask = fpx.min(2) < .9
rows, cols = np.flatnonzero(mask.sum(1) > 2), np.flatnonzero(mask.sum(0) > 2)
x0, y0, W = cols[0], rows[0], cols[-1] - cols[0]

# x, y (montage of 873 px width, its corner at 17, 153), height, bone radius
G = lambda *p: [((x - 17) / 873, (y - 153) / 873, z / 873, r / 873) for x, y, z, r in p]
BONES = {
    "arm": G((40, 335, -22, 21), (80, 322, -20, 23), (150, 280, -10, 17), (240, 230, 0, 15)),
    "hook": G((242, 226, 0, 14), (240, 195, 4, 11), (252, 168, 10, 7), (288, 155, 14, 1)),
    "f1": G((246, 226, 0, 13), (450, 264, -9, 10), (652, 304, -22, 12), (720, 365, -38, 10), (800, 455, -64, 7), (862, 535, -86, 5), (886, 584, -96, 1)),
    "f2": G((246, 230, 0, 11), (370, 305, -16, 9), (472, 377, -36, 11), (498, 450, -58, 9), (510, 560, -86, 7), (508, 645, -105, 4), (498, 689, -115, 1)),
    "f3": G((246, 230, 0, 11), (283, 315, -17, 9), (311, 398, -36, 11), (317, 480, -60, 9), (315, 590, -88, 7), (305, 675, -107, 4), (292, 714, -115, 1)),
    "f4": G((244, 230, 0, 11), (207, 320, -18, 9), (174, 400, -36, 11), (125, 455, -62, 9), (70, 515, -92, 6), (44, 550, -106, 4), (32, 578, -115, 1)),
}


def dense(p, n):
    p = np.array(p)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1))]
    at = np.linspace(0, t[-1], n)
    q = np.stack([np.interp(at, t, c) for c in p.T], 1)
    for _ in range(3):
        q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    return q


paths = {k: dense(p, 60) for k, p in BONES.items()}
known = np.concatenate([p[::4] for k, p in paths.items() if k != "hook"] + [G((25, 440, -50, 0), (55, 522, -75, 0))])
dist = np.linalg.norm(known[:, None, :2] - known[None, :, :2], axis=2)
weight = np.linalg.solve(dist + 1e-3 * np.eye(len(known)), known[:, 2] - known[:, 2].mean())


def height(x, y):
    d = np.linalg.norm(np.stack([x, y], -1)[..., None, :] - known[:, :2], axis=-1)
    return d @ weight + known[:, 2].mean()


def world(x, y, z):
    return (x - .5, -z, -y)


def uv(x, y, mirrored):
    u = (x0 + x * W) / S
    return (1 - u if mirrored else u, 1 - (y0 + y * W) / S)


def material(name, im):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = 1
    b.inputs["Specular IOR Level"].default_value = 0
    t = n.new("ShaderNodeTexImage")
    t.image = im
    l.new(t.outputs["Color"], b.inputs["Base Color"])
    return m


upper, under = material("upper", fim), material("under", bim)


def mesh(name, verts, faces, uvs, mats, which):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    layer = me.uv_layers.new()
    for m in mats:
        me.materials.append(m)
    for p, k in zip(me.polygons, which):
        p.material_index, p.use_smooth = k, True
        for i in p.loop_indices:
            layer.data[i].uv = uvs[k][me.loops[i].vertex_index]
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)


# Skin: two layers inside the outline of the picture.
N = 700
H = (rows[-1] - rows[0]) / W
xs, ys = np.meshgrid(np.linspace(0, 1, N), np.linspace(0, H, round(N * H)))
inside = mask[np.clip((y0 + ys * W).astype(int), 0, S - 1), np.clip((x0 + xs * W).astype(int), 0, S - 1)]
inside &= ~((ys < .085) & (xs > .235) & (xs < .33)) & ~((ys < .07))     # the hook is a bone only
zs = height(xs, ys)
idx = np.arange(xs.size).reshape(xs.shape)
quad = inside[:-1, :-1] & inside[1:, :-1] & inside[:-1, 1:] & inside[1:, 1:]
cells = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1)[quad]
flat = list(zip(xs.ravel(), ys.ravel()))
for name, dz, k in (("skin-upper", .0015, 0), ("skin-under", -.0015, 1)):
    v = [world(x, y, z + dz) for (x, y), z in zip(flat, zs.ravel())]
    mesh(name, v, cells.tolist(), {k: [uv(x, y, k == 1) for x, y in flat]}, [upper, under], [k] * len(cells))

for name, p in paths.items():
    vs, tex, faces, which, M = [], {0: [], 1: []}, [], [], 24
    for i, (x, y, z, r) in enumerate(p):
        d = p[min(i + 1, len(p) - 1), :2] - p[max(i - 1, 0), :2]
        side = np.array([-d[1], d[0]]) / np.linalg.norm(d)
        for q in np.linspace(0, 2 * np.pi, M, endpoint=False):
            a, b = x + side[0] * r * np.cos(q), y + side[1] * r * np.cos(q)
            vs.append(world(a, b, z + r * np.sin(q)))
            for k in (0, 1):       # colours from inside the rim of the bone, not from the white beside it
                tex[k].append(uv(x + side[0] * r * .5 * np.cos(q), y + side[1] * r * .5 * np.cos(q), k == 1))
    for i in range(len(p) - 1):
        for j in range(M):
            faces.append((i * M + j, i * M + (j + 1) % M, (i + 1) * M + (j + 1) % M, (i + 1) * M + j))
            which.append(int(j >= M / 2))
    for ring in (range(M), range((len(p) - 1) * M, len(p) * M)):
        faces.append(tuple(ring))
        which.append(0)
    mesh(name, vs, faces, tex, [upper, under], which)

light = bpy.data.worlds.new("w")
scene.world = light
light.use_nodes = True
next(n for n in light.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (1, 1, 1, 1)
scene.view_settings.view_transform = "Standard"
scene.render.engine = "CYCLES"
scene.cycles.samples = 12
scene.render.resolution_x = scene.render.resolution_y = 2048
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = "ORTHO"
cam.data.ortho_scale = S / W
mid = Vector((0, .05, -H / 2))
for name, toward, up in (("check-front", (0, -1, 0), (0, 0, 1)), ("left", (1, 0, 0), (0, 0, 1)),
                         ("right", (-1, 0, 0), (0, 0, 1)), ("leading", (0, 0, 1), (0, -1, 0))):
    n, u = Vector(toward), Vector(up)
    cam.matrix_world = Matrix.Translation(mid + n * 3) @ Matrix((u.cross(n), u, n)).transposed().to_4x4()
    scene.render.filepath = str(out / f"{name}.png")
    bpy.ops.render.render(write_still=True)
