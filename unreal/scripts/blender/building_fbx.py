"""What every building needs on its way to Unreal: meshes with the hours of the work, simple shapes, FBX files.
Used by the export_*.py of the buildings. Runs in Blender.

Triangles are arrays [n][3][8]: place in metres of the art, normal, place on the picture."""
import math
import os

import bmesh
import bpy
import numpy as np


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.scale_length = 0.01


def faced(p):
    """The art looks to -Y; the rules of the game want the front at +X, which is +X here too."""
    p = np.asarray(p, float)
    return np.stack([-p[..., 1], p[..., 0], p[..., 2]], -1)


def to_object(name, t, scale, materials, slot=0, alpha=None, extra=()):
    """extra: more texture coordinates, one pair for each triangle [n][2] or for each corner [n][3][2]."""
    me = bpy.data.meshes.new(name)
    n = len(t)
    me.from_pydata((faced(t[..., :3]).reshape(-1, 3) * 100 * scale).tolist(), [], np.arange(3 * n).reshape(-1, 3).tolist(), shade_flat=False)
    me.uv_layers.new(name="UVMap").uv.foreach_set("vector", t[..., 6:8].astype(np.float32).ravel())
    for i, uv in enumerate(extra):
        uv = np.array(uv, np.float32)
        uv = uv.reshape(-1, 2) if uv.ndim == 3 else np.repeat(uv, 3, 0)
        uv[:, 1] = 1 - uv[:, 1]  # Unreal turns v round.
        me.uv_layers.new(name=f"Data{i + 1}").uv.foreach_set("vector", uv.ravel())
    tone = np.ones((3 * n, 4), np.float32)
    if alpha is not None:
        tone[:, 3] = np.repeat(alpha, 3)
    me.color_attributes.new("Tone", "BYTE_COLOR", "CORNER").data.foreach_set("color", tone.ravel())
    for m in materials:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", np.broadcast_to(slot, n).astype(np.int32))
    no = faced(t[..., 3:6]).reshape(-1, 3)
    me.normals_split_custom_set((no / np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-9)).tolist())
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def round_shape(x, y, low, high, n=12):
    """low, high: height and radius."""
    return [(x + r * math.sin(a), y - r * math.cos(a), z) for z, r in (low, high) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]


def box(low, high, top=None):
    """top: x and y of the upper face, when it is smaller."""
    (x0, y0, z0), (x1, y1, z1) = low, high
    u0, v0, u1, v1 = top or (x0, y0, x1, y1)
    return [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)]


def hulls(name, rings, scale):
    """Simple shapes: units walk round them and the mouse finds them. rings: corners of the foot, then those of the top."""
    out = []
    for i, co in enumerate(rings):
        n = len(co) // 2
        me = bpy.data.meshes.new("hull")
        me.from_pydata((faced(co) * 100 * scale).tolist(), [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)])
        out.append(bpy.data.objects.new(f"UCX_{name}_{i:02d}", me))
        bpy.context.scene.collection.objects.link(out[-1])
    return out


LOOKS = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z], float)


def wrapped(name, groups, scale=1):
    """Simple shapes, each the hull of the outermost corners of one group of points; a group too flat for one is left out."""
    out = []
    for q in groups:
        if len(q) < 4 or np.ptp(q[:, 2]) < .4:
            continue
        far = q[np.unique((q @ LOOKS.T).argmax(0))]
        bm = bmesh.new()
        for v in faced(far) * 100 * scale:
            bm.verts.new(v)
        made = bmesh.ops.convex_hull(bm, input=bm.verts)
        bmesh.ops.delete(bm, geom=list({v for v in (*made["geom_interior"], *made["geom_unused"]) if isinstance(v, bmesh.types.BMVert)}), context="VERTS")
        me = bpy.data.meshes.new("hull")
        bm.to_mesh(me)
        bm.free()
        out.append(bpy.data.objects.new(f"UCX_{name}_{len(out):02d}", me))
        bpy.context.scene.collection.objects.link(out[-1])
    return out


def write(folder, name, objects):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(folder, name + ".fbx"), use_selection=True, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE",
                             mesh_smooth_type="FACE", use_tspace=True, colors_type="LINEAR", path_mode="STRIP", bake_anim=False)
    for o in objects:
        bpy.data.objects.remove(o)


def finished(light, side):
    """The approved light model: triangles, and for each corner (kind, shade). side: the kind of what takes the colour of its side."""
    unit = bpy.context.scene.unit_settings
    keep, unit.scale_length = unit.scale_length, 1  # else it comes in centimetres
    bpy.ops.import_scene.gltf(filepath=light)
    unit.scale_length = keep
    rows, marks = [], []
    for o in [o for o in bpy.data.objects if o.type == "MESH"]:
        me = o.data
        me.calc_loop_triangles()
        turn = np.array(o.matrix_world)
        loops = np.array([t.loops for t in me.loop_triangles]).ravel()
        corner = np.array([l.vertex_index for l in me.loops])[loops]
        co = np.array([v.co for v in me.vertices])[corner] @ turn[:3, :3].T + turn[:3, 3]
        no = np.array([n.vector for n in me.corner_normals])[loops] @ turn[:3, :3].T
        uv = np.array([v.vector for v in me.uv_layers[0].uv])[loops]
        tone = me.color_attributes[0]
        tone = np.array([c.color[0] for c in tone.data])[corner if tone.domain == "POINT" else loops]
        team = np.repeat([me.materials[t.material_index].name.startswith("team") for t in me.loop_triangles], 3)
        rows.append(np.concatenate([co, no, uv], 1).reshape(-1, 3, 8))
        marks.append(np.stack([team * side, tone], 1).reshape(-1, 3, 2))
        bpy.data.objects.remove(o)
    return np.concatenate(rows), np.concatenate(marks)


def site(work, side, sets=False, hung=None):
    """Every piece of a going_up.py at its place, from the .npz of its make_going_up.py: triangles, and the four pairs of the work.
    sets: also which picture set (`pic`) each triangle uses. hung: the kind of what is of the side and hangs in the crane, if anything does."""
    d = dict(np.load(work))
    size = d["size"]
    first = np.cumsum(size) - size
    face = np.repeat(np.arange(len(size)), size - 2)
    k = np.arange(len(face)) - np.repeat(np.cumsum(size - 2) - (size - 2), size - 2)
    corner = np.stack([first[face], first[face] + k + 1, first[face] + k + 2], 1)
    t = np.concatenate([d["co"], d["no"], d["uv"]], 1)[corner]
    kind, team = d["kind"][corner], d["team"][face].astype(bool)
    assert not kind[team].any() or hung and set(np.unique(kind[team])) <= {0, 3}  # 3: the load of a crane
    own = np.where(kind[team] == 3, hung or side, side)
    kind[team] = own
    hours = np.stack([d["start"], np.minimum(d["end"], 2)], 1)[face]
    stay = np.where(d["leaves"], d["dur"], -d["dur"])[face]
    path = d["path"][corner]
    more = np.stack([path[..., 2], np.repeat(stay[:, None], 3, 1)], -1)
    mark = np.stack([kind, d["tone"][corner]], -1)
    big = np.linalg.norm(np.cross(t[:, 1, :3] - t[:, 0, :3], t[:, 2, :3] - t[:, 0, :3]), axis=1) > 1e-7
    out = t[big], [x[big] for x in (hours, path[..., :2], more, mark)]
    return (*out, d["pic"][face][big]) if sets else out
