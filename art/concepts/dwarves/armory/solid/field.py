"""Meadow, trodden mud and dwarves around the Armory (T362), from the Quarry (T344)."""
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix

SRC = Path.home() / "Projects/warlords/unreal/WarlordsSpike/SourceArt"  # not in git
SPOTS = [(-2.0, -8.0), (0.3, -7.6), (2.6, -8.6), (5.6, -6.6), (7.6, -3.0), (-6.2, -6.4), (-8.0, -1.0), (7.0, 4.6)]
rnd = random.Random(362)


# ---------- noise on arrays of points ----------
def hashed(i, seed):
    n = (i[..., 0] * 374761393 + i[..., 1] * 668265263 + i[..., 2] * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFFF) / 0xFFFFFF


TILT = np.array(Matrix.Rotation(.9, 3, "X") @ Matrix.Rotation(.7, 3, "Y") @ Matrix.Rotation(.5, 3, "Z")).T


def noise(p, seed=0):
    """Smooth value noise, 0 to 1, turned so that its cells never lie along the mine."""
    p = p @ TILT
    i = np.floor(p).astype(np.int64)
    f = p - i
    f = f * f * (3 - 2 * f)
    out = 0
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                w = np.abs(1 - x - f[..., 0]) * np.abs(1 - y - f[..., 1]) * np.abs(1 - z - f[..., 2])
                out = out + w * hashed(i + np.array([x, y, z]), seed)
    return out


def fbm(p, octaves=4, seed=0):
    return sum(noise(p * 2 ** o, seed + o) * .5 ** o for o in range(octaves)) / sum(.5 ** o for o in range(octaves))


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (np.asarray(b) - a) * np.asarray(t)[..., None]


# ---------- meshes ----------
def add(name, verts, faces, mat, col=None, parent=None, soft=True):
    mesh = bpy.data.meshes.new(name)
    if isinstance(faces, np.ndarray):  # large meshes: straight from the arrays, lists of points cost gigabytes
        n, k = faces.shape
        mesh.vertices.add(len(verts))
        mesh.vertices.foreach_set("co", np.asarray(verts, np.float32).ravel())
        mesh.loops.add(n * k)
        mesh.loops.foreach_set("vertex_index", faces.astype(np.int32).ravel())
        mesh.polygons.add(n)
        mesh.polygons.foreach_set("loop_start", np.arange(0, n * k, k, dtype=np.int32))
        mesh.update(calc_edges=True)
    else:
        mesh.from_pydata([tuple(v) for v in verts], [], faces)
    mesh.materials.append(mat)
    if col is not None:
        a = mesh.color_attributes.new("col", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.c_[col, np.ones(len(col))].astype(np.float32).ravel())
    if soft:
        mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
    o = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    return o


def grid_faces(rows, cols):
    """Quads of a tube of rows x cols points."""
    i = np.arange(rows - 1)[:, None] * cols
    j = np.arange(cols)[None]
    k = (j + 1) % cols
    return np.stack([i + j, i + k, i + cols + k, i + cols + j], -1).reshape(-1, 4)


# ---------- materials ----------
def material(name, rough=.8, metal=0.0, **inputs):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for k, v in inputs.items():
        b.inputs[k.replace("_", " ")].default_value = v
    return m, m.node_tree, b


def node(t, kind, **kw):
    n = t.nodes.new(kind)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def image(t, path, size, data=False, coord="Object"):
    """A texture laid from three sides, size metres wide."""
    n = node(t, "ShaderNodeTexImage", projection="BOX", projection_blend=.3)
    n.image = bpy.data.images.load(str(path), check_existing=True)
    if data:
        n.image.colorspace_settings.name = "Non-Color"
    m = node(t, "ShaderNodeMapping")
    m.inputs["Scale"].default_value = (1 / size,) * 3
    t.links.new(node(t, "ShaderNodeTexCoord").outputs[coord], m.inputs[0])
    t.links.new(m.outputs[0], n.inputs[0])
    return n


def blend(t, kind, fac, a, b):
    n = node(t, "ShaderNodeMix", data_type="RGBA", blend_type=kind)
    n.inputs[0].default_value = fac
    for s, v in ((6, a), (7, b)):
        if hasattr(v, "links"):
            t.links.new(v, n.inputs[s])
        else:
            n.inputs[s].default_value = v
    return n.outputs[2]


def bump(t, b, height, strength, distance):
    n = node(t, "ShaderNodeBump")
    n.inputs["Strength"].default_value = strength
    n.inputs["Distance"].default_value = distance
    t.links.new(height, n.inputs["Height"])
    t.links.new(n.outputs[0], b.inputs["Normal"])


def dwarves(media, spots=SPOTS, clips=None, turns=(2.9, 3.3, .4, -.9, -1.3, 2.2, 1.2, -2.0)):
    """`clips`: (GLB file, moment 0..1) of each one; Dwarf Infantry when not given."""
    DWARF = Path(media) / "art/dwarves/dwarf-infantry/animation"
    infantry = [("idle/v002/Idle.glb", .2), ("walk", .1), ("idle-shield/v002/IdleShield.glb", .4), ("walk", .35),
             ("idle/v002/Idle.glb", .7), ("walk", .6), ("idle-shield/v002/IdleShield.glb", .8), ("walk", .85)]
    walk = sorted((DWARF / "walk").glob("v*/*.glb"))[-1]
    for i, ((x, y), (clip, at)) in enumerate(zip(spots, clips or [(walk if c == "walk" else DWARF / c, at) for c, at in infantry])):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(clip))
        new = [o for o in bpy.data.objects if o not in before]
        rig = next(o for o in new if o.type == "ARMATURE")
        act = rig.animation_data.action if rig.animation_data else None
        lo, hi = act.frame_range if act else (1, 1)
        bpy.context.scene.frame_set(int(lo + (hi - lo) * at))
        deps = bpy.context.evaluated_depsgraph_get()
        root = bpy.data.objects.new(f"dwarf{i}", None)
        bpy.context.collection.objects.link(root)
        still, points = [], []
        for o in new:
            if o.type == "MESH" and not o.hide_render and len(o.data.polygons) > 100:
                e = o.evaluated_get(deps)
                mesh = bpy.data.meshes.new_from_object(e, depsgraph=deps)
                mesh.transform(e.matrix_world)
                s = bpy.data.objects.new("dwarf", mesh)
                bpy.context.collection.objects.link(s)
                s.parent = root
                still.append(s)
                points += [v.co.z for v in mesh.vertices]
        for o in new:
            bpy.data.objects.remove(o)
        low = min(points)
        k = 1.40 / (max(points) - low) if max(points) - low > .1 else 1
        root.scale = (k, k, k)
        root.location = (x, y, -low * k)
        root.rotation_euler.z = turns[i]


def battlefield(yard=(6.2, 9.0), door=(0.0, -6.2), to=(-15.0, -13.5), reach=17, tufts_of_grass=30000):
    """Grass, trodden mud up to the two distances of `yard`, and a path from the door to `to`.
    `reach`: half the width that has blades of grass, at y 0."""
    n = 800
    gx, gy = np.linspace(-32, 32, n), np.linspace(-16, 48, n)
    x, y = np.meshgrid(gx, gy)
    p = np.stack([x, y, np.zeros_like(x)], -1)
    # path from the steps to the lower left corner
    a, b = np.array(door), np.array(to)
    d = (b - a) / np.linalg.norm(b - a)
    along = (x - a[0]) * d[0] + (y - a[1]) * d[1]
    across = -(x - a[0]) * d[1] + (y - a[1]) * d[0] + .5 * np.sin(along * .35)
    on = smooth(-.8, .4, along)
    ruts = np.maximum(np.exp(-((across - .6) / .16) ** 2), np.exp(-((across + .6) / .16) ** 2)) * on
    path = np.exp(-(across / 1.25) ** 2) * on
    near = smooth(yard[1], yard[0], np.hypot(x, y + .6))
    mud = np.clip(np.maximum(near * .95, path) + (fbm(p * .55, 5, 501) - .56) * 1.7, 0, 1)
    z = (fbm(p * .5, 4, 502) - .5) * .10 * (1 - near) - ruts * .11 + (fbm(p * 3, 3, 503) - .5) * .05 * mud - .035
    i = np.arange(n * n).reshape(n, n)
    faces = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    m, t, bsdf = material("ground", .95)
    mask = node(t, "ShaderNodeVertexColor", layer_name="col")
    split = node(t, "ShaderNodeSeparateColor")
    t.links.new(mask.outputs[0], split.inputs[0])
    grass = image(t, SRC / "Terrain/Textures/T_Grass_A.png", 5.0)
    earth = image(t, SRC / "PolyHaven/dry_ground_rocks/dry_ground_rocks_diff_2k.jpg", 5.0)
    mixed = node(t, "ShaderNodeMix", data_type="RGBA")
    t.links.new(split.outputs[0], mixed.inputs[0])
    t.links.new(blend(t, "MULTIPLY", 1, grass.outputs[0], (.90, .94, .70, 1)), mixed.inputs[6])
    t.links.new(blend(t, "MULTIPLY", 1, earth.outputs[0], (.38, .33, .28, 1)), mixed.inputs[7])
    t.links.new(mixed.outputs[2], bsdf.inputs["Base Color"])
    g = node(t, "ShaderNodeRGBToBW")
    t.links.new(mixed.outputs[2], g.inputs[0])
    bump(t, bsdf, g.outputs[0], .6, .06)
    add("ground", np.stack([x, y, z], -1).reshape(-1, 3), faces, m, np.repeat(np.clip(mud * 1.25, 0, 1).reshape(-1, 1), 3, 1), None)
    # blades of grass where there is no mud
    blades, t, bsdf = material("blades", .8)
    info = node(t, "ShaderNodeObjectInfo")
    ramp = node(t, "ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (.075, .090, .028, 1), (.190, .185, .070, 1)
    t.links.new(info.outputs["Random"], ramp.inputs[0])
    t.links.new(ramp.outputs[0], bsdf.inputs["Base Color"])
    tufts = []
    for k in range(6):
        g, v, f = random.Random(k), [], []
        for _ in range(46):
            r, th = g.uniform(0, .20) , g.uniform(0, 6.283)
            bx, by, h = r * math.cos(th), r * math.sin(th), g.uniform(.05, .16)
            lx, ly, w = g.uniform(-.09, .09), g.uniform(-.09, .09), g.uniform(.005, .009)
            ww = g.uniform(0, 3.14)
            cx, cy = w * math.cos(ww), w * math.sin(ww)
            s = len(v)
            v += [(bx - cx, by - cy, 0), (bx + cx, by + cy, 0), (bx + lx * .4 + cx * .7, by + ly * .4 + cy * .7, h * .6), (bx + lx * .4 - cx * .7, by + ly * .4 - cy * .7, h * .6), (bx + lx, by + ly, h)]
            f += [(s, s + 1, s + 2, s + 3), (s + 3, s + 2, s + 4)]
        tufts.append(add("tuft", v, f, blades, None, None))
    spots = [[] for _ in tufts]
    while sum(map(len, spots)) < tufts_of_grass:
        ix, iy = rnd.randrange(n), rnd.randrange(n)
        if mud[iy, ix] < rnd.uniform(.02, .45) and abs(x[iy, ix]) < reach + .6 * max(0, y[iy, ix]) and y[iy, ix] < 40:
            rnd.choice(spots).append((x[iy, ix] + rnd.uniform(-.05, .05), y[iy, ix] + rnd.uniform(-.05, .05), z[iy, ix], rnd.uniform(0, 6.28), rnd.uniform(.8, 1.5)))
    for tuft, at in zip(tufts, spots):  # one small face for each tuft gives its place, turn and size
        v = [(px + k * .5 * math.cos(t + q), py + k * .5 * math.sin(t + q), pz) for px, py, pz, t, k in at for q in (.785, 2.356, 3.927, 5.498)]
        field = add("field", v, np.arange(len(v)).reshape(-1, 4), blades, None, None)
        field.instance_type, field.use_instance_faces_scale = "FACES", True
        field.instance_faces_scale = 1.41
        field.show_instancer_for_render = False
        tuft.parent = field
