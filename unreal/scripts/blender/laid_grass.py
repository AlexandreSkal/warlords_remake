"""Bake a ground texture of grass that lies on the ground (T230): what still
grass looks like from an RTS camera, for the cost of a texture. After the ground of
War for Westeros, where the blades are painted on the ground and only a few
tufts stand up.

  blender -b --factory-startup --python-exit-code 1 --python laid_grass.py -- <out dir>

Writes laid_grass_{diff,nor_dx,arm}_2k.jpg: brightness (the shader gives the
colour), DirectX normals, and occlusion/roughness/metal. Repeats every 8 m.
"""
import math
import os
import sys

import bpy
import numpy as np
from PIL import Image

SIZE, PIXELS, BLADES, STEPS = 8.0, 2048, 52000, 5
out = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(23)


def waves(x, y, count, low, high):
    """Smooth noise about -1..1 that repeats with the tile."""
    total = np.zeros_like(x)
    for _ in range(count):
        a, b = rng.integers(-high, high + 1, 2)
        if math.hypot(a, b) < low:
            a = low
        total += np.sin(2 * math.pi * (a * x + b * y) / SIZE + rng.uniform(0, 2 * math.pi))
    return total / math.sqrt(count / 2)


# Tufts: blades that share a root and spread around the way the grass lies there.
tufts = BLADES // 13
tx, ty = rng.uniform(0, SIZE, (2, tufts))
lie = 0.9 + 1.1 * waves(tx, ty, 9, 1, 3)
shade = 0.5 + 0.07 * waves(tx, ty, 12, 2, 7) + rng.normal(0, 0.09, tufts)
of = rng.integers(0, tufts, BLADES)
x, y = tx[of] + rng.normal(0, 0.06, BLADES), ty[of] + rng.normal(0, 0.06, BLADES)
angle = lie[of] + rng.normal(0, 0.55, BLADES)
length, width = rng.uniform(0.22, 0.58, BLADES), rng.uniform(0.012, 0.026, BLADES)
height, turn = rng.uniform(0.05, 0.17, BLADES), rng.normal(0, 0.5, BLADES)
bright = np.clip(shade[of] + rng.normal(0, 0.10, BLADES), 0.08, 1)

t = np.linspace(0, 1, STEPS)[None, :]
heading = angle[:, None] + turn[:, None] * t
cx = x[:, None] + length[:, None] * t * np.cos(heading)
cy = y[:, None] + length[:, None] * t * np.sin(heading)
cz = height[:, None] * np.sin(np.pi * np.minimum(t * 0.85 + 0.08, 1))
half = width[:, None] * (1 - t ** 2 * 0.95) / 2
sx, sy = -np.sin(heading) * half, np.cos(heading) * half
tilt = (rng.uniform(-0.7, 0.7, BLADES))[:, None] * half
left, right = np.stack([cx + sx, cy + sy, cz + tilt], -1), np.stack([cx - sx, cy - sy, cz - tilt], -1)
verts = np.stack([left, right], 2).reshape(BLADES, -1, 3)
tone = np.repeat((bright[:, None] * (0.45 + 0.75 * t)), 2, 1)
k = np.arange(STEPS - 1) * 2
quads = np.stack([k, k + 1, k + 3, k + 2], 1)

# Blades near an edge again on the other side, so the tile repeats.
copies, tones = [], []
for dx in (-SIZE, 0, SIZE):
    for dy in (-SIZE, 0, SIZE):
        v = verts + (dx, dy, 0)
        seen = ((v[..., 0].max(1) > 0) & (v[..., 0].min(1) < SIZE) & (v[..., 1].max(1) > 0) & (v[..., 1].min(1) < SIZE))
        copies.append(v[seen])
        tones.append(tone[seen])
verts, tone = np.concatenate(copies), np.concatenate(tones)
n, per = verts.shape[:2]
faces = (quads[None] + (np.arange(n) * per)[:, None, None]).reshape(-1, 4)
mesh = bpy.data.meshes.new("grass")
mesh.vertices.add(n * per)
mesh.vertices.foreach_set("co", verts.reshape(-1).astype(np.float32))
mesh.loops.add(faces.size)
mesh.loops.foreach_set("vertex_index", faces.reshape(-1).astype(np.int32))
mesh.polygons.add(len(faces))
mesh.polygons.foreach_set("loop_start", np.arange(0, faces.size, 4, dtype=np.int32))
mesh.attributes.new("tone", "FLOAT", "POINT").data.foreach_set("value", tone.reshape(-1).astype(np.float32))
mesh.update()

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
scene = bpy.context.scene
grass = bpy.data.objects.new("grass", mesh)
scene.collection.objects.link(grass)
bpy.ops.mesh.primitive_plane_add(size=SIZE * 2, location=(SIZE / 2, SIZE / 2, 0))
soil = bpy.context.object
value = soil.data.attributes.new("tone", "FLOAT", "POINT")
value.data.foreach_set("value", [0.10] * 4)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type, cam.data.ortho_scale = "ORTHO", SIZE
cam.location = (SIZE / 2, SIZE / 2, 5)
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.engine = "CYCLES"
scene.cycles.samples, scene.cycles.use_denoising = 24, False
scene.render.resolution_x = scene.render.resolution_y = PIXELS
scene.view_settings.view_transform = "Raw"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_depth = "8"

mat = bpy.data.materials.new("bake")
mat.use_nodes = True
nt = mat.node_tree
nt.nodes.clear()
end, glow = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeEmission")
nt.links.new(glow.outputs[0], end.inputs[0])
for o in (grass, soil):
    o.data.materials.append(mat)


def render(name, make):
    for link in list(glow.inputs["Color"].links):
        nt.links.remove(link)
    nt.links.new(make(), glow.inputs["Color"])
    scene.render.filepath = os.path.join(out, name)
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(scene.render.filepath)
    img.colorspace_settings.name = "Non-Color"
    a = np.empty(PIXELS * PIXELS * 4, np.float32)
    img.pixels.foreach_get(a)
    os.remove(scene.render.filepath)
    return a.reshape(PIXELS, PIXELS, 4)[::-1, :, :3]  # first row at the top


def tone_node():
    e = nt.nodes.new("ShaderNodeAttribute")
    e.attribute_name = "tone"
    return e.outputs["Fac"]


def normal_node():
    # Up side of every blade, moved to 0..1.
    g = nt.nodes.new("ShaderNodeNewGeometry")
    m = nt.nodes.new("ShaderNodeVectorMath")
    m.operation = "MULTIPLY_ADD"
    m.inputs[1].default_value = m.inputs[2].default_value = (0.5, 0.5, 0.5)
    nt.links.new(g.outputs["Normal"], m.inputs[0])
    return m.outputs[0]


def shade_node():
    e = nt.nodes.new("ShaderNodeAmbientOcclusion")
    e.samples, e.inputs["Distance"].default_value = 8, 0.12
    return e.outputs["AO"]


def save(name, a):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(out, name), quality=94)


tone, normal, shade = render("tone.png", tone_node), render("normal.png", normal_node), render("ao.png", shade_node)
light = tone * (0.35 + 0.65 * shade)
save("laid_grass_diff_2k.jpg", light / light.mean() * 0.40)
n = normal * 2 - 1
n[..., 2] = np.abs(n[..., 2])
n[..., 1] *= -1  # image rows go down, and so does green in a DirectX map
n = n * (0.8, 0.8, 1) + (0, 0, 0.15)
n /= np.linalg.norm(n, axis=-1, keepdims=True)
save("laid_grass_nor_dx_2k.jpg", n * 0.5 + 0.5)
save("laid_grass_arm_2k.jpg", np.stack([0.4 + 0.6 * shade[..., 0], np.full(shade.shape[:2], 0.86), np.zeros(shade.shape[:2])], -1))
print("BAKED", light.mean(), light.std() / light.mean())
