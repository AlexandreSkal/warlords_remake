"""Bake the high detail Citadel onto one picture (T183).

    blender -b -P bake.py -- <high.glb> <roof.png> <timber.png> <out dir> [size]

Writes citadel_color.png, citadel_normal.png and citadel_orm.png. The brickwork
hidden behind towers, porch and domes is copied from the back of the building:
it shows while the walls go up. The roof comes from its own picture, because no
drawing of the four sides shows it.
"""
import math, os, sys
import bpy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tripo_fit as shape
from tripo_fit import RECT

high_path, roof_png, timber_png, out, *rest = sys.argv[sys.argv.index("--") + 1:]
SIZE = int(rest[0]) if rest else 4096
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=high_path)
high = next(o for o in bpy.context.scene.objects if o.type == "MESH")
bpy.context.view_layer.objects.active = high; high.select_set(True)
if high.parent: bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
high.rotation_mode = "XYZ"
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
low_z = min(v.co.z for v in high.data.vertices)
high.rotation_euler.z = -math.pi / 2; high.scale = (14, 14, 14); high.location.z = -low_z * 14
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.samples = 1; s.cycles.device = "CPU"
hm = high.data.materials[0]; ht = hm.node_tree
hb = next(n for n in ht.nodes if n.type == "BSDF_PRINCIPLED"); hout = next(n for n in ht.nodes if n.type == "OUTPUT_MATERIAL")
em = ht.nodes.new("ShaderNodeEmission")
mat = bpy.data.materials.new("citadel"); mat.use_nodes = True


def pixels(img):
    a = np.empty(img.size[0] * img.size[1] * 4, np.float32); img.pixels.foreach_get(a); return a.reshape(img.size[1], img.size[0], 4)


groups = {}
def group(name, q, reach):
    groups[name] = (shape.to_object(q, name, bpy), reach)


walls = shape.Quads()
for part, n in (("body", 90), ("tower-1", 40), ("tower1", 40), ("porch", 40)):
    lo, hi = shape.ARC[part]
    for i in range(n):
        for j in range(8):
            shape.wall_quad(walls, part, lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n, shape.WALL_TOP[part] * j / 8, shape.WALL_TOP[part] * (j + 1) / 8)
group("walls", walls, .16)
tops = shape.Quads()
def join(q, o): q.co += o.co; q.no += o.no; q.uv += o.uv
for d in ("dome-1", "dome1", "domeporch", "domeroof"): join(tops, shape.dome(d))
for k in range(48): join(tops, shape.ring(k))
group("tops", tops, .14)
frames = shape.Quads()
for name in ("door", "window-1", "window1"):
    stones, fill = shape.opening(name); join(frames, fill)
    for _, q in stones:  # the front faces only: they carry the picture
        frames.co += q.co[:4]; frames.no += q.no[:4]; frames.uv += q.uv[:4]
group("frames", frames, .35)

result = {}
for kind in ("color", "normal", "rough", "metal"):
    img = bpy.data.images.new(kind, SIZE, SIZE, alpha=True); img.generated_color = (0, 0, 0, 0)
    img.colorspace_settings.name = "sRGB" if kind == "color" else "Non-Color"
    node = mat.node_tree.nodes.new("ShaderNodeTexImage"); node.image = img; mat.node_tree.nodes.active = node
    if kind == "normal": ht.links.new(hb.outputs[0], hout.inputs[0])
    else:
        sock = hb.inputs[{"color": "Base Color", "rough": "Roughness", "metal": "Metallic"}[kind]]
        for l in list(em.inputs[0].links): ht.links.remove(l)
        ht.links.new(sock.links[0].from_socket, em.inputs[0]); ht.links.new(em.outputs[0], hout.inputs[0])
    b = s.render.bake; b.use_selected_to_active = True; b.margin = 4; b.use_clear = False
    for name, (o, reach) in groups.items():
        o.data.materials.clear(); o.data.materials.append(mat)
        b.cage_extrusion = reach; b.max_ray_distance = reach * 4
        bpy.ops.object.select_all(action="DESELECT"); high.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.bake(type="NORMAL" if kind == "normal" else "EMIT")
    result[kind] = pixels(img); print("BAKED", kind, flush=True)

hit = result["color"][..., 3] > .5
color, nrm = result["color"][..., :3].copy(), result["normal"][..., :3].copy()
rough, metal = result["rough"][..., 0].copy(), result["metal"][..., 0].copy()
box = lambda r: tuple(int(round(x * SIZE)) for x in (r[0], r[1], r[0] + r[2], r[1] + r[3]))

# hidden or missing brickwork of the body: copy the same course from the back
x0, y0, x1, y1 = box(RECT["body"])
W, H = x1 - x0, y1 - y0
back = np.array([c for c in range(W) if abs(-180 + 360 * (c + .5) / W) > 128])
back = np.r_[back[back > W // 2], back[back <= W // 2]]  # one run across the seam
todo = np.zeros((H, W), bool)
for j in range(0, H, 4):
    h = 6.25 * (j + 2) / H
    for i in range(0, W, 4):
        a = -180 + 360 * (i + 2) / W; p = shape.wall("body", a, h)
        margin = .16 if h < 4.4 else .42
        todo[j:j + 4, i:i + 4] = any(shape.inside(t, p, margin + .2 * (t == "porch")) for t in ("tower-1", "tower1", "porch"))
miss = ~hit[y0:y1, x0:x1]
todo |= miss & (np.abs(-180 + 360 * (np.arange(W) + .5) / W) < 128)
jj, ii = np.nonzero(todo); src = back[ii % len(back)]
for a in (color, nrm, rough, metal): a[y0 + jj, x0 + ii] = a[y0 + jj, x0 + src]
hit[y0 + jj, x0 + ii] = hit[y0 + jj, x0 + src]


def paste(rect, img):
    x0, y0, x1, y1 = box(RECT[rect]); iy = np.linspace(0, img.shape[0] - 1, y1 - y0).astype(int); ix = np.linspace(0, img.shape[1] - 1, x1 - x0).astype(int)
    p = img[iy][:, ix, :3]; g = p.mean(2); k = max(1, SIZE // 1024)
    for _ in range(k): g = (g + np.roll(g, 1, 0) + np.roll(g, -1, 0) + np.roll(g, 1, 1) + np.roll(g, -1, 1)) / 5
    dx = (np.roll(g, -k, 1) - np.roll(g, k, 1)) * 2.2; dy = (np.roll(g, -k, 0) - np.roll(g, k, 0)) * 2.2
    n = np.stack([-dx, -dy, np.ones_like(g)], 2); n /= np.linalg.norm(n, axis=2, keepdims=True)
    color[y0:y1, x0:x1] = p; nrm[y0:y1, x0:x1] = n * .5 + .5; rough[y0:y1, x0:x1] = .88; metal[y0:y1, x0:x1] = 0; hit[y0:y1, x0:x1] = True


load = lambda f: pixels(bpy.data.images.load(f))
roof = load(roof_png)
# same mean colour as the bricks, a little darker: a flat roof gets more sun
brick = color[y0:y1, x0 + back].reshape(-1, 3).mean(0)
disc = np.hypot(*np.meshgrid(np.linspace(-1, 1, roof.shape[1]), np.linspace(-1, 1, roof.shape[0]))) < .95
roof[..., :3] = np.clip(roof[..., :3] * (.45 + .55 * brick * .9 / roof[disc][:, :3].mean(0)), 0, 1)
roof[..., :3] = .75 * roof[..., :3] + .25 * roof[..., :3].mean(2, keepdims=True) * (1.05, .95, .8)
paste("roof", roof); wood = load(timber_png); wood[..., :3] = np.clip(wood[..., :3] * (1.16, 1.0, .78), 0, 1); paste("timber", wood)
noise = np.random.default_rng(1).normal(0, .02, (128, 128, 1))
paste("mortar", np.clip(np.array((.60, .56, .49)) + noise, 0, 1)); 
paste("soil", np.clip(np.array((.25, .18, .12)) + noise * 1.5, 0, 1))
yy, xx = np.mgrid[0:128, 0:128]
paste("rope", np.clip(np.array((.46, .37, .24)) * (.8 + .25 * np.sin((xx + yy) * .4))[..., None] + noise, 0, 1))

# the side of a dome that stands in the wall is seen on the ground: mirror the free side
for name, axis, low in (("dome1", 1, True), ("dome-1", 1, False), ("domeporch", 0, False)):
    x0, y0, x1, y1 = box(RECT[name])
    for a in (color, nrm, rough, metal, hit):
        part = a[y0:y1, x0:x1]; n = part.shape[axis] // 2; flip = part[:, ::-1].copy() if axis else part[::-1].copy()
        if a is nrm: flip[..., 1 - axis] = 1 - flip[..., 1 - axis]
        where = (slice(None),) * axis + (slice(0, n) if low else slice(part.shape[axis] - n, None),); part[where] = flip[where]

# the top of the ring: the plain blue iron below its rivets
rx0, ry0, rx1, ry1 = box(RECT["ring"]); tx0, ty0, tx1, ty1 = box(RECT["rim"])
rows = ry0 + ((np.linspace(.12, .34, ty1 - ty0)) * (ry1 - ry0)).astype(int)
for a in (color, nrm, rough, metal): a[ty0:ty1] = a[rows]
hit[ty0:ty1] = True

# Tripo made the bricks too orange and the footing too pink: back to the approved concept
red = (color[..., 1] < .5 * color[..., 0]) & (color[..., 0] > .12); red[int(.375 * SIZE):] = False
walls_only = np.zeros((SIZE, SIZE), bool); walls_only[:int(.375 * SIZE)] = True
color[walls_only & ~red] *= (.98, 1.10, 1.15); color[red] *= (.88, 1.35, 1.12); color = np.clip(color, 0, 1)

# every texel nothing reached takes the mean of its neighbourhood
rough = np.maximum(rough, .5)
for a in (color, rough, metal):
    a3 = a if a.ndim == 3 else a[..., None]
    col, w, todo, k = a3 * hit[..., None], hit.astype(np.float32), ~hit, 1
    while todo.any() and k < SIZE:
        k *= 2; col = col.reshape(SIZE // k, 2, SIZE // k, 2, -1).sum((1, 3)); w = w.reshape(SIZE // k, 2, SIZE // k, 2).sum((1, 3))
        here = todo & np.repeat(np.repeat(w > 0, k, 0), k, 1)
        big = col / np.maximum(w, 1e-6)[..., None]; jy, jx = np.nonzero(here); a3[jy, jx] = big[jy // k, jx // k]; todo &= ~here
nrm[~hit] = (.5, .5, 1)


def save(name, rgb, srgb):
    img = bpy.data.images.new(name, SIZE, SIZE, alpha=False); img.colorspace_settings.name = "sRGB" if srgb else "Non-Color"
    a = np.ones((SIZE, SIZE, 4), np.float32); a[..., :3] = rgb; img.pixels.foreach_set(a.ravel())
    img.filepath_raw = os.path.join(out, name + ".png"); img.file_format = "PNG"; img.save()


save("citadel_color", color, True); save("citadel_normal", nrm, False)
save("citadel_orm", np.stack([np.ones_like(rough), rough, metal], 2), False)
print("DONE hit", round(float(hit.mean()), 3))
