"""Bakes the high Citadel onto the one picture of the light one (T318).

    blender -b --factory-startup --python-exit-code 1 -P light_bake.py -- <pictures of high_paint.py> <out dir> [color|surface|glow|NORMAL|AO ...]

With names it bakes those and keeps them as .npy, so that several can run at the same time; without, it puts
them together.

Writes citadel_color, _normal, _orm (occlusion of joints, roughness, metal) and _glow.png. Each group of
light parts sees only the high materials it is made of, so a banner never lands on the wall behind it.
"""
import os
import sys
import time

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import high_shape
import light_shape
import make_high

PICS, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
SIZE = light_shape.SIZE
os.makedirs(OUT, exist_ok=True)
# Group -> high materials, how far out the rays start, how far they go.
GROUPS = {"walls": (("stone", "mortar", "stone-buried"), .13, .34), "pale": (("pale",), .06, .35), "wood": (("wood", "band", "iron"), .06, .25),
          "iron": (("iron", "band"), .10, .34), "slate": (("slate", "mortar"), .06, .3), "mud": (("mud",), .10, .3), "cloth": (("cloth",), .06, .2),
          "coal": (("dark",), .25, .7), "fire": (("fire", "ember"), .15, .6)}
# Plain colours: colour, roughness, metal.
FLAT = {"dark": ((.03, .029, .028), 1, 0), "rope": ((.50, .41, .28), .95, 0), "mix": ((.60, .57, .50), .95, 0), "timber": ((.30, .22, .16), .9, 0)}

bpy.ops.wm.read_factory_settings(use_empty=True)
make_high.PICS = PICS
high_shape.BURIED = "stone-buried"
high_shape.build()
light_shape.high_patches()
high, WALLS = {}, set(light_shape.walls())
for name, d in high_shape.MESH.items():  # One object for each material, and for each round wall.
    for who in dict.fromkeys(d["who"]):
        own, n = {k: [] for k in ("co", "no", "uv", "tone", "quad")}, 0
        first = 0
        for i, w in enumerate(d["who"]):
            if w == who:
                for k in ("co", "no", "uv", "tone"):
                    own[k].append(d[k][i])
                own["quad"].append(d["quad"][i] - first + n)
                n += len(d["co"][i])
            first += len(d["co"][i])
        high[name, who] = make_high.to_object(name, own)
part = light_shape.bake_parts()
high_shape.MESH.clear()  # Blender has its own copy.
co, no, uv, _, group, _ = part.arrays()
DOMES = {"west dome": "dome -5.0 3.6", "east dome": "dome 5.0 3.6", "gate dome": "dome 0 -2.7", "gatehouse dome -1": "dome -2.7 -11.0", "gatehouse dome 1": "dome 2.7 -11.0"}
group = np.array([c if c in WALLS or c in DOMES else g for c, g in zip(part.ch, group)])
GROUPS = {**{n: (*GROUPS["iron"], who) for n, who in DOMES.items()}, **{w: (*GROUPS["walls"], w) for w in WALLS}, **{g: (*v, "") for g, v in GROUPS.items()}}
KINDS = sys.argv[sys.argv.index("--") + 3:]  # Some of the pictures only; without a name, put them together.
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.device = "CPU"
s.world = bpy.data.worlds.new("w")
s.world.light_settings.distance = .16
mat = bpy.data.materials.new("light")
mat.use_nodes = True
target = mat.node_tree.nodes.new("ShaderNodeTexImage")
mat.node_tree.nodes.active = target


def low(name):
    use = group == name
    c, n, t = co[use], no[use], uv[use]
    me = bpy.data.meshes.new(name)
    me.from_pydata(c.reshape(-1, 3).tolist(), [], np.arange(len(c) * 4).reshape(-1, 4).tolist(), shade_flat=False)  # A flat face would bake its own normal.
    me.uv_layers.new(name="UVMap").uv.foreach_set("vector", t.astype(np.float32).ravel())
    me.materials.append(mat)
    me.normals_split_custom_set(n.reshape(-1, 3).tolist())
    o = bpy.data.objects.new("light-" + name, me)
    s.collection.objects.link(o)
    return o


# Each group stands alone, 200 m from the next, with the high pieces it is made of: so one bake does them all.
near, wide = [], []
for i, (g, (mats, out, far, who)) in enumerate(GROUPS.items()):
    o = low(g)
    o.location.x = 200 * i
    (near if out < .1 else wide).append(o)
    for (name, wall), h in high.items():
        if name in mats and (who == wall if who or g == "walls" else True):
            c = bpy.data.objects.new(f"{g}-{name}-{wall}", h.data)
            c.location.x = 200 * i
            s.collection.objects.link(c)
            (near if out < .1 else wide).append(c)
for h in high.values():
    bpy.data.objects.remove(h)
SETS = []
for objects, out in ((near, .06), (wide, .13)):
    bpy.ops.object.select_all(action="DESELECT")
    flat = [o for o in objects if o.name.startswith("light-")]
    rest = [o for o in objects if not o.name.startswith("light-")]
    for o in flat:
        o.select_set(True)
    bpy.context.view_layer.objects.active = flat[0]
    bpy.ops.object.join()
    SETS.append((flat[0], rest, out))


def show(kind):
    """The high materials give one of their values as light, to bake it unlit."""
    for m in {o.data.materials[0] for _, objects, _ in SETS for o in objects}:
        t = m.node_tree
        b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
        out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
        if kind in ("NORMAL", "AO"):
            t.links.new(b.outputs[0], out.inputs[0])
            continue
        e = next((n for n in t.nodes if n.type == "EMISSION"), None) or t.nodes.new("ShaderNodeEmission")
        for l in list(e.inputs[0].links):
            t.links.remove(l)
        if kind == "surface":  # Roughness in red, metal in green.
            c = next((n for n in t.nodes if n.type == "COMBINE_COLOR"), None) or t.nodes.new("ShaderNodeCombineColor")
            for i, name in enumerate(("Roughness", "Metallic")):
                sock = b.inputs[name]
                if sock.links:
                    t.links.new(sock.links[0].from_socket, c.inputs[i])
                else:
                    c.inputs[i].default_value = sock.default_value
            t.links.new(c.outputs[0], e.inputs[0])
            t.links.new(e.outputs[0], out.inputs[0])
            continue
        sock = b.inputs["Base Color" if kind == "color" else "Emission Color"]
        if sock.links:
            t.links.new(sock.links[0].from_socket, e.inputs[0])
        else:
            v = sock.default_value
            v = tuple(v) if hasattr(v, "__len__") else (v, v, v, 1)
            e.inputs[0].default_value = (0, 0, 0, 1) if kind == "glow" else v
        t.links.new(e.outputs[0], out.inputs[0])


print("READY", bpy.app.version_string, flush=True)
bake = s.render.bake
bake.use_selected_to_active, bake.use_clear, bake.margin = True, False, 0
for kind in KINDS:
    start = time.time()
    show(kind)
    s.cycles.samples = {"AO": 16}.get(kind, 4)
    size = SIZE if kind in ("color", "NORMAL") else SIZE // 2  # The others show no fine lines.
    img = bpy.data.images.new(kind, size, size, alpha=True, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.generated_color = (0, 0, 0, 0)
    target.image = img
    for flat, objects, out in SETS:
        for f, o, _ in SETS:
            for v in (f, *o):
                v.hide_render = f is not flat
                v.select_set(f is flat)
        bpy.context.view_layer.objects.active = flat
        bake.cage_extrusion, bake.max_ray_distance = out, out + .25
        bpy.ops.object.bake(type=kind if kind.isupper() else "EMIT")
    a = np.empty(size * size * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    np.save(f"{OUT}/{kind}.npy", a.reshape(size, size, 4).astype(np.float16))
    print(f"BAKED {kind} {time.time() - start:.0f} s", flush=True)
if KINDS:
    raise SystemExit
result = {k: np.load(f"{OUT}/{k}.npy").astype(np.float32) for k in ("color", "surface", "glow", "NORMAL", "AO")}
result = {k: v if len(v) == SIZE else v.repeat(2, 0).repeat(2, 1) for k, v in result.items()}
hit = result["color"][..., 3] > .5
seen = [hit, result["NORMAL"][..., 3] > .5, result["surface"][..., 3] > .5, result["surface"][..., 3] > .5, result["AO"][..., 3] > .5]
srgb = lambda v: np.where(v < .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
color = srgb(result["color"][..., :3])  # Linear light in, sRGB on the picture.
glow = srgb(result["glow"][..., :3])
normal, ao = result["NORMAL"][..., :3], result["AO"][..., 0]
rough, metal = result["surface"][..., 0].copy(), result["surface"][..., 1].copy()
boxes = {}
missed = []
for c in light_shape.CHARTS.values():
    x0, y0, x1, y1 = (int(round(v)) for v in (c.x, c.y, c.x + c.w * c.scale, c.y + c.h * c.scale))
    boxes[c.name] = (x0, y0, x1, y1)
    pad = light_shape.MARGIN - 1
    around = (slice(y0 - pad, y1 + pad), slice(x0 - pad, x1 + pad))
    if c.group in FLAT:
        rgb, r, m = FLAT[c.group]
        grain = np.random.default_rng(3).normal(0, .02, color[around].shape[:2])[..., None]
        color[around], rough[around], metal[around], ao[around], normal[around] = np.array(rgb) * (1 + grain), r, m, 1, (.5, .5, 1)
        for v in seen:
            v[around] = True
    elif c.name.split()[0] not in ("great", "west", "east", "gate", "forge", "quarters", "gatehouse", "slates", "coal", "ground"):
        missed.append((round(1 - float(hit[y0:y1, x0:x1].mean()), 3), c.name))
print("MISSED", sorted(missed, reverse=True)[:12])
# Where no ray hit, the mean of the neighbours.
fields = [color, normal, rough[..., None], metal[..., None], ao[..., None]]
for a, there in zip(fields, seen):
    todo, k = ~there, 1
    col, w = a * there[..., None], there.astype(np.float32)
    while todo.any() and k < SIZE:
        k *= 2
        col = col.reshape(SIZE // k, 2, SIZE // k, 2, -1).sum((1, 3))
        w = w.reshape(SIZE // k, 2, SIZE // k, 2).sum((1, 3))
        jy, jx = np.nonzero(todo & np.repeat(np.repeat(w > 0, k, 0), k, 1))
        a[jy, jx] = (col / np.maximum(w, 1e-6)[..., None])[jy // k, jx // k]
        todo[jy, jx] = False


def save(name, rgb):
    img = bpy.data.images.new(name, SIZE, SIZE, alpha=False)
    img.colorspace_settings.name = "Non-Color"
    a = np.ones((SIZE, SIZE, 4), np.float32)
    a[..., :3] = np.clip(rgb, 0, 1)
    img.pixels.foreach_set(a.ravel())
    img.filepath_raw, img.file_format = os.path.join(OUT, name + ".png"), "PNG"
    img.save()


save("citadel_color", color * (.80 + .20 * ao[..., None]))
save("citadel_normal", normal)
save("citadel_orm", np.stack([ao, rough, metal], 2))
save("citadel_glow", glow * hit[..., None])
print("DONE", round(float(hit.mean()), 3))
