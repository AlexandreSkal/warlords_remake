"""The Firebat's body and wing as painted solids, and their views (T521).

    blender -b -P build_firebat.py -- <painted folder> <out folder> [body|wing|both]

Input from paint_parts.py. Animal: muzzle to -Y, up Z, its left side +X. Unit: a pixel of the sheet.
Views as Tripo wants them: left = the animal's own left. Of the wing (its right one; the other is the mirror)
front = upper side, back = underside, left = from the tip, right = from the root, leading = from ahead.
"""
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

src, out, what = (sys.argv[sys.argv.index("--") + 1:] + ["both"])[:3]
src, out = Path(src).resolve(), Path(out).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
LEN, SIZE, FILL = 727.0, 2048, .90


def material(name, picture=None, colour=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = 1
    b.inputs["Specular IOR Level"].default_value = 0
    if picture:
        tex = n.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(src / picture))
        tex.interpolation, tex.extension = "Cubic", "EXTEND"
        l.new(tex.outputs["Color"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = colour
    return m


def mesh(name, verts, faces, uvs, mats, which=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    for m in mats:
        me.materials.append(m)
    if uvs is not None:
        layer = me.uv_layers.new()
        loops = np.empty(len(me.loops), int)
        me.loops.foreach_get("vertex_index", loops)
        layer.data.foreach_set("uv", np.asarray(uvs, np.float32)[loops].ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if which is not None:
        me.polygons.foreach_set("material_index", which)
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    return ob


def grid(rows, cols):
    i = np.arange(rows * cols).reshape(rows, cols)
    return np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4).tolist()


def ball(name, at, r, mat, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=at)
    ob = bpy.context.object
    ob.name, ob.scale = name, scale
    ob.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return ob


def make_body():
    d = np.load(src / "body.npz")
    v, uv = d["verts"], d["uv"].copy()
    uv[..., 1] = 1 - uv[..., 1]
    obs = [mesh("body", v.reshape(-1, 3), grid(*v.shape[:2]), uv.reshape(-1, 2), [material("fur", "body.png")])]
    inner, outer = material("ear", "ear.png"), material("ear-back", "ear-back.png")
    black, shine = material("eye", colour=(.006, .005, .005, 1)), material("shine", colour=(.55, .55, .58, 1))
    lids = material("lid", colour=(.13, .012, .010, 1))
    # The ear: a leaf from the skull to the tip, hollow towards the front and outwards.
    s, u = np.meshgrid(np.linspace(0, 1, 70), np.linspace(-1, 1, 41), indexing="ij")
    line = np.array([(48, 124, 157), (66, 119, 185), (92, 107, 222), (124, 92, 260), (152, 76, 295)], float)
    knots = np.linspace(0, 1, 5)
    C = np.stack([np.interp(s, knots, c) for c in line.T], -1)
    for _ in range(12):
        C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
    half = np.interp(s, [0, .1, .25, .4, .55, .75, .9, 1], [13, 24, 33, 34, 29, 17.5, 8, .6])
    for _ in range(4):
        half[1:-1] = (half[:-2] + 2 * half[1:-1] + half[2:]) / 4
    across = np.array((.70, .68, -.22))
    across /= np.linalg.norm(across)
    axis = line[-1] - line[0]
    hollow = np.cross(axis, across)
    hollow /= np.linalg.norm(hollow)
    hollow *= np.sign(hollow[1])                        # the bottom of the cup lies behind
    deep = .62 * half * (1 - np.abs(u) ** 2.2)
    leaf = C + across * (u * half)[..., None] + hollow * deep[..., None]
    shell = leaf + hollow * (3.2 * (1 - .75 * u ** 6) * np.minimum(1, (1 - s) * 6))[..., None] 
    for sign in (1, -1):
        flip = np.array((sign, 1, 1))
        tex = np.stack([s, (1 - u) / 2], -1).reshape(-1, 2)
        for name, part, mat in (("in", leaf, inner), ("out", shell, outer)):
            obs.append(mesh(f"ear-{name}{sign}", part.reshape(-1, 3) * flip, grid(*s.shape), tex, [mat]))
        for j in (0, -1):                               # closes the rim
            strip = np.stack([leaf[:, j], shell[:, j]], 1)
            obs.append(mesh(f"rim{j}{sign}", strip.reshape(-1, 3) * flip, grid(len(strip), 2), None, [material("rim", colour=(.01, .009, .009, 1))]))
        obs.append(ball(f"eye{sign}", (sign * 35.5, 52, 137), 8.2, black))
        # the brow: a lid that comes down towards the muzzle
        lid = ball(f"lid{sign}", (sign * 35.5, 52, 137), 9.3, lids)
        cut = bmesh.new()
        cut.from_mesh(lid.data)
        way = Vector((-sign * .42, -.30, .86)).normalized()
        bmesh.ops.bisect_plane(cut, geom=cut.verts[:] + cut.edges[:] + cut.faces[:], plane_co=way * 2.6, plane_no=way, clear_inner=True)
        cut.to_mesh(lid.data)
        cut.free()
        obs.append(lid)
        obs.append(ball(f"shine{sign}", (sign * 40.4, 45.2, 138.6), 1.2, shine))
    return obs


# The wing, in pixels of the crop 1080,350 of the sheet (points were read on it at twice the size): x, y, height, radius.
B = lambda *p: np.array([(x / 2, y / 2, z, r) for x, y, z, r in p], float)
BONES = {
    "arm": B((62, 220, 0, 16), (200, 207, 9, 17), (420, 187, 24, 16.5), (640, 170, 38, 16), (780, 160, 47, 18), (830, 165, 48, 19)),
    "hand": B((830, 165, 48, 19), (890, 163, 47, 17.5), (1060, 182, 40, 16.5), (1240, 212, 30, 16), (1345, 229, 23, 15), (1430, 245, 16, 12), (1560, 271, 8, 8.5), (1660, 291, 2, 6), (1712, 302, 0, 3.5)),
    "finger": B((828, 165, 48, 17), (828, 240, 30, 16), (831, 340, 2, 13), (833, 460, -36, 11), (834, 600, -82, 9), (832, 740, -122, 7), (831, 780, -133, 7), (831, 812, -141, 4)),
    "thumb": B((826, 150, 56, 16), (826, 118, 64, 16), (824, 92, 68, 15), (832, 66, 66, 10.5), (848, 48, 58, 7), (866, 37, 46, 4.5), (882, 34, 34, 1.5)),
}
CROP = (870, 430)


def dense(p, n):
    way = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1))]
    q = np.stack([np.interp(np.linspace(0, way[-1], n), way, c) for c in p.T], 1)
    for _ in range(4):
        q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    return q


def make_wing():
    paths = {k: dense(p, 70) for k, p in BONES.items()}
    known = np.concatenate([paths[k][::4] for k in ("arm", "hand", "finger")]
                           + [B((160, 440, -52, 0), (110, 340, -30, 0), (268, 590, -77, 0), (1288, 530, -43, 0), (440, 540, -62, 0), (640, 610, -88, 0), (1060, 540, -62, 0))])
    dist = np.linalg.norm(known[:, None, :2] - known[None, :, :2], axis=2)
    base = known[:, 2].mean()
    w = np.linalg.solve(dist + 2 * np.eye(len(known)), known[:, 2] - base)
    high = lambda x, y: np.linalg.norm(np.stack([x, y], -1)[..., None, :] - known[:, :2], axis=-1) @ w + base
    place = lambda x, y, z: np.stack([1024 - 1080 - x, y + 350 - 181, z + 149], -1)   # on the body, seen from above
    tex = lambda x, y: np.stack([x / CROP[0], 1 - y / CROP[1]], -1)
    im = bpy.data.images.load(str(src / "wing-mask.png"))
    W, H = im.size
    mask = np.array(im.pixels[:], np.float32).reshape(H, W, 4)[::-1, :, 0] > .5
    # The bones alone close these: thumb, bare tip and the end of the arm.
    N = 1740
    ys, xs = np.mgrid[0:CROP[1]:860j, 0:CROP[0]:1740j]
    inside = mask[np.clip((ys * H / CROP[1]).astype(int), 0, H - 1), np.clip((xs * W / CROP[0]).astype(int), 0, W - 1)]
    inside &= ~((ys < 66) & (xs > 385) & (xs < 450))
    line = np.interp(xs, *np.concatenate([paths["arm"], paths["hand"][1:]])[:, :2].T)
    inside &= (ys > line + 6) & (xs < 800)
    pts = np.stack([xs, ys], -1).reshape(-1, 2)
    quad = inside[:-1, :-1] & inside[1:, :-1] & inside[:-1, 1:] & inside[1:, 1:]
    i = np.arange(xs.size).reshape(xs.shape)
    cells = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1)[quad]
    used, cells = np.unique(cells, return_inverse=True)
    cells = cells.reshape(-1, 4)
    upper, under = material("upper", "wing.png"), material("under", "wing-under.png")
    p = pts[used]
    e = np.sort(np.concatenate([cells[:, [a, (a + 1) % 4]] for a in range(4)]), 1)
    e, count = np.unique(e, axis=0, return_counts=True)
    e = e[count == 1]
    for _ in range(14):                                 # the edge follows the drawing, not the grid
        total, near = np.zeros_like(p), np.zeros(len(p))
        for a, b in ((0, 1), (1, 0)):
            np.add.at(total, e[:, a], p[e[:, b]])
            np.add.at(near, e[:, a], 1)
        on = near == 2
        p[on] = p[on] / 2 + total[on] / 4
    z = high(p[:, 0], p[:, 1])
    obs = [mesh(n, place(p[:, 0], p[:, 1], z + dz), cells.tolist(), tex(p[:, 0], p[:, 1]), [m])
           for n, dz, m in (("skin-upper", 1.6, upper), ("skin-under", -1.6, under))]
    # The rim between the two faces, black as drawn.
    a, b = (place(p[e[:, k], 0], p[e[:, k], 1], z[e[:, k]]) for k in (0, 1))
    lift = np.array((0, 0, 1.6))
    m = len(e)
    obs.append(mesh("skin-rim", np.concatenate([a + lift, b + lift, b - lift, a - lift]), np.arange(4 * m).reshape(4, m).T.tolist(), None,
                    [material("rim", colour=(.01, .008, .008, 1))]))
    M = 32
    for name, q in paths.items():
        if name != "finger":                            # round closed ends
            cap = lambda end, nxt: np.array([np.r_[end[:3] + (end[:3] - nxt[:3]) / np.linalg.norm(end[:3] - nxt[:3]) * end[3] * np.sin(g) * .8, end[3] * np.cos(g)]
                                             for g in np.radians((88, 70, 50, 30, 15))])
            q = np.concatenate([cap(q[0], q[1]), q, cap(q[-1], q[-2])[::-1]])
        vs, uv, faces, which = [], [], [], []
        g = np.linspace(0, 2 * np.pi, M, endpoint=False)
        for k, (x, y, zz, r) in enumerate(q):
            along = q[min(k + 1, len(q) - 1), :3] - q[max(k - 1, 0), :3]
            sidew = np.cross(along, (0, 0, 1.0))
            sidew /= np.linalg.norm(sidew)
            lift = np.cross(sidew, along)
            lift /= np.linalg.norm(lift)
            lift *= np.sign(lift[2])
            c = np.array((x, y, zz)) + np.outer(np.cos(g), sidew) * r + np.outer(np.sin(g), lift) * r
            turn = np.cos(g) * .8 if name == "thumb" else (np.abs(1 - g / np.pi) * 2 - 1) * .7
            t = np.array((x, y))[None] + np.outer(turn, sidew[:2]) * r
            t[:, 0] = np.clip(t[:, 0], 33, None)
            vs.append(place(c[:, 0], c[:, 1], c[:, 2])), uv.append(tex(t[:, 0], t[:, 1]))
        for k in range(len(q) - 1):
            for j in range(M):
                faces.append((k * M + j, k * M + (j + 1) % M, (k + 1) * M + (j + 1) % M, (k + 1) * M + j))
                which.append(int(j >= M // 2 and name == "finger"))
        faces += [tuple(range(M)), tuple(range((len(q) - 1) * M, len(q) * M))]
        which += [0, 0]
        obs.append(mesh(name, np.concatenate(vs), faces, np.concatenate(uv), [upper, under], which))
    return obs


world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
next(n for n in world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (1.03, 1.03, 1.03, 1)
scene.view_settings.view_transform = "Standard"
scene.render.engine = "CYCLES"
scene.cycles.samples, scene.cycles.use_denoising = 24, False
scene.render.image_settings.color_mode = "RGB"
scene.render.resolution_x = scene.render.resolution_y = SIZE
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type, cam.data.clip_end = "ORTHO", 1e5


def shoot(path, toward, up, width, obs):
    """Centred on the figure; width: units across the picture."""
    n, u = Vector(toward), Vector(up)
    r = u.cross(n)
    pts = np.concatenate([np.array([ob.matrix_world @ v.co for v in ob.data.vertices]) for ob in obs])
    mid = sum((d * float(np.ptp(pts @ np.array(d)) / 2 + (pts @ np.array(d)).min()) for d in (n, u, r)), Vector())
    cam.data.ortho_scale = width
    cam.matrix_world = Matrix.Translation(mid + n * 5000) @ Matrix((r, u, n)).transposed().to_4x4()
    scene.render.filepath = str(out / path)
    bpy.ops.render.render(write_still=True)


SIDES = {"left": ((1, 0, 0), (0, 0, 1)), "right": ((-1, 0, 0), (0, 0, 1)), "front": ((0, -1, 0), (0, 0, 1)), "back": ((0, 1, 0), (0, 0, 1)),
         "top": ((0, 0, 1), (0, -1, 0)), "bottom": ((0, 0, -1), (0, -1, 0))}
EDGES = {"front": SIDES["top"], "back": SIDES["bottom"], "left": ((-1, 0, 0), (0, -1, 0)), "right": ((1, 0, 0), (0, -1, 0)), "leading": SIDES["front"]}
only = what.split(":")[1].split(",") if ":" in what else None
kind = what.split(":")[0]
if kind in ("body", "both"):
    body = make_body()
    bpy.context.view_layer.update()
    for name, (n, u) in SIDES.items():
        if only is None or name in only:
            shoot(f"body/{name}.png", n, u, LEN / FILL, body)
    for name in ("front", "back"):
        if only is None or name + "-large" in only:
            shoot(f"body/{name}-large.png", *SIDES[name], 304 / .88, body)
if kind in ("wing", "both"):
    wing = make_wing()
    bpy.context.view_layer.update()
    for ob in body if kind == "both" else ():
        ob.hide_render = True
    for name, (n, u) in EDGES.items():
        if only is None or name in only:
            shoot(f"wing/{name}.png", n, u, 836 / FILL, wing)
if kind == "both":
    for ob in body:
        ob.hide_render = False
    for ob in list(wing):
        twin = ob.copy()
        twin.matrix_world = Matrix.Scale(-1, 4, (1, 0, 0)) @ ob.matrix_world
        scene.collection.objects.link(twin)
        wing.append(twin)
    bpy.context.view_layer.update()
    for name in ("top", "front", "left"):
        shoot(f"with-wings-{name}.png", *SIDES[name], 1836 / .92, body + wing)
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "firebat-parts.blend"))
