"""Build the quiet trees: light, dark conifers after War for Westeros (T263).
  blender -b --python quiet_trees.py -- <out-dir>
A trunk and whorls of drooping branches, each a bent card with the picture of
make_pine_branches.py. Three levels of detail per tree, <name>_LOD<n>.fbx.
Normals point out of the crown, so a tree is lit as one body and not leaf by
leaf. Vertex colour red: how open to the sky (dark at the trunk and low down).
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out, exist_ok=True)
# metres. bare: part of the height without branches; thin: share of half bare branches; gap: between whorls
TREES = {
    "Pine_Tall": dict(height=15.0, radius=2.3, bare=0.10, thin=0.10, gap=0.50, each=7, seed=1),
    "Pine_Mid": dict(height=11.5, radius=2.1, bare=0.07, thin=0.08, gap=0.46, each=7, seed=2),
    "Pine_Young": dict(height=6.5, radius=1.6, bare=0.03, thin=0.0, gap=0.40, each=6, seed=3),
    "Pine_Old": dict(height=14.0, radius=2.5, bare=0.36, thin=0.40, gap=0.62, each=6, seed=4),
    "Pine_Dead": dict(height=11.0, radius=1.7, bare=0.22, thin=1.0, gap=0.85, each=4, seed=5),
}
# parts along a branch, share of the whorls kept, how much wider the cards, trunk sides
LODS = [(4, 1.0, 1.0, 8), (2, 1.0, 1.0, 6), (1, 0.8, 1.2, 4)]


def build(name, height, radius, bare, thin, gap, each, seed, lod):
    parts, keep, wide, sides = LODS[lod]
    rng = random.Random(seed)
    lean = Vector((rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02), 0))
    verts, faces, uvs, normals, opened, mats = [], [], [], [], [], []

    def point(p, uv, n, o):
        verts.append(p * 100)
        uvs.append(uv)
        normals.append(n.normalized())
        opened.append(o)
        return len(verts) - 1

    def axis(z):
        return Vector((lean.x * z, lean.y * z, z))

    def crown(p, up=0.45):
        t = p.z / height
        away = Vector((p.x, p.y, 0)) - Vector((lean.x * p.z, lean.y * p.z, 0))
        return away / max(0.3, radius * (1 - t) + 0.2) + Vector((0, 0, up + 0.6 * t))

    rings = [0, 0.03, 0.35, 0.7, 1] if lod < 2 else [0, 1]
    thick = 0.012 * height + 0.05
    first = len(verts)
    for t in rings:
        r = max(0.015, thick * (1 - t) * (1.5 if t == 0 else 1))
        for k in range(sides + 1):
            a = math.tau * k / sides
            d = Vector((math.cos(a), math.sin(a), 0))
            point(axis(t * height - (0.4 if t == 0 else 0)) + d * r, (k / sides * 2, t * height / 2), d, 0.55 + 0.45 * t)
    for i in range(len(rings) - 1):
        for k in range(sides):
            a = first + i * (sides + 1) + k
            faces.append((a, a + 1, a + sides + 2, a + sides + 1))
            mats.append(0)

    z, turn = height * bare, 0.0
    while z < height * 0.97:
        t = (z / height - bare) / (1 - bare)
        reach = radius * (0.72 + 0.28 * min(1, t / 0.12)) * (1 - t) ** 0.8 + 0.25
        many = max(3, round(each * (0.55 + 0.45 * (1 - t))))
        kept = rng.random() < keep
        turn += 2.4
        for k in range(many):
            a = turn + math.tau * k / many + rng.uniform(-0.3, 0.3)
            long, dz = reach * rng.uniform(0.72, 1.18), rng.uniform(-0.5, 0.5) * gap
            rise = math.radians(-14 + 50 * t ** 1.5 + rng.uniform(-7, 7))
            poor = rng.random() < thin
            if not kept:
                continue
            half = long * 0.29 * wide + 0.06
            ahead, across = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            u0, row = (0.5 if poor else 0.0), []
            for s in range(parts + 1):
                v = s / parts
                # Out, then down by its own weight, the tip lifting a little.
                mid = axis(z + dz) + ahead * long * v * math.cos(rise) + Vector((0, 0, long * (v * math.sin(rise) - 0.16 * math.sin(v * math.pi * 0.8))))
                o = 0.30 + 0.70 * (0.65 * v + 0.35 * t)
                ids = []
                for side in (-1, 0, 1):
                    p = mid + across * side * half + Vector((0, 0, -0.34 * half * abs(side)))
                    ids.append(point(p, (u0 + 0.25 + side * 0.245, 0.005 + 0.99 * v), crown(p), o))
                row.append(ids)
            for s in range(parts):
                for c in (0, 1):
                    faces.append((row[s][c], row[s][c + 1], row[s + 1][c + 1], row[s + 1][c]))
                    mats.append(1)
        z += gap * (1 - 0.45 * t) * rng.uniform(0.8, 1.2)
    tall = min(1.3, height * 0.12)
    for a in ((0.3, 0.3 + math.pi / 2) if lod < 2 else (0.3,)):  # the tip
        d = Vector((math.cos(a), math.sin(a), 0)) * tall * 0.27
        base, u0 = axis(height * 0.94), 0.5 if thin == 1 else 0.0
        ids = [point(base + d * x + Vector((0, 0, y * tall)), (u0 + 0.25 + x * 0.24, 0.35 + 0.64 * y), Vector((d.x * x, d.y * x, 0.7)), 1.0)
               for x, y in ((-1, 0), (1, 0), (1, 1), (-1, 1))]
        faces.append(tuple(ids))
        mats.append(1)

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    layer = mesh.uv_layers.new(name="UVMap")
    colour = mesh.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    for loop in mesh.loops:
        layer.data[loop.index].uv = uvs[loop.vertex_index]
        o = opened[loop.vertex_index]
        colour.data[loop.index].color_srgb = (o, o, o, 1)
    for m in ("bark", "needles"):
        mesh.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    mesh.polygons.foreach_set("material_index", mats)
    mesh.polygons.foreach_set("use_smooth", [True] * len(faces))
    mesh.normals_split_custom_set_from_vertices(normals)
    return bpy.data.objects.new(name, mesh)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system = "METRIC"
bpy.context.scene.unit_settings.scale_length = 0.01
for name, spec in TREES.items():
    count = []
    for lod in range(len(LODS)):
        o = build(f"{name}_LOD{lod}", lod=lod, **spec)
        bpy.context.collection.objects.link(o)
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        o.data.calc_loop_triangles()
        count.append(len(o.data.loop_triangles))
        bpy.ops.export_scene.fbx(filepath=os.path.join(out, f"{o.name}.fbx"), use_selection=True, apply_unit_scale=True,
                                 apply_scale_options="FBX_SCALE_NONE", mesh_smooth_type="OFF", colors_type="LINEAR", bake_anim=False)
        bpy.data.objects.remove(o)
    print(f"INFO {name}: triangles {count}")
