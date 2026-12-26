"""High detail Dwarf Workshop: the solid of its approved sides with its materials baked (T443).

    blender -b --factory-startup --python-exit-code 1 -P make_high.py -- <out dir> <walls|iron|small> [pixels]
    blender -b --factory-startup --python-exit-code 1 -P make_high.py -- <out dir> join

The three parts, each with its own picture set, are separate runs; `join` writes workshop-high.glb: metres, front -Y,
ground 0. Only the source of the detail and the model to compare with. The turned walls leave out rows and columns
here and the shells of the dome lose three points of four, to keep the file small; their pictures are baked from all
the points. The racks are loose props and not in it. After ../foundry/make_high.py.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "tower-dwarf")]
import baking

args = sys.argv[sys.argv.index("--") + 1:]
OUT, PART, SIZE = Path(args[0]), args[1], int(args[2]) if len(args) > 2 else 4096
OUT.mkdir(parents=True, exist_ok=True)
PARTS = ("walls", "iron", "small")
WALLS = {"wall": (2, 2), "inside": (3, 2), "roll": (2, 3), "step": (1, 3)}  # one row and one column of so many
IRON = ("front-shell", "back-shell", "pipe", "mouth", "band", "rivets")
if PART == "join":
    for part in PARTS:
        with bpy.data.libraries.load(str(OUT / f"{part}.blend")) as (_, to):
            to.objects = ["high-" + part]
        o = to.objects[0]
        bpy.context.scene.collection.objects.link(o)
        o.data.materials.clear()
        o.data.materials.append(baking.material("workshop-" + part, OUT / f"{part}"))
        o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.context.scene.objects:
        o.select_set(o.name.startswith("high-"))
    print("TRIANGLES", sum(len(p.vertices) - 2 for o in bpy.context.selected_objects for p in o.data.polygons))
    bpy.ops.export_scene.gltf(filepath=str(OUT / "workshop-high.glb"), use_selection=True, export_format="GLB", export_image_format="JPEG", export_image_quality=90)
    print("DONE join")
    raise SystemExit

import pieces  # noqa: E402


kind_of = lambda o: o.name.split(".")[0]  # noqa: E731


def thin(o, dj, di):
    """The same grid with fewer rows and columns; every value of a point goes along."""
    me = pieces.CLOSED.get(o, o.data)  # with its window: the grid is whole
    n = {"inside": 481, "step": 1201}.get(kind_of(o), 901)
    rows = len(me.vertices) // n
    some = lambda count, step: sorted({*range(0, count, step), count - 1})  # noqa: E731
    cols, js = some(n, di), some(rows, dj)
    pick = (np.array(js)[:, None] * n + np.array(cols)[None]).ravel()
    w = len(cols)
    print("thin", o.name, rows, "x", n, "->", len(js), "x", w, flush=True)
    new = bpy.data.meshes.new(o.name)
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    new.from_pydata(co.reshape(-1, 3)[pick].tolist(), [], [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(js) - 1) for i in range(w - 1)])
    new.polygons.foreach_set("use_smooth", [True] * len(new.polygons))
    new.set_sharp_from_angle(angle=math.radians(50))
    for a in me.attributes:
        if a.domain == "POINT" and a.name != "position" and a.data_type in ("FLOAT", "FLOAT_VECTOR"):
            key, k = ("vector", 3) if a.data_type == "FLOAT_VECTOR" else ("value", 1)
            v = np.empty(len(me.vertices) * k, np.float32)
            a.data.foreach_get(key, v)
            new.attributes.new(a.name, a.data_type, "POINT").data.foreach_set(key, v.reshape(-1, k)[pick].ravel())
    new.materials.append(me.materials[0])
    o.data = new
    if o in pieces.CLOSED:
        window(o)
    pieces.look_out(o)


def window(o):
    """As open_window() of character.py."""
    C, b = sys.modules["workshop"], bmesh.new()
    b.from_mesh(o.data)
    turn = lambda c: (math.atan2(c.x, -c.y) - math.radians(C.WINDOW) + math.pi) % math.tau - math.pi  # noqa: E731
    bmesh.ops.delete(b, geom=[f for f in b.faces for c in [f.calc_center_median() - C.HOME] if C.in_window(turn(c) * 2.92, c.z)], context="FACES")
    b.to_mesh(o.data)
    b.free()


pieces.load(site=False)
baking.face_out = lambda me, name: None  # pieces.py has done it
high = [o for o in pieces.WHOLE if not o["part"].startswith("rack")]
part_of = lambda o: "walls" if kind_of(o) in WALLS else "iron" if kind_of(o) in IRON else "small"  # noqa: E731
full = {}  # the walls with all their points
for o in high:
    if part_of(o) == "walls" or "shell" in kind_of(o):
        if PART == part_of(o):
            full[o] = o.copy()
            bpy.context.scene.collection.objects.link(full[o])
        if part_of(o) == "walls":
            thin(o, *WALLS[kind_of(o)])
        else:
            o.modifiers.new("fewer", "DECIMATE").ratio = .25
objects = [o for o in high if part_of(o) == PART]
print(PART, len(objects), "pieces", flush=True)
for o in bpy.context.scene.objects:  # neighbours stay: the dirt in corners comes from them
    o.hide_render = o not in high or o in objects
source = None
if full:
    source, mats = baking.one_mesh([(full.get(x, x), Matrix()) for x in objects], "source")
o, own = baking.one_mesh([(x, Matrix()) for x in objects], "high-" + PART)
if source:
    target = bpy.data.materials.new("target")
    target.use_nodes = True
    target.node_tree.nodes.new("ShaderNodeTexImage").name = "target"
    o.data.materials.clear()
    o.data.materials.append(target)
    o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
else:
    mats = own
for x in [*objects, *full.values()]:  # joined: only its neighbours are needed from here on
    bpy.data.objects.remove(x)
for m in [m for m in bpy.data.meshes if not m.users]:
    bpy.data.meshes.remove(m)
o.name = o.data.name = "high-" + PART
o.hide_render = False
o.data.uv_layers.active = o.data.uv_layers.new(name="UVMap")
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0004)
bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.object.select_all(action="DESELECT")
o.select_set(True)
bpy.context.view_layer.objects.active = o
b = baking.ready()
b.margin = 6
if source:
    source.hide_render = False
    source.select_set(True)
    b.use_selected_to_active, b.cage_extrusion, b.max_ray_distance = True, .05, .30
for kind in baking.KINDS:
    im = baking.picture(f"{PART}_{kind}", kind, SIZE)
    baking.show(mats, kind)
    for m in [target] if source else mats:
        m.node_tree.nodes["target"].image = im
        m.node_tree.nodes.active = m.node_tree.nodes["target"]
    baking.bake(kind)
    baking.save(im, OUT / f"{PART}_{kind}.png", kind)
o.data.materials.clear()
for a in [a.name for a in o.data.attributes if a.name in ("place", "metres", "height", "below", "grain", "tone", "up", "rust", "edge", "crease", "rim")]:
    o.data.attributes.remove(o.data.attributes[a])
bpy.data.libraries.write(str(OUT / f"{PART}.blend"), {o}, fake_user=True)
print("DONE", PART)
