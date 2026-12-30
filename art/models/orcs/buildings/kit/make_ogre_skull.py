"""The ogre skull of the Totem (T691) from its Tripo model: light triangles and a picture for the sheet of the kit.

    blender -b --factory-startup --python-exit-code 1 -P make_ogre_skull.py -- <skull-tripo.glb> <out dir> [triangles]

Writes ogre_skull.npz (for `kit.skull(ogre=True)`: crown up, face to -Y, 1 high, tip of the chin at 0) beside this file; ogreskull.png and
look-*.png (the high one above, the light one below) into <out dir>. The pointed chin is drawn in to the length of the approved sheet."""
import math
import pathlib
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

SRC, OUT, *MORE = sys.argv[sys.argv.index("--") + 1:]
MOST = int(MORE[0]) if MORE else 4300
OUT, HERE = pathlib.Path(OUT), pathlib.Path(__file__).parent
OUT.mkdir(parents=True, exist_ok=True)
TEETH, CHIN = .295, .72              # height under which the chin is shortened, and how much of it stays

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
scene = bpy.context.scene
high = next(o for o in bpy.data.objects if o.type == "MESH")
high.data.transform(high.matrix_world)
high.parent, high.matrix_world = None, Matrix()


def only(*o):
    bpy.ops.object.select_all(action="DESELECT")
    for x in o:
        x.select_set(True)
    bpy.context.view_layer.objects.active = o[-1]


def places(o):
    a = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


def set_places(o, a):
    o.data.vertices.foreach_set("co", a.astype(np.float32).ravel())
    o.data.update()


a = places(high)
print("TRIPO", a.min(0).round(3), a.max(0).round(3), len(high.data.polygons))
top, tip = a[:, 2].max(), a[:, 2].min()
chin = a[a[:, 2] < tip + .04 * (top - tip)].mean(0)
crown = a[a[:, 2] > top - .30 * (top - tip)].mean(0)
face = chin - crown                  # the chin is at the side of the face
turn = -math.pi / 2 - math.atan2(face[1], face[0])
turn = round(turn / (math.pi / 2)) * math.pi / 2
c, s = math.cos(turn), math.sin(turn)
a = np.stack([a[:, 0] * c - a[:, 1] * s, a[:, 0] * s + a[:, 1] * c, a[:, 2]], 1)
a = (a - (0, 0, tip)) / (top - tip)
low = a[:, 2] < TEETH
a[low, 2] = TEETH - (TEETH - a[low, 2]) * CHIN
a[:, 2] -= TEETH * (1 - CHIN)
a /= a[:, 2].max()
brain = a[a[:, 2] > .62]
a[:, :2] -= (brain[:, :2].min(0) + brain[:, :2].max(0)) / 2
set_places(high, a)
print("SKULL turned", round(math.degrees(turn)), "from", a.min(0).round(3), "to", a.max(0).round(3))

only(high)
bpy.ops.object.shade_smooth()
light = high.copy()
light.data = high.data.copy()
scene.collection.objects.link(light)
only(light)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.remove_doubles(threshold=1e-5)
bpy.ops.object.mode_set(mode="OBJECT")
m = light.modifiers.new("d", "DECIMATE")
m.ratio = MOST / len(light.data.polygons)
bpy.ops.object.modifier_apply(modifier="d")
m = light.modifiers.new("t", "TRIANGULATE")
bpy.ops.object.modifier_apply(modifier="t")
# what no eye outside can see gets no room on the picture; nor does what the embers cover
EMBERS, WIDE = [Vector((e * .115, -.206, .598)) for e in (-1, 1)], .040
bm = bmesh.new()
bm.from_mesh(light.data)
for v in bm.verts:                       # Tripo made a lump of ember in each eye: back behind ours
    for e in EMBERS:
        if math.hypot(v.co.x - e.x, v.co.z - e.z) < WIDE * 1.5 and v.co.y < e.y + WIDE * .8 and v.co.y > e.y - .06:
            v.co.y = e.y + WIDE * .8
bm.normal_update()
tree = BVHTree.FromBMesh(bm)
k = np.arange(400) + .5
rays = [Vector((math.sin(math.acos(1 - 2 * i / 400)) * math.cos(i * 2.39996), math.sin(math.acos(1 - 2 * i / 400)) * math.sin(i * 2.39996), 1 - 2 * i / 400)) for i in k]
gone = []
for f in bm.faces:
    c, n = f.calc_center_median(), f.normal
    if min((c - e).length for e in EMBERS) < .115:
        continue                     # an eye hole stays whole: a gap there shows pale bone behind it
    spots = [c + n * 2e-4] + [c * .15 + v.co * .85 + n * 2e-4 for v in f.verts]
    if not any(r.dot(n) > .02 and tree.ray_cast(p, r)[0] is None for p in spots for r in rays):
        gone.append(f)
print("HIDDEN", len(gone), "of", len(bm.faces))
bmesh.ops.delete(bm, geom=gone, context="FACES")
bm.to_mesh(light.data)
while light.data.uv_layers:
    light.data.uv_layers.remove(light.data.uv_layers[0])
light.data.uv_layers.new(name="UVMap")
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=1.35, island_margin=.007)
bpy.ops.object.mode_set(mode="OBJECT")
STRIP = .06                          # the top of the picture is kept for the ember
w = np.empty(len(light.data.loops) * 2, np.float32)
light.data.uv_layers.active.data.foreach_get("uv", w)
w[1::2] *= 1 - STRIP - .01
light.data.uv_layers.active.data.foreach_set("uv", w)

# the picture: the colour of Tripo, its hollows darker, as it is lit in the match by one sun only
mat = high.data.materials[0]
nodes, links = mat.node_tree.nodes, mat.node_tree.links
shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
out = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
colour = shader.inputs["Base Color"].links[0].from_socket
ao, ramp, mix, em = (nodes.new(k) for k in ("ShaderNodeAmbientOcclusion", "ShaderNodeValToRGB", "ShaderNodeMix", "ShaderNodeEmission"))
ao.inputs["Distance"].default_value = .10
ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = .12, (.20, .15, .12, 1)
ramp.color_ramp.elements[1].position = .80
mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
mix.inputs[0].default_value = 1
links.new(ao.outputs["AO"], ramp.inputs[0])
links.new(colour, mix.inputs[6])
links.new(ramp.outputs[0], mix.inputs[7])
links.new(mix.outputs[2], em.inputs[0])
links.new(em.outputs[0], out.inputs[0])
img = bpy.data.images.new("ogreskull", 2048, 2048)
lm = bpy.data.materials.new("light")
lm.use_nodes = True
tex = lm.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = img
lm.node_tree.nodes.active = tex
light.data.materials.clear()
light.data.materials.append(lm)
scene.render.engine = "CYCLES"
scene.cycles.samples = 12
only(high, light)
bpy.ops.object.bake(type="EMIT", use_selected_to_active=True, cage_extrusion=.03, max_ray_distance=.08, margin=24)
p = np.empty(2048 * 2048 * 4, np.float32)
img.pixels.foreach_get(p)
p = p.reshape(2048, 2048, 4)
p[..., :3] = np.clip(p[..., :3] * (1.13, 1.15, 1.14), 0, 1)     # as pale as the horns beside it
for _ in range(40):                  # a ray that met nothing left a black blot: filled from beside it
    hole = p[..., :3].sum(2) < .03
    near = [np.roll(p[..., :3], d, a) for d in (-1, 1) for a in (0, 1)]
    full = [n.sum(2, keepdims=True) >= .03 for n in near]
    count = sum(f.astype(np.float32) for f in full)
    mend = hole & (count[..., 0] > 0)
    p[mend, :3] = (sum(n * f for n, f in zip(near, full)) / np.maximum(count, 1))[mend]
red = np.clip((p[..., 0] - 1.7 * p[..., 1] - .02) * 12, 0, 1)[..., None]     # Tripo painted embers on the bone: only dark hollows stay
p[..., :3] = p[..., :3] * (1 - red) + np.array((.085, .040, .030)) * (.75 + .5 * p[..., 1:2]) * red
q = round(2048 * STRIP)
y, x = np.mgrid[:q, :q]
r = np.clip(np.hypot(x - q / 2, y - q / 2) / (q / 2), 0, 1)[..., None]
p[-q:] = (.45, .02, .01, 1)
r = np.clip(r * 1.12 - .12, 0, 1) ** .62   # a small bright heart, dark at the edge
p[-q:, :q, :3] = np.array((1, .30, .07)) * (1 - r) + np.array((.30, .008, .004)) * r
img.pixels.foreach_set(p.ravel())
img.filepath_raw, img.file_format = str(OUT / "ogreskull.png"), "PNG"
img.save()

d, uv = light.data, light.data.uv_layers.active.data
nor = d.corner_normals
tri = np.array([[(*d.vertices[d.loops[i].vertex_index].co, *nor[i].vector, *uv[i].uv) for i in p.loop_indices] for p in d.polygons], np.float32)
ball = []                            # a small round ember deep in each eye hole
for c in EMBERS:
    ring = lambda i, j: Vector((math.sin(i * math.pi / 8) * math.cos(j * math.pi / 7), -math.cos(i * math.pi / 8), math.sin(i * math.pi / 8) * math.sin(j * math.pi / 7)))  # noqa: E731
    on = lambda v: (*(c + v * WIDE), *v, STRIP * (.5 + v.x * .42), 1 - STRIP * (.5 + v.z * .42))  # noqa: E731
    for i in range(4):
        for j in range(14):
            a_, b_, c_, d_ = ring(i, j), ring(i, j + 1), ring(i + 1, j + 1), ring(i + 1, j)
            for t in ((a_, c_, d_), (a_, b_, c_)):
                if (t[1] - t[0]).cross(t[2] - t[0]).length > 1e-6:
                    t = t if (t[1] - t[0]).cross(t[2] - t[0]).dot(sum(t, Vector())) > 0 else t[::-1]
                    ball.append([on(v) for v in t])
tri = np.concatenate([tri, np.array(ball, np.float32)])
np.savez_compressed(HERE / "ogre_skull.npz", t=tri)
print("LIGHT", len(tri), "triangles")

light.location.z = -1.15
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.color_type, scene.display.shading.light = "TEXTURE", "STUDIO"
scene.view_settings.view_transform = "Standard"
nodes.active = colour.node
scene.render.resolution_x, scene.render.resolution_y = 700, 1500
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
cam.data.type, cam.data.ortho_scale = "ORTHO", 2.3
scene.collection.objects.link(cam)
scene.camera = cam
for name, v in (("front", (0, -1, 0)), ("corner", (-.6, -1, .75)), ("left", (1, 0, 0)), ("back", (0, 1, 0))):
    v = Vector(v).normalized()
    cam.location, cam.rotation_euler = Vector((0, 0, -.08)) + v * 5, (-v).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(OUT / f"look-{name}.png")
    bpy.ops.render.render(write_still=True)
