"""The light walls (T592): one picture set for each wall and its meshes, finished and as a building site.

    blender -b --factory-startup -P make_light.py -- <textures> <out> <stone|wood|bone|elf> [pixels] [shape]

`shape` only counts. Writes mine_{color,orm,normal}.png, <Mesh>.glb and <Mesh>Site.glb (metres of the art);
the hours of each part travel in the second UV layer (start, end).
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
import kit  # noqa: E402
from kit import light_set  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
TEX, OUT, KIND = args[0], Path(args[1]) / args[2], args[2]
SIZE = int(args[3]) if len(args) > 3 else 4096
OUT.mkdir(parents=True, exist_ok=True)
kit.materials(TEX, KIND)
MESHES = kit.meshes(KIND)
charts = [p.piece for p in kit.PARTS.values()]
keep = {c.key: set(range(len(c.faces))) for c in charts}
for name, (done, site) in MESHES.items():
    print("MESH", name, sum(light_set.tris(p.part.piece) for p in done), "with site", sum(light_set.tris(p.part.piece) for p in done + site), flush=True)
if "shape" in args:
    sys.exit()
places = light_set.bake(charts, keep, OUT, SIZE)
MAT = light_set.material("mine", OUT)

K = np.arange(48) + .5
UP, TURN = np.sqrt(1 - K / 48), K * math.pi * (1 + 5 ** .5)
BALL = np.stack([np.sqrt(1 - UP * UP) * np.cos(TURN), np.sqrt(1 - UP * UP) * np.sin(TURN), UP], 1)


def tone(at, normal, tree):
    """How much sky a point sees: 1 in the open. What is nearer than 30 cm is in the picture already."""
    d = np.array(normal)
    x = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))
    x /= max(np.linalg.norm(x), 1e-9)
    near = 0
    for r in BALL @ np.stack([x, np.cross(d, x), d]):
        hit = tree.ray_cast(at, Vector(r), 1.6)
        near += 0 if hit[0] is None or hit[3] < .3 else (1 - hit[3] / 1.6) ** .8
    return 1 - .62 * min(1, max(0, near / len(BALL) - .06))


def export(name, items):
    V, F, UV, NO, WHEN = [], [], [], [], []
    for p in items:
        base, piece = len(V), p.part.piece
        rot = p.matrix.to_3x3().inverted_safe().transposed()
        V += [p.matrix @ v for v in piece.verts]
        flip = p.matrix.to_3x3().determinant() < 0
        for i, f in enumerate(piece.faces):
            uv, no = places[piece.key][i]
            order = range(len(f) - 1, -1, -1) if flip else range(len(f))
            F.append(tuple(base + f[k] for k in order))
            UV += [uv[k] for k in order]
            NO += [(rot @ Vector(no[k])).normalized() for k in order]
            WHEN += [(p.start, p.end)] * len(f)
    ground = [(-30, -30, -.03), (30, -30, -.03), (30, 30, -.03), (-30, 30, -.03)]
    # The shade is that of the finished piece: what is there only while it is built throws none.
    done = [i for i, w in zip(range(len(F)), [WHEN[k] for k in np.cumsum([0] + [len(f) for f in F])[:-1]]) if w[1] > 1.5]
    tree = BVHTree.FromPolygons([tuple(v) for v in V] + ground, [F[i] for i in done] + [tuple(range(len(V), len(V) + 4))])
    o = light_set.mesh_of(name, V, F)
    me = o.data
    me.materials.append(MAT)
    me.uv_layers.new(name="UVMap").uv.foreach_set("vector", np.array(UV, np.float32).ravel())
    me.uv_layers.new(name="When").uv.foreach_set("vector", np.array(WHEN, np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(F))
    me.normals_split_custom_set(NO)
    shade = np.ones((len(me.loops), 4), np.float32)
    for q in me.polygons:
        for i in q.loop_indices:
            if WHEN[i][1] > 1.5:
                shade[i, :3] = tone(me.vertices[me.loops[i].vertex_index].co.lerp(q.center, .14) + q.normal * .03, q.normal, tree)
            else:
                shade[i, :3] = .82
    c = me.color_attributes.new("Tone", "BYTE_COLOR", "CORNER")
    c.data.foreach_set("color", shade.ravel())
    me.color_attributes.active_color = c
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=str(OUT / f"{name}.glb"), use_selection=True, use_active_scene=True, export_format="GLB", export_tangents=True, export_image_format="JPEG", export_image_quality=90)
    q = np.array([tuple(v) for v in V])
    bpy.data.objects.remove(o)
    return {"triangles": sum(len(f) - 2 for f in F), "low": q.min(0).round(2).tolist(), "high": q.max(0).round(2).tolist()}


report = {}
for name, (done, site) in MESHES.items():
    report[name] = export(name, done)
    if name not in ("Leaf", "Brazier", "Merlon", "Steps", "Stub", "PostRubble", "GateRubble"):
        report[name + "Site"] = export(name + "Site", done + site)
(OUT / "report.json").write_text(json.dumps(report, indent=1))
print("MADE", json.dumps(report), flush=True)
