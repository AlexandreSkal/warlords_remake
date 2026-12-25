"""The light Citadel from the high model VA08 of dress.py (T356): one mesh, one material, one picture set.

    B="blender -b --factory-startup --python-exit-code 1 -P light_body.py --"
    $B mesh <v008.glb> <work dir>                          light.blend: the light mesh with its places on the picture
    $B color|surface|NORMAL|AO <v008.glb> <work dir>       one picture as .npy; they can run beside each other
    $B join <v008.glb> <work dir>                          citadel_*.png, citadel-fortress-light.glb, light.npz

The house is the high mesh with fewer triangles, so it keeps the shape the owner approved. Banner, fire and iron have
fixed places in the column at the right of the picture (AREA): the game colours the cloth and moves the flames by them.
"""
import json
import math
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dress

SIZE, HOUSE = 4096, 3680 / 4096
TRIANGLES = int(os.environ.get("TRIANGLES", 13600))
# x0, y0, x1, y1 on the picture from its lower left corner, in pixels.
AREA = {"cloth": (3712, 3400, 4064, 4064), "flame": (3712, 3080, 3904, 3368), "fire": (3712, 2700, 4064, 3048), "ember": (3712, 2300, 4064, 2668), "band": (3712, 2100, 4064, 2268)}


def soft(x, a, b):
    return dress.soft(x, a, b)


class Parts:
    """Quads with their place on the picture: what is added to the house."""

    def __init__(self):
        self.co, self.uv = [], []

    def sheet(self, co, area, s=(0, 1), t=(0, 1)):
        """Points [rows][columns][3]; seen from outside columns run right and rows up."""
        x0, y0, x1, y1 = AREA[area]
        r, c = co.shape[:2]
        u, v = np.meshgrid(np.linspace(*s, c), np.linspace(*t, r))
        uv = np.stack([x0 + (x1 - x0) * u, y0 + (y1 - y0) * v], -1) / SIZE
        pick = lambda a: np.stack([a[:-1, :-1], a[:-1, 1:], a[1:, 1:], a[1:, :-1]], 2).reshape(-1, 4, a.shape[-1])
        self.co.append(pick(co))
        self.uv.append(pick(uv))

    def box(self, o, ax, size, area):
        h = np.array(size) / 2
        for i, j, k, e in ((0, 1, 2, 1), (2, 1, 0, 1), (2, 1, 0, -1), (0, 2, 1, 1), (0, 2, 1, -1)):  # The back is on the wall.
            flip = np.linalg.det(np.array((ax[i], ax[j], ax[k] * e))) < 0
            q = np.array([[o + x * h[i] * ax[i] + y * h[j] * ax[j] + e * h[k] * ax[k] for x in ((1, -1) if flip else (-1, 1))] for y in (-1, 1)])
            self.sheet(q, area, (0, min(1, size[i])), (0, .5))


def extras():
    p = Parts()
    for (x, y), a, (h1, r1), (h0, r0), w in dress.BANNERS:
        ax = dress.axes(a)
        top, low = (np.array((x, y, 0)) + h * ax[1] + r * ax[2] for h, r in ((h1, r1), (h0, r0)))
        tall = np.linalg.norm(top - low)
        ax[1] = (top - low) / tall
        ax[2] = np.cross(ax[0], ax[1])
        s, t = np.meshgrid(np.linspace(0, 1, 7), np.linspace(0, 1, 6))
        fold = .035 * np.sin(s * 9 + 1) * (1 - .6 * t) + .02 * np.sin(t * 7 + s * 3) + .006
        rag = np.where(t < .01, np.array((.03, -.05, .04, -.02, -.06, .035, -.03)), 0)
        p.sheet(top + ((s - .5) * w)[..., None] * ax[0] + ((t - 1) * tall + rag)[..., None] * ax[1] + fold[..., None] * ax[2], "cloth")
        p.box(top + .03 * ax[1], ax, (w + .22, .08, .08), "band")
        for e in (-.36, .36):
            p.box(top + e * w * ax[0] + .03 * ax[1] - .08 * ax[2], ax, (.06, .06, .16), "band")
    x, y, a = dress.FORGE
    ax = dress.axes(a)
    at = lambda u, h, r: np.array((x, y, 0)) + u * ax[0] + h * ax[1] + r * ax[2]
    # Coals: a rough heap, higher at the back; the picture is drawn over it.
    u, r = np.linspace(-.84, .84, 8), np.linspace(2.44, 1.52, 5)
    rng = np.random.default_rng(3)
    p.sheet(np.array([[at(i, .77 + .19 * (1 - (i / .86) ** 2) * min(1, (2.46 - k) / .3) + rng.uniform(-.03, .03), k) for i in u] for k in r]), "ember")
    h = np.array((.76, 1.06, 1.35, 1.62))
    wide = np.array((.84, .80, .70, .25))
    p.sheet(np.array([[at(s * w, k, 1.51) for s in (-1, -.33, .33, 1)] for k, w in zip(h, wide)]), "fire")
    turns = np.random.default_rng(9)
    for u, r, tall, wide, lean in dress.TONGUES:
        b = dress.axes(a + turns.uniform(-20, 20))
        t = np.array((0, .3, .65, 1))
        w = wide / 2 * np.array((.75, 1, .6, .04))
        o = at(u, .80, r)
        p.sheet(np.array([[o + (e * k + lean * q ** 1.6) * b[0] + q * tall * b[1] + .1 * (e == 0) * (1 - q) * b[2] for e in (-1, 0, 1)] for q, k in zip(t, w)]), "flame")
    return np.concatenate(p.co), np.concatenate(p.uv)


def high(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    for o in bpy.data.objects:
        o.name = o.name.split(".")[0]
    return bpy.data.objects["citadel-house"]


def mesh(path, out):
    o = high(path)
    for x in [x for x in bpy.data.objects if x is not o]:
        bpy.data.objects.remove(x)
    me = o.data
    import bmesh
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0005)
    # The underside lies on the ground.
    gone = [f for f in b.faces if f.normal.z < -.8 and max(v.co.z for v in f.verts) < .12]
    bmesh.ops.delete(b, geom=gone, context="FACES")
    for l in list(b.loops.layers.uv.values()):
        b.loops.layers.uv.remove(l)
    b.to_mesh(me)
    b.free()
    me.materials.clear()
    if me.has_custom_normals:
        me.normals_split_custom_set([(0, 0, 0)] * len(me.loops))
    extra, spots = extras()
    n = sum(len(p.vertices) - 2 for p in me.polygons)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    d = o.modifiers.new("d", "DECIMATE")
    # The small window over the door keeps more of its points: a few long triangles would close it.
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    q = dress.local(co.reshape(-1, 3), dress.PORCH)
    free = ~((np.abs(q[:, 0]) < .36) & (q[:, 1] > 3.05) & (q[:, 1] < 4.25) & (q[:, 2] > .5) & (q[:, 2] < 1.6))
    group = o.vertex_groups.new(name="free")
    group.add(np.nonzero(free)[0].tolist(), 1.0, "REPLACE")
    d.vertex_group, d.vertex_group_factor = "free", 1.0
    d.ratio, d.use_collapse_triangulate = (TRIANGLES - 2 * len(extra)) / n, True
    bpy.ops.object.modifier_apply(modifier="d")
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(48))
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), margin_method="FRACTION", island_margin=.0008, area_weight=.3)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(margin_method="FRACTION", margin=.0011, rotate=True, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    uv = me.uv_layers.active.uv
    a = np.empty(len(me.loops) * 2, np.float32)
    uv.foreach_get("vector", a)
    a = a.reshape(-1, 2)
    print("UV", a.min(0), a.max(0))
    # New points at the seams of light and picture; the extras are added when the pictures are done.
    uv.foreach_set("vector", (a * HOUSE).ravel())
    me.uv_layers.active.name = "UVMap"
    o.name = "light"
    np.savez(os.path.join(out, "extras.npz"), co=extra, uv=spots)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "light.blend"), compress=False)
    f = a.reshape(-1, 3, 2)
    e1, e2 = f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]
    print("STATS", json.dumps({"house": len(me.polygons), "extras": 2 * len(extra), "picture used": round(float(np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum() / 2), 3)}))


def bake(kind, path, out):
    h = high(path)
    with bpy.data.libraries.load(os.path.join(out, "light.blend")) as (a, b):
        b.objects = ["light"]
    o = b.objects[0]
    s = bpy.context.scene
    s.collection.objects.link(o)
    for x in bpy.data.objects:
        if x not in (h, o):
            x.hide_render = True
    m = bpy.data.materials.new("light")
    m.use_nodes = True
    target = m.node_tree.nodes.new("ShaderNodeTexImage")
    m.node_tree.nodes.active = target
    o.data.materials.clear()
    o.data.materials.append(m)
    s.render.engine, s.cycles.device = "CYCLES", "CPU"
    s.render.threads_mode, s.render.threads = "FIXED", 12
    s.world = bpy.data.worlds.new("w")
    s.world.light_settings.distance = 2.0
    s.cycles.samples = {"AO": 24, "NORMAL": 4}.get(kind, 3)
    t = h.data.materials[0].node_tree
    bsdf = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED")
    if kind in ("color", "surface"):
        e = t.nodes.new("ShaderNodeEmission")
        if kind == "color":
            t.links.new(bsdf.inputs["Base Color"].links[0].from_socket, e.inputs[0])
        else:
            c = t.nodes.new("ShaderNodeCombineColor")
            for i, name in enumerate(("Roughness", "Metallic")):
                t.links.new(bsdf.inputs[name].links[0].from_socket, c.inputs[i])
            t.links.new(c.outputs[0], e.inputs[0])
        t.links.new(e.outputs[0], next(x for x in t.nodes if x.type == "OUTPUT_MATERIAL").inputs[0])
    size = SIZE if kind in ("color", "NORMAL") else SIZE // 2
    img = bpy.data.images.new(kind, size, size, alpha=True, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.generated_color = (0, 0, 0, 0)
    target.image = img
    bpy.ops.object.select_all(action="DESELECT")
    h.select_set(True)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    k = s.render.bake
    k.use_selected_to_active, k.use_clear, k.margin, k.cage_extrusion, k.max_ray_distance = True, False, 0, .10, .32
    bpy.ops.object.bake(type=kind if kind.isupper() else "EMIT")
    a = np.empty(size * size * 4, np.float32)
    img.pixels.foreach_get(a)
    np.save(os.path.join(out, kind + ".npy"), a.reshape(size, size, 4).astype(np.float16))
    print("STATS", kind, "seen", round(float((a[3::4] > .5).mean()), 3))


def spread(a, there):
    """Where no ray hit, the mean of the neighbours."""
    todo, k, n = ~there, 1, len(a)
    col, w = a * there[..., None], there.astype(np.float32)
    while todo.any() and k < n:
        k *= 2
        col = col.reshape(n // k, 2, n // k, 2, -1).sum((1, 3))
        w = w.reshape(n // k, 2, n // k, 2).sum((1, 3))
        jy, jx = np.nonzero(todo & np.repeat(np.repeat(w > 0, k, 0), k, 1))
        a[jy, jx] = (col / np.maximum(w, 1e-6)[..., None])[jy // k, jx // k]
        todo[jy, jx] = False
    return a


def picture(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(h, w, 4)[..., :3]


def coals(w, h):
    """The heap from above: glowing lumps with dark crusts, dead at the edge."""
    rng = np.random.default_rng(12)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    p = np.stack([rng.uniform(0, w, 170), rng.uniform(0, h, 170)], 1)
    near = np.full((h, w), 1e9, np.float32)
    second, who = near.copy(), np.zeros((h, w), int)
    for i, (a, b) in enumerate(p):
        d = np.hypot(x - a, (y - b))
        closer = d < near
        second = np.where(closer, near, np.minimum(second, d))
        who[closer], near = i, np.minimum(near, d)
    crack = np.clip((second - near) / 9, 0, 1)
    u, v = x / w * 2 - 1, y / h
    hot = np.clip(1.15 - u ** 2 * .95, 0, 1) * np.clip(.35 + 1.3 * v, 0, 1) * rng.uniform(.35, 1.1, 170)[who]
    heat = np.clip(hot * (.45 + .75 * (1 - crack)), 0, 1)
    glow = np.stack([np.interp(heat, (0, .2, .5, 1), c) for c in ((0, .30, .95, 1), (0, .03, .26, .62), (0, .004, .03, .16))], -1)
    return np.full((h, w, 3), .05, np.float32) * (1 + rng.uniform(-.4, .4, 170)[who])[..., None], glow


def join(path, out):
    pics = os.environ["PICS"]
    got = {k: np.load(os.path.join(out, k + ".npy")).astype(np.float32) for k in ("color", "surface", "NORMAL", "AO")}
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, "light.blend"))
    big = lambda a: a if len(a) == SIZE else a.repeat(SIZE // len(a), 0).repeat(SIZE // len(a), 1)
    srgb = lambda v: np.where(v < .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
    fields = {k: spread(a[..., :3], a[..., 3] > .5) for k, a in got.items()}
    color, normal = srgb(fields["color"]), fields["NORMAL"]
    surface, ao = big(fields["surface"]), big(fields["AO"])[..., 0]
    color *= (.74 + .26 * ao)[..., None]
    orm, glow = np.stack([ao, surface[..., 0], surface[..., 1]], 2), np.zeros_like(color)

    def put(area, rgb, light=None, rough=.9, metal=0.0, nor=None):
        x0, y0, x1, y1 = AREA[area]
        pad = 12
        y, x = np.clip(np.arange(y0 - pad, y1 + pad), y0, y1 - 1) - y0, np.clip(np.arange(x0 - pad, x1 + pad), x0, x1 - 1) - x0
        def fit(a):
            h, w = a.shape[:2]
            return a[(y * h // (y1 - y0))[:, None], (x * w // (x1 - x0))[None]]
        sl = np.s_[y0 - pad:y1 + pad, x0 - pad:x1 + pad]
        color[sl], glow[sl] = fit(rgb), 0 if light is None else fit(light)
        orm[sl], normal[sl] = (1, rough, metal), (.5, .5, 1) if nor is None else fit(nor)
    put("cloth", picture(f"{pics}/cloth_color.jpg"), rough=.95)
    put("band", picture(f"{pics}/band_color.jpg")[:900, :1800] * .8, rough=.55, metal=.6, nor=picture(f"{pics}/band_normal.jpg")[:900, :1800])
    black = np.full((8, 8, 3), .06, np.float32)
    put("flame", black, picture(os.path.join(out, "flame.jpg")))
    put("fire", black, picture(f"{pics}/fire_color.jpg"))
    x0, y0, x1, y1 = AREA["ember"]
    put("ember", *coals(x1 - x0, y1 - y0))
    files = {"color": color, "normal": normal, "orm": orm, "glow": glow}
    tex = os.path.join(out, "tex")
    os.makedirs(tex, exist_ok=True)
    for name, rgb in files.items():
        img = bpy.data.images.new(name, SIZE, SIZE, alpha=False)
        img.colorspace_settings.name = "Non-Color"
        a = np.ones((SIZE, SIZE, 4), np.float32)
        a[..., :3] = np.clip(rgb, 0, 1)
        img.pixels.foreach_set(a.ravel())
        img.filepath_raw, img.file_format = os.path.join(tex, f"citadel_{name}.png"), "PNG"
        img.save()
    o = bpy.data.objects["light"]
    me = o.data
    n = len(me.vertices)
    x = np.load(os.path.join(out, "extras.npz"))
    q = len(x["co"])
    add = bpy.data.meshes.new("extras")
    add.from_pydata(x["co"].reshape(-1, 3).tolist(), [], np.arange(q * 4).reshape(-1, 4).tolist(), shade_flat=False)
    add.uv_layers.new(name="UVMap").uv.foreach_set("vector", x["uv"].astype(np.float32).ravel())
    e = bpy.data.objects.new("extras", add)
    bpy.context.collection.objects.link(e)
    bpy.ops.object.select_all(action="DESELECT")
    e.select_set(True)
    bpy.context.view_layer.objects.active = e
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=.0005)
    bpy.ops.mesh.quads_convert_to_tris()
    bpy.ops.object.mode_set(mode="OBJECT")
    add.set_sharp_from_angle(angle=math.radians(50))
    for a in list(me.color_attributes):
        me.color_attributes.remove(a)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.join()
    sys.path.insert(0, os.path.dirname(HERE))
    import render
    c = me.color_attributes.new("Tone", "BYTE_COLOR", "POINT")
    c.data.foreach_set("color", np.ones(len(me.vertices) * 4, np.float32))
    me.materials.clear()
    me.materials.append(render.material(tex, 1.6))
    o.name = me.name = "citadel-light"
    co, no, uv = np.empty(len(me.loops) * 3, np.float32), np.empty(len(me.loops) * 3, np.float32), np.empty(len(me.loops) * 2, np.float32)
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", v)
    k = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", k)
    co = v.reshape(-1, 3)[k]
    me.corner_normals.foreach_get("vector", no)
    me.uv_layers["UVMap"].uv.foreach_get("vector", uv)
    np.savez(os.path.join(out, "light.npz"), co=co.reshape(-1, 3, 3), no=no.reshape(-1, 3, 3), uv=uv.reshape(-1, 3, 2))
    file = os.path.join(out, "citadel-fortress-light.glb")
    bpy.ops.export_scene.gltf(filepath=file, use_selection=True, export_format="GLB", export_tangents=True, export_image_format="JPEG", export_image_quality=88)
    print("STATS", json.dumps({"triangles": len(me.polygons), "size": [round(i, 2) for i in o.dimensions], "MB": os.path.getsize(file) >> 20}))


if __name__ == "__main__":
    mode, path, out = sys.argv[sys.argv.index("--") + 1:][:3]
    {"mesh": mesh, "join": join}.get(mode, lambda p, o: bake(mode, p, o))(path, out)
