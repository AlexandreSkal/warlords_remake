"""VA08: the Citadel of stone_transfer.py with fire in the forge, banners and a real window over the door (T356).

    blender -b --factory-startup --python-exit-code 1 -P dress.py -- <v007.glb> <pictures of high_paint.py> <out.glb>

Writes the model in metres, front -Y (look.py: turn 0). The walls, roofs and pictures stay those of v007: a colour
at the points (Tone) darkens the inside of the openings, and what is new is one object for each material.
"""
import math
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import high_shape as high
import make_high

FORGE, PORCH = (-6.71, -1.53, 32), (.01, -2.66, 0)  # x, y of the tower and the angle its opening looks to.
# Banners: tower, angle, height and distance from its middle of the upper and the lower edge, width.
BANNERS = (((-2.59, -10.69), 0, (1.70, 1.76), (.36, 1.95), 1.02), ((2.88, -10.69), 0, (1.70, 1.76), (.36, 1.95), 1.02),
           ((0, 2.15), 51.5, (5.02, 4.33), (2.75, 4.80), .98))
# Flames: right, distance from the middle of the tower, height, width, how far the tip leans.
TONGUES = ((-.52, 1.75, .50, .30, .05), (-.24, 1.70, .72, .36, -.05), (.06, 1.78, .80, .40, .06), (.34, 1.72, .66, .36, .03), (.58, 1.80, .42, .28, -.06),
           (-.40, 2.08, .40, .28, -.05), (-.08, 2.12, .52, .32, .04), (.24, 2.10, .44, .30, -.04), (.48, 2.15, .30, .22, .03))
rng = np.random.default_rng(356)


def axes(a):
    a = math.radians(a)
    return np.array(((math.cos(a), math.sin(a), 0), (0, 0, 1), (math.sin(a), -math.cos(a), 0)))  # right, up, out


def local(co, body):
    """Right, height, distance from the middle of a tower, seen from the front of an opening."""
    x, y, a = body
    ax = axes(a)
    return (co - (x, y, 0)) @ ax.T


def soft(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def house(path):
    """The model of v007 in metres; the window wider, the insides dark."""
    bpy.ops.import_scene.gltf(filepath=path)
    o = next(o for o in bpy.data.objects if o.type == "MESH")
    me = o.data
    n = len(me.vertices)
    co = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", co)
    no = np.empty(len(me.loops) * 3, np.float32)
    me.corner_normals.foreach_get("vector", no)
    turn = np.array(((0, 1, 0), (-1, 0, 0), (0, 0, 1)), np.float32) @ np.array(o.matrix_world, np.float32)[:3, :3]
    co, no = co.reshape(-1, 3) @ turn.T, no.reshape(-1, 3) @ turn.T
    size = 25 / np.ptp(co[:, 0])
    co = (co - (0, 0, co[:, 2].min())) * size
    tone = np.ones((n, 3), np.float32)
    # The window over the door was a pale dent: its hole gets as wide as those of the keep, out of its frame.
    q = local(co, PORCH)
    near = (np.abs(q[:, 0]) < .32) & (q[:, 1] > 3.1) & (q[:, 1] < 4.2) & (q[:, 2] > .5) & (q[:, 2] < 1.45)
    q[near, 0] = np.sign(q[near, 0]) * np.interp(np.abs(q[near, 0]), (0, .13, .30, .32), (0, .175, .30, .32))
    q[near, 1] = np.interp(q[near, 1], (3.1, 3.18, 3.38, 4.0, 4.14, 4.2), (3.1, 3.18, 3.30, 4.04, 4.14, 4.2))
    co[near] = q[near] @ axes(PORCH[2]) + (PORCH[0], PORCH[1], 0)
    tone[near] *= (1 - .93 * soft(1.33 - q[near, 2], 0, .10))[:, None]
    # Soot in the forge, and its pale lilac step takes the colour of the other stones.
    q = local(co, FORGE)
    mouth = (np.abs(q[:, 0]) < 1.0) & (q[:, 1] > .5) & (q[:, 1] < 1.75) & (q[:, 2] > 1.2)
    tone[mouth] *= (1 - .85 * soft(2.50 - q[mouth, 2], 0, .25))[:, None]
    step = (np.abs(q[:, 0]) < 1.35) & (q[:, 1] < .80) & (q[:, 2] > 2.35) & (q[:, 2] < 3.1)
    tone[step] *= np.array((.92, .97, .70), np.float32) ** (soft(.80 - q[step, 1], 0, .15) * soft(1.35 - np.abs(q[step, 0]), 0, .2) * soft(.5 - q[step, 0], 0, .9))[:, None]
    o.matrix_world.identity()
    for k in [x for x in bpy.data.objects if x is not o]:
        bpy.data.objects.remove(k)
    o.parent = None
    me.vertices.foreach_set("co", co.astype(np.float32).ravel())
    me.normals_split_custom_set((no / np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-9)).tolist())
    c = me.color_attributes.new("Tone", "BYTE_COLOR", "POINT")
    c.data.foreach_set("color", np.concatenate([tone, np.ones((n, 1), np.float32)], 1).ravel())
    m = me.materials[0]
    t = m.node_tree
    b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED")
    s = b.inputs["Base Color"].links[0].from_socket
    mix, v = t.nodes.new("ShaderNodeMix"), t.nodes.new("ShaderNodeVertexColor")
    mix.data_type, mix.blend_type, v.layer_name = "RGBA", "MULTIPLY", "Tone"
    mix.inputs[0].default_value = 1
    a_, b_ = [i for i in mix.inputs if i.type == "RGBA"]
    t.links.new(s, a_)
    t.links.new(v.outputs["Color"], b_)
    t.links.new([x for x in mix.outputs if x.type == "RGBA"][0], b.inputs["Base Color"])
    o.name = me.name = "citadel-house"
    return o


def tongue(p, a, tall, wide, lean):
    """One flame: a pointed leaf, bent, seen from both sides; its picture runs from the white foot to the red tip."""
    ax = axes(a)
    t, s = np.linspace(0, 1, 9)[:, None], np.linspace(-1, 1, 5)[None]
    w = wide / 2 * np.sin(np.pi * np.clip(t * .86 + .14, 0, 1)) ** .8 * (1 - t ** 3)
    bend = lean * t ** 1.6 + .05 * np.sin(t * 7 + a) * t
    co = p + (s * w + bend)[..., None] * ax[0] + (t * tall + 0 * s)[..., None] * ax[1] + (.35 * wide * (1 - s ** 2) * (1 - t))[..., None] * ax[2]
    uv = np.stack([s * .5 + .5 + 0 * t, t + 0 * s], -1)
    for side in (1, -1):
        high.grid("flame", co[:, ::side], uv[:, ::side])


def fire():
    x, y, a = FORGE
    ax = axes(a)
    at = lambda u, h, r: np.array((x, y, 0)) + u * ax[0] + h * ax[1] + r * ax[2]
    # A heap of coals, brightest in the middle.
    for _ in range(150):
        u, r = rng.uniform(-.76, .76), rng.uniform(1.5, 2.42)
        q, _r = np.linalg.qr(rng.normal(size=(3, 3)))
        q[0] *= np.sign(np.linalg.det(q))
        mid = 1 - (u / .85) ** 2
        hot = mid * (1 - .75 * soft(r, 2.0, 2.4)) * rng.uniform(.45, 1.1)  # The coals at the edge have gone out.
        high.block("ember" if hot > .30 else "dark", at(u, .76 + .20 * mid * rng.random() + .02, r), q, rng.uniform(.10, .20, 3), .028, np.ones(3), 2)
    # The glow at the back, in the shape of the mouth.
    t, h = np.linspace(-1, 1, 17), np.linspace(.74, 1.62, 9)
    wide = np.where(h > 1.05, .80 * np.sqrt(np.clip(1 - ((h - 1.05) / .60) ** 2, 0, 1)), .80)
    co = np.array([[at(s * w, k, 1.50 + .03 * math.sin(5 * s)) for s in t] for k, w in zip(h, wide)])
    high.grid("fire", co, np.stack(np.meshgrid(t * .5 + .5, np.linspace(0, 1, 9)), -1))
    for u, r, tall, wide, lean in TONGUES:
        tongue(at(u, .80, r), a + rng.uniform(-25, 25), tall, wide, lean)


def banners():
    for (x, y), a, (h1, r1), (h0, r0), w in BANNERS:
        ax = axes(a)
        p, q = (np.array((x, y, 0)) + h * ax[1] + r * ax[2] for h, r in ((h1, r1), (h0, r0)))
        tall = np.linalg.norm(p - q)
        ax[1] = (p - q) / tall
        ax[2] = np.cross(ax[0], ax[1])
        high.banner(p, ax, w, tall)
        for e in (-.36, .36):  # Iron hooks that hold the rod on the wall.
            high.block("band", p + e * w * ax[0] + .03 * ax[1] - .07 * ax[2], ax, (.06, .06, .16), .015)


def flame_picture(path):
    """White gold at the foot, orange, red at the tip and the edges."""
    v, u = np.meshgrid(np.linspace(0, 1, 256), np.linspace(-1, 1, 128), indexing="ij")
    heat = np.clip(1.12 - v * 1.0 - .45 * np.abs(u) ** 2 + .06 * np.sin(u * 9 + v * 14) * v, 0, 1)
    rgb = np.stack([np.interp(heat, (0, .25, .6, 1), c) for c in ((.55, .92, 1, 1), (.06, .22, .52, .82), (.01, .02, .07, .36))], -1)
    img = bpy.data.images.new("flame", 128, 256)
    img.pixels.foreach_set(np.concatenate([rgb, np.ones((256, 128, 1))], 2).astype(np.float32).ravel())
    img.filepath_raw, img.file_format = path, "JPEG"
    img.save()


def flame_material(o, path, strength):
    m = o.data.materials[0]
    t = m.node_tree
    b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED")
    if path:
        n = t.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(path)
        t.links.new(n.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Base Color"].default_value = (.02, .015, .012, 1)
    b.inputs["Emission Strength"].default_value = strength


if __name__ == "__main__":
    SRC, PICS, OUT = sys.argv[sys.argv.index("--") + 1:][:3]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    make_high.PICS = PICS
    house(SRC)
    fire()
    banners()
    picture = os.path.join(os.path.dirname(os.path.abspath(OUT)), "flame.jpg")
    flame_picture(picture)
    plain = make_high.material
    make_high.material = lambda name: plain("dark" if name == "flame" else name)
    for name, d in high.MESH.items():
        o = make_high.to_object(name, d)
        if name in ("ember", "fire", "flame"):
            o.data.materials[0].name = name
            flame_material(o, picture if name == "flame" else None, {"flame": 1.6, "fire": .8, "ember": .85}[name])
    bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_image_format="AUTO", export_tangents=False, export_vertex_color="MATERIAL", export_yup=True)
    print("SIZE", os.path.getsize(OUT) >> 20, "MB", {k: sum(len(q) for q in d["quad"]) for k, d in high.MESH.items()})
