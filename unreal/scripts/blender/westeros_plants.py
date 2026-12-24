"""Light plants for the War for Westeros map (T269) out of Poly Haven's scans.
  blender -b --python westeros_plants.py -- <PolyHaven dir> <out-dir> <name>
A scanned bush has up to half a million triangles. Here cards with a whole spray
of leaves each (make_leaf_sprays.py) stand where the scan had its leaves, so the
crown keeps its shape; the wood is simplified. Three levels of detail, <name>_LOD<n>.fbx. As in quiet_trees.py the
normals point out of the crown and vertex colour red says how open to the sky a
point is, so a plant is lit as one body and its leaves do not sparkle.
"""
import math
import os
import random
import sys

import bpy
import numpy as np

src, out, only = sys.argv[sys.argv.index("--") + 1:][:3]
os.makedirs(out, exist_ok=True)
FIR = only.startswith("Fir")
# name: file, object, height in metres in the game, sprays per level (or triangles of leaves when the
# last number is 0), triangles of wood per level, length of a spray in metres
PLANTS = {
    "Crooked": ("island_tree_02", "island_tree_02_LOD0", 6.2, (850, 330, 120), (3000, 900, 250), 1.05),
    "Cypress_A": ("othonna_cerarioides", "othonna_cerarioides_a_LOD0", 6.0, (620, 240, 90), (300, 120, 40), 0.85),
    "Cypress_B": ("othonna_cerarioides", "othonna_cerarioides_b_LOD0", 5.0, (480, 190, 70), (300, 120, 40), 0.80),
    "Cypress_C": ("othonna_cerarioides", "othonna_cerarioides_d_LOD0", 2.6, (220, 90, 36), (150, 60, 30), 0.60),
    "Thorn_A": ("searsia_burchellii", "searsia_burchellii_large_LOD0", 5.2, (1000, 380, 140), (2600, 800, 220), 1.0),
    "Thorn_B": ("searsia_burchellii", "searsia_burchellii_medium_LOD0", 3.6, (650, 250, 95), (1800, 600, 160), 0.8),
    "Thorn_C": ("searsia_burchellii", "searsia_burchellii_small_LOD0", 1.7, (260, 110, 45), (500, 200, 60), 0.55),
    "Fir_A": ("fir_tree_01", "fir_tree_01_a_LOD0", 9.6, (860, 320, 120), (900, 260, 70), 1.15),
    "Fir_B": ("fir_tree_01", "fir_tree_01_b_LOD0", 7.8, (700, 270, 100), (900, 260, 70), 1.10),
    "Fir_D": ("fir_sapling_medium", "fir_sapling_medium_a_LOD0", 5.6, (600, 230, 85), (600, 200, 60), 1.0),
    "Fir_E": ("fir_sapling_medium", "fir_sapling_medium_c_LOD0", 2.8, (260, 110, 45), (300, 120, 40), 0.62),
    "Bush_A": ("searsia_lucida", "searsia_lucida_a_LOD0", 2.4, (380, 150, 60), (600, 250, 80), 0.62),
    "Bush_B": ("searsia_lucida", "searsia_lucida_c_LOD0", 1.6, (260, 110, 45), (500, 200, 60), 0.50),
    "Heath_A": ("wild_rooibos_bush", "wild_rooibos_bush_a", 0.80, (120, 56, 28), (200, 80, 30), 0.52),
    "Heath_B": ("wild_rooibos_bush", "wild_rooibos_bush_b", 0.62, (76, 40, 22), (150, 60, 30), 0.46),
    "Quiver_A": ("quiver_tree_01", "quiver_tree_01_LOD0", 5.4, (7000, 2600, 900), (1500, 500, 140), 0),
    "Quiver_B": ("quiver_tree_02", "quiver_tree_02_LOD0", 3.6, (9000, 3200, 1100), (9000, 3200, 1100), 0),
    "Fern": ("fern_02", "fern_02_b", 0.7, (1192, 1192, 1192), (1, 1, 1), 0),
}


def triangles(o, keep_leaves):
    """Vertices, triangles and corner uvs of the leaf or of the wood part."""
    m = o.data
    leafy = [any(k in s.name for k in ("leaves", "leaf", "twig", "fern", "quiver_tree_02")) and "branches" not in s.name for s in m.materials]
    m.calc_loop_triangles()
    n = len(m.loop_triangles)
    tri, loops, mat = np.empty(n * 3, int), np.empty(n * 3, int), np.empty(n, int)
    m.loop_triangles.foreach_get("vertices", tri)
    m.loop_triangles.foreach_get("loops", loops)
    m.loop_triangles.foreach_get("material_index", mat)
    v, uv = np.empty(len(m.vertices) * 3), np.empty(len(m.loops) * 2)
    m.vertices.foreach_get("co", v)
    if m.uv_layers:
        m.uv_layers[0].data.foreach_get("uv", uv)
    else:  # the firs came without: bark laid round the trunk
        corners = np.empty(len(m.loops), int)
        m.loops.foreach_get("vertex_index", corners)
        at = v.reshape(-1, 3)[corners]
        uv = np.column_stack((np.arctan2(at[:, 1], at[:, 0]) / math.pi, at[:, 2] / 2)).ravel()
    pick = np.array(leafy)[mat] == keep_leaves
    return v.reshape(-1, 3), tri.reshape(-1, 3)[pick], uv.reshape(-1, 2)[loops].reshape(-1, 3, 2)[pick]


def islands(count, tri):
    """A number for each triangle: the same for all that hang together."""
    label = np.arange(count)
    while True:
        low = label[tri].min(1)
        new = label.copy()
        for k in range(3):
            np.minimum.at(new, tri[:, k], low)
        new = new[new]
        if (new == label).all():
            return label[tri[:, 0]]
        label = new


def sprays(v, tri, count, long, lod, middle, reach):
    """Bent cards spread evenly over the places of the scanned leaves."""
    rng = np.random.default_rng(11)
    spots = v[tri].mean(1)
    spots = spots[rng.permutation(len(spots))[:6000]]
    if FIR:  # boughs down to the ground, as the reference's trees at the edge of a wood, and a pointed top
        low = np.percentile(spots[:, 2], 3)
        spots[:, 2] = np.maximum(height * (0.10 + 0.88 * (spots[:, 2] - low) / (height - low)), 0.06 * height)
        side, t = spots[:, :2] - middle[:2], spots[:, 2] / height
        far = np.linalg.norm(side, axis=1)
        most = reach[:2].mean() * 1.75 * np.clip(1 - t, 0, 1) ** 0.85 + 0.05
        spots[:, :2] = middle[:2] + side * np.minimum(1, most / np.maximum(far, 1e-3))[:, None]
    # The next place is always the one farthest from those taken; half of them near the outside.
    gap = np.full(len(spots), 1e9)
    weight = 0.55 + 0.45 * np.clip(np.linalg.norm((spots - middle) / reach, axis=1), 0, 1)
    chosen, k = [], int(rng.integers(len(spots)))
    for _ in range(min(count, len(spots))):
        chosen.append(spots[k])
        gap = np.minimum(gap, np.linalg.norm(spots - spots[k], axis=1))
        k = int((gap * weight).argmax())
    long = long * (1, 1.42, 2.05)[lod]
    corner, uvs = [], []
    for p in chosen:
        out_of = (p - middle) / reach
        if FIR:  # branches go straight out from the trunk and hang; the top ones rise
            out_of = np.array((p[0] - middle[0], p[1] - middle[1], 0))
            t = p[2] / height
            tier = 0.065 * height  # boughs lie in tiers with shade between
            p = np.array((p[0], p[1], (np.round(p[2] / tier) + rng.normal(0, 0.10)) * tier))
            ahead = out_of / max(np.linalg.norm(out_of), 1e-3) + rng.normal(0, 0.22, 3) + (0, 0, -0.42 + 2.2 * t ** 4)
        else:
            ahead = out_of / max(np.linalg.norm(out_of), 1e-3) * 0.9 + rng.normal(0, 0.55, 3) + (0, 0, 1.3 if "Heath" in only else 0.35)
        ahead /= np.linalg.norm(ahead)
        face = np.array((0, 0, 1.0)) + rng.normal(0, 0.30 if FIR else 0.55, 3) + out_of * (0.0 if FIR else 0.5)
        across = np.cross(ahead, face)
        across /= max(np.linalg.norm(across), 1e-3)
        up = np.cross(across, ahead)
        size = long * rng.uniform(0.75, 1.2) * (max(1.2 - 0.85 * p[2] / height, 0.35) if FIR else 1)
        u0, v0 = rng.integers(2) * 0.5, rng.integers(2) * 0.5
        foot = p - ahead * size * (0.80 if FIR else 0.55)
        row = [[(foot + ahead * size * t + across * size * x + up * size * (0.10 * math.sin(t * math.pi) - 0.16 * abs(x)),
                 (u0 + 0.25 + 0.49 * x, v0 + 0.005 + 0.49 * t)) for x in (-0.5, 0, 0.5)] for t in ((0, 0.5, 1) if lod == 0 else (0, 1))]
        for a, b in zip(row, row[1:]):
            for c in (0, 1):
                q = a[c], a[c + 1], b[c + 1], b[c]
                for i in ((0, 1, 2), (0, 2, 3)):
                    corner.append([q[j][0] for j in i])
                    uvs.append([q[j][1] for j in i])
    if FIR:  # the tip: two upright cards
        tall = 0.13 * height
        for a in (0.4, 0.4 + math.pi / 2):
            d = np.array((math.cos(a), math.sin(a), 0)) * tall * 0.24
            top = np.array((middle[0], middle[1], height * 1.02 - tall))
            q = [(top + d * x + (0, 0, tall * y), (0.25 + 0.22 * x, 0.30 + 0.69 * y)) for x, y in ((-1, 0), (1, 0), (0.12, 1), (-0.12, 1))]
            for i in ((0, 1, 2), (0, 2, 3)):
                corner.append([q[j][0] for j in i])
                uvs.append([q[j][1] for j in i])
    return np.array(corner), np.array(uvs)


def fewer(v, tri, uv, budget):
    """Large leaves are simplified, not left out."""
    if len(tri) <= budget:
        return v[tri], uv
    return simplify(v, tri, uv, budget)


def wood(o, budget):
    v, tri, uv = triangles(o, False)
    if not len(tri):
        return np.empty((0, 3, 3)), np.empty((0, 3, 2))
    # Loose twigs do not simplify: the smallest go first, down to twice the budget.
    names, inverse, size = np.unique(islands(len(v), tri), return_inverse=True, return_counts=True)
    ends = [v[tri[inverse == k]].reshape(-1, 3) for k in range(len(names))] if len(names) < 4000 else None
    long = np.array([np.ptp(e, axis=0).max() for e in ends]) if ends else size
    rank = np.argsort(-long)
    kept = np.zeros(len(names), bool)
    kept[rank[:max(1, min(np.searchsorted(np.cumsum(np.minimum(size[rank], budget / 3)), budget * 1.0), budget // 8))]] = True
    tri, uv = tri[kept[inverse]], uv[kept[inverse]]
    return simplify(v, tri, uv, budget)


def simplify(v, tri, uv, budget):
    used, back = np.unique(tri, return_inverse=True)
    me = bpy.data.meshes.new("part")
    me.from_pydata(v[used].tolist(), [], back.reshape(-1, 3).tolist())
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.ravel())
    w = bpy.data.objects.new("part", me)
    bpy.context.collection.objects.link(w)
    w.modifiers.new("d", "DECIMATE").ratio = min(1.0, budget / len(tri))
    done = w.evaluated_get(bpy.context.evaluated_depsgraph_get())
    done.data.materials.append(bpy.data.materials.get("bark") or bpy.data.materials.new("bark"))
    v, tri, uv = triangles(done, False)
    corner = v[tri]
    bpy.data.objects.remove(w)
    return corner, uv


def export(name, lod, leaf, leaf_uv, stem, stem_uv, middle, reach):
    corner = np.concatenate((leaf, stem))
    uv = np.concatenate((leaf_uv, stem_uv))
    flat = corner.reshape(-1, 3)
    away = (flat - middle) / reach
    if FIR:  # a cone, not a ball
        t = np.clip(flat[:, 2] / height, 0, 1)
        away = np.column_stack(((flat[:, :2] - middle[:2]) / (reach[:2].mean() * (1 - t) + 0.25)[:, None], t))
    out_of = away + (0, 0, 0.35)
    # Wood: straight out from its axis is near enough at this distance.
    out_of /= np.maximum(np.linalg.norm(out_of, axis=1, keepdims=True), 1e-6)
    sky = np.clip(0.34 + 0.42 * np.linalg.norm(away[:, :2], axis=1) + 0.28 * away[:, 2], 0.30, 1) if FIR else np.clip(0.42 + 0.48 * np.linalg.norm(away, axis=1) ** 1.5 + 0.22 * away[:, 2], 0.32, 1)
    me = bpy.data.meshes.new(name)
    me.from_pydata((flat * 100).tolist(), [], np.arange(len(flat)).reshape(-1, 3).tolist())
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.ravel())
    me.color_attributes.new("Col", "BYTE_COLOR", "CORNER").data.foreach_set(
        "color_srgb", np.stack((sky, sky, sky, np.ones_like(sky)), 1).ravel())
    for m in ("bark", "leaf"):
        me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    me.polygons.foreach_set("material_index", [1] * len(leaf) + [0] * len(stem))
    me.polygons.foreach_set("use_smooth", [True] * len(corner))
    me.normals_split_custom_set(out_of.tolist())
    o = bpy.data.objects.new(f"{name}_LOD{lod}", me)
    bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    # Corners that share place, uv and normal are one vertex again.
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=0.02, use_sharp_edge_from_normals=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, f"{o.name}.fbx"), use_selection=True, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_NONE", mesh_smooth_type="OFF", colors_type="LINEAR", bake_anim=False)
    bpy.data.objects.remove(o)
    return len(corner)


def agave():
    """A rosette of stiff, hollow leaves; made here, no scan."""
    for lod, (count, parts) in enumerate(((34, 5), (24, 3), (14, 2))):
        rng, corner, uvs = np.random.default_rng(3), [], []
        for k in range(count):
            t = k / count  # 0 outer and flat, 1 inner and upright
            a, rise = k * 2.39996, math.radians(12 + 66 * t + rng.uniform(-6, 6))
            long, half = (0.95 - 0.35 * t) * rng.uniform(0.85, 1.1), 0.075 * (1.25 if lod == 2 else 1)
            ahead, across = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
            row = []
            for s in range(parts + 1):
                x = s / parts
                bend = rise - 0.55 * x * x
                mid = ahead * long * x * math.cos(bend) + (0, 0, long * x * math.sin(bend) + 0.05)
                w = half * (1 - x) ** 0.55 * (0.7 + 1.1 * x * (1 - x) * 2)
                up = np.array((0, 0, w * 0.55))
                row.append([(mid - across * w + up, (0.1, x)), (mid, (0.5, x)), (mid + across * w + up, (0.9, x))])
            for s in range(parts):
                for c in (0, 1):
                    q = row[s][c], row[s][c + 1], row[s + 1][c + 1], row[s + 1][c]
                    for i in ((0, 1, 2), (0, 2, 3)):
                        corner.append([q[j][0] for j in i])
                        uvs.append([q[j][1] for j in i])
        none = np.empty((0, 3, 3)), np.empty((0, 3, 2))
        export("Agave", lod, np.array(corner), np.array(uvs), *none, np.array((0, 0, 0.1)), np.array((0.9, 0.9, 0.8)))
    print("INFO Agave")


if only == "Agave":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system, bpy.context.scene.unit_settings.scale_length = "METRIC", 0.01
    agave()
    sys.exit(0)
file, part, height, leaves, stems, long = PLANTS[only]
bpy.ops.wm.read_factory_settings(use_empty=True)
path = f"{src}/{file}/{file}.fbx"
if not os.path.exists(path):
    path = next(os.path.join(f"{src}/{file}", f) for f in os.listdir(f"{src}/{file}") if f.endswith(".fbx"))
bpy.ops.import_scene.fbx(filepath=path)
scene = bpy.context.scene
scene.unit_settings.system, scene.unit_settings.scale_length = "METRIC", 0.01
thing = bpy.data.objects[part]
for other in list(bpy.data.objects):
    if other is not thing:
        bpy.data.objects.remove(other)
thing.parent = None
thing.location = (0, 0, 0)
bpy.context.view_layer.objects.active = thing
thing.select_set(True)
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
grow = height / thing.dimensions.z
thing.scale = (grow,) * 3
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
v, tri, uv = triangles(thing, True)
low, high = np.percentile(v[tri].reshape(-1, 3), (3, 97), axis=0)
middle, reach = (low + high) / 2, np.maximum((high - low) / 2, 0.05)
middle[2] -= 0.25 * reach[2]
made = []
for lod in range(3):
    leaf, leaf_uv = sprays(v, tri, leaves[lod], long, lod, middle, reach) if long else fewer(v, tri, uv, leaves[lod])
    made.append(export(only, lod, leaf, leaf_uv, *wood(thing, stems[lod]), middle, reach))
print(f"INFO {only}: triangles {made}")
