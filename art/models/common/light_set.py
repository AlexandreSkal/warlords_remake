"""One picture set and the light models of a building and its stages, from loose pieces (T357).

For the buildings whose solid is painted on its points (character.py of the Crystal Mine and the
Quarry); those written with solid.py use light_solid.py. The building script makes a Piece for every
light shape and says where it stands in each stage; `seen` leaves out hidden faces, `bake` draws the one
picture set, `export` writes a GLB with the materials `mine` and `team` (the owner's colour as a factor)
and the shade of the pieces on each other in the vertex colour `Tone`.
"""
import json
import math
import multiprocessing
import os
import random
import struct
import time

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

PAINT = .62  # the grey the owner's colour is painted on
CELL = 7.0


class Piece:
    """A light shape in the space of its object. `high`: (object, matrix) of the detail. `like`: a Piece
    with the same faces whose place on the picture it uses. `flat`: a drawing in metres for each face."""
    def __init__(self, key, verts, faces, high=(), team=False, flat=None, soft=True, like=None):
        self.key, self.verts, self.faces, self.high = key, [Vector(v) for v in verts], [tuple(f) for f in faces], list(high)
        self.team, self.flat, self.soft, self.like = team, flat, soft, like


def tris(piece, keep=None):
    return sum(len(f) - 2 for i, f in enumerate(piece.faces) if keep is None or i in keep)


def tree_of(placed):
    """What rays meet: all faces and the ground; also the points, the faces and whose they are."""
    verts, faces, owner = [], [], []
    for n, (p, co) in enumerate(placed):
        base = len(verts)
        verts += co
        faces += [tuple(base + i for i in f) for f in p.faces]
        owner += [(n, i) for i in range(len(p.faces))]
    base = len(verts)
    ground = [Vector(p) for p in ((-30, -30, -.03), (30, -30, -.03), (30, 30, -.03), (-30, 30, -.03))]
    tree = BVHTree.FromPolygons(verts + ground, faces + [tuple(base + i for i in range(4))])
    return tree, verts, faces, owner


def seen(placed):
    """placed: [(piece, world points)]. The faces that see the sky or the camera, by piece number."""
    tree, verts, faces, owner = tree_of(placed)
    rays = [Vector((math.cos(a) * math.sqrt(1 - h * h), math.sin(a) * math.sqrt(1 - h * h), h)) for j in range(6) for h in [.1 + .17 * j] for a in [2 * math.pi * k / 12 + j for k in range(12)]]
    keep = [set() for _ in placed]
    for f, (n, i) in zip(faces, owner):
        p = [verts[k] for k in f]
        c = sum(p, Vector()) / len(p)
        no = Vector((0, 0, 0))
        for a, b in zip(p, p[1:] + p[:1]):
            no += (a - c).cross(b - c)
        if no.length < 1e-9:
            continue
        no.normalize()
        turn = Vector((0, 0, 1)).rotation_difference(no)
        spots = [c] + [c.lerp(q, k) for q in p + [(a + b) / 2 for a, b in zip(p, p[1:] + p[:1])] for k in (.5, .93)]
        if any(tree.ray_cast(s + no * .004, turn @ r)[0] is None for s in spots for r in rays):
            keep[n].add(i)
    return keep


def seen_in_all(stages):
    """`seen` for every stage of a dict, each in a process of its own: only numbers, no Blender data."""
    fork, jobs = multiprocessing.get_context("fork"), {}
    for s, placed in stages.items():
        end, start = fork.Pipe(False)
        jobs[s] = end, fork.Process(target=lambda placed=placed, start=start: (start.send(seen(placed)), start.close(), os._exit(0)))
        jobs[s][1].start()
        start.close()
    return {s: end.recv() for s, (end, _) in jobs.items()}


def join(items, name):
    """The detail as one mesh: hundreds of loose objects bake many times slower."""
    deps = bpy.context.evaluated_depsgraph_get()
    rnd, copies, mats = random.Random(7), [], set()
    bpy.ops.object.select_all(action="DESELECT")
    for o, m in items:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(deps), depsgraph=deps)
        me.transform(m)
        me.attributes.new("each", "FLOAT", "POINT").data.foreach_set("value", [rnd.random()] * len(me.vertices))
        c = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(c)
        c.select_set(True)
        copies.append(c)
        mats |= {q for q in me.materials if q}
    bpy.context.view_layer.objects.active = copies[0]
    if len(copies) > 1:
        bpy.ops.object.join()
    for m in mats:  # what each object had of its own shade
        nodes, links = m.node_tree.nodes, m.node_tree.links
        for n in [n for n in nodes if n.type == "OBJECT_INFO"]:
            a = nodes.new("ShaderNodeAttribute")
            a.attribute_name = "each"
            for link in list(n.outputs["Random"].links):
                links.new(a.outputs["Fac"], link.to_socket)
    return bpy.context.object, mats


def mesh_of(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def shade(me, soft):
    """All smooth; hard edges only where a face of a hard piece is."""
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(38))
    sharp = me.attributes.get("sharp_edge")
    if sharp:
        flags = np.zeros(len(me.edges), bool)
        sharp.data.foreach_get("value", flags)
        edge = np.empty(len(me.loops), int)
        me.loops.foreach_get("edge_index", edge)
        hard = np.zeros(len(me.edges), bool)
        for p in me.polygons:
            if not soft[p.index]:
                hard[edge[p.loop_start:p.loop_start + p.loop_total]] = True
        sharp.data.foreach_set("value", flags & hard)


def fill(a, hit):
    """Places no ray reached take the mean of those around them."""
    n, todo, k = a.shape[0], ~hit, 1
    col, w = a[..., :3] * hit[..., None], hit.astype(np.float32)
    while todo.any() and k < n:
        k *= 2
        col, w = col.reshape(n // k, 2, n // k, 2, 3).sum((1, 3)), w.reshape(n // k, 2, n // k, 2).sum((1, 3))
        big = np.repeat(np.repeat(col / np.maximum(w, 1e-6)[..., None], k, 0), k, 1)
        here = todo & (np.repeat(np.repeat(w, k, 0), k, 1) > 0)
        a[here, :3] = big[here]
        todo &= ~here


def bake(charts, keep, out, size, pictures=True, reach=.16):
    """charts: the pieces with a place of their own, keep: {key: faces ever seen}. Writes
    mine_{color,orm,normal}.png; returns {key: {face: (places, normals)}}."""
    scene = bpy.context.scene
    side = math.ceil(math.sqrt(len(charts)))
    verts, faces, flat, soft, span, high = [], [], [], [], {}, []
    for n, p in enumerate(charts):
        mid = (Vector(map(min, zip(*p.verts))) + Vector(map(max, zip(*p.verts)))) / 2
        move = Matrix.Translation(Vector(((n % side - side / 2) * CELL, (n // side - side / 2) * CELL, 0)) - mid)
        base, some = len(verts), sorted(keep[p.key])
        span[p.key] = len(faces), some
        verts += [move @ v for v in p.verts]
        faces += [tuple(base + i for i in p.faces[i_]) for i_ in some]
        flat += [p.flat[i] if p.flat else None for i in some]
        soft += [p.soft] * len(some)
        high += [(o, move @ m) for o, m in p.high]
    low = mesh_of("atlas", verts, faces)
    me = low.data
    me.uv_layers.new(name="UVMap")
    bpy.ops.object.select_all(action="DESELECT")
    low.select_set(True)
    bpy.context.view_layer.objects.active = low
    for p in me.polygons:
        p.select = flat[p.index] is None
    bpy.context.tool_settings.mesh_select_mode = (False, False, True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0)
    bpy.ops.object.mode_set(mode="OBJECT")
    for p in me.polygons:
        if flat[p.index]:
            for i, q in zip(p.loop_indices, flat[p.index]):
                me.uv_layers[0].uv[i].vector = q
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=3 / 4096, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].uv.foreach_get("vector", uv)
    uv = uv.reshape(-1, 2)
    shade(me, soft)
    normals = [tuple(q.vector) for q in me.corner_normals]
    me.calc_loop_triangles()
    area = sum(abs(np.cross(*(np.append(uv[t.loops[k]] - uv[t.loops[0]], 0) for k in (1, 2)))[2]) / 2 for t in me.loop_triangles)
    print(f"PICTURE used {area:.2f}, {size * math.sqrt(area / sum(p.area for p in me.polygons)):.0f} px a metre", flush=True)
    places = {}
    for key, (first, some) in span.items():
        places[key] = {i: ([tuple(uv[k]) for k in me.polygons[first + n].loop_indices], [normals[k] for k in me.polygons[first + n].loop_indices]) for n, i in enumerate(some)}
    if not pictures:
        bpy.data.objects.remove(low)
        return places
    dense, used = join(high, "high")
    for o in scene.objects:
        o.hide_render = o not in (low, dense)
    scene.render.engine, scene.cycles.device, scene.cycles.samples = "CYCLES", "CPU", 4
    scene.render.threads_mode, scene.render.threads = "FIXED", 12
    b = scene.render.bake
    b.use_selected_to_active, b.cage_extrusion, b.max_ray_distance, b.margin, b.use_clear = True, reach, reach + .25, 6, True
    target = bpy.data.materials.new("target")
    target.use_nodes = True
    me.materials.append(target)
    node = target.node_tree.nodes.new("ShaderNodeTexImage")
    target.node_tree.nodes.active = node
    bpy.ops.object.select_all(action="DESELECT")
    dense.select_set(True)
    low.select_set(True)
    bpy.context.view_layer.objects.active = low
    for kind in ("color", "orm", "normal"):
        t = time.time()
        im = bpy.data.images.new(kind, size, size, alpha=True)
        im.generated_color = (0, 0, 0, 0)
        im.colorspace_settings.name = "sRGB" if kind == "color" else "Non-Color"
        node.image = im
        plug(used, kind)
        bpy.ops.object.bake(type="NORMAL" if kind == "normal" else "EMIT")
        a = np.empty(size * size * 4, np.float32)
        im.pixels.foreach_get(a)
        a = a.reshape(size, size, 4)
        hit = (a[..., 3] > .5) & (a[..., :3].max(2) > .004)  # a ray that met nothing may leave opaque black
        if kind == "normal":
            a[~hit] = (.5, .5, 1, 1)
        else:
            fill(a, hit)
        a[..., 3] = 1
        im.pixels.foreach_set(a.ravel())
        im.filepath_raw, im.file_format = str(out / f"mine_{kind}.png"), "PNG"
        im.save()
        print(f"BAKED {kind} in {time.time() - t:.0f} s, reached {hit.mean():.2f}", flush=True)
        assert hit.mean() > .2, "an empty picture: is the disk of TMPDIR full?"
    for o in (low, dense):
        bpy.data.objects.remove(o)
    return places


def plug(mats, kind):
    """Let the materials shine with their colour or their roughness and metal; `normal` puts them back."""
    for m in mats:
        nodes, links = m.node_tree.nodes, m.node_tree.links
        bsdf, end = (next(n for n in nodes if n.type == k) for k in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL"))
        if kind == "normal":
            links.new(bsdf.outputs[0], end.inputs[0])
            continue
        glow = next((n for n in nodes if n.name == "glow"), None) or nodes.new("ShaderNodeEmission")
        pack = next((n for n in nodes if n.name == "pack"), None) or nodes.new("ShaderNodeCombineColor")
        glow.name, pack.name = "glow", "pack"

        def feed(sock, to):
            if sock.links:
                links.new(sock.links[0].from_socket, to)
            else:
                v = sock.default_value
                to.default_value = tuple(v) if hasattr(v, "__len__") else v
        if kind == "color":
            feed(bsdf.inputs["Base Color"], glow.inputs[0])
        else:
            pack.inputs[0].default_value = 1
            feed(bsdf.inputs["Roughness"], pack.inputs[1])
            feed(bsdf.inputs["Metallic"], pack.inputs[2])
            links.new(pack.outputs[0], glow.inputs[0])
        links.new(glow.outputs[0], end.inputs[0])


def material(name, out):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def picture(kind):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(str(out / f"mine_{kind}.png"), check_existing=True)
        if kind != "color":
            n.image.colorspace_settings.name = "Non-Color"
        return n.outputs[0]
    tone, mix = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes.new("ShaderNodeMix")
    tone.layer_name, mix.data_type, mix.blend_type = "Tone", "RGBA", "MULTIPLY"
    mix.inputs[0].default_value = 1
    nt.links.new(picture("color"), mix.inputs[6])
    nt.links.new(tone.outputs[0], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    sep, nm = nt.nodes.new("ShaderNodeSeparateColor"), nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(picture("orm"), sep.inputs[0])
    nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs[2], bsdf.inputs["Metallic"])
    nt.links.new(picture("normal"), nm.inputs["Color"])
    nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])
    return m


def factor(path, colour):
    """Write the owner's colour as the factor of the material `team`."""
    data = path.read_bytes()
    size = struct.unpack("<I", data[12:16])[0]
    doc, rest = json.loads(data[20:20 + size]), data[20 + size:]
    for m in doc["materials"]:
        if m["name"].startswith("team"):
            m["name"] = "team"
            m["pbrMetallicRoughness"]["baseColorFactor"] = [round(c / PAINT, 4) for c in colour] + [1]
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    path.write_bytes(data[:8] + struct.pack("<II", 20 + len(text) + len(rest), len(text)) + b"JSON" + text + rest)


def export(path, placed, turns, keep, tree, places, mats, colour):
    """placed and keep as in `seen`, turns: the world matrix of each piece. Returns triangles and size."""
    k = np.arange(40) + .5
    z, turn = np.sqrt(1 - k / 40), k * math.pi * (1 + 5 ** .5)
    ball = np.stack([np.sqrt(1 - z * z) * np.cos(turn), np.sqrt(1 - z * z) * np.sin(turn), z], 1)
    V, F, UV, NO, MAT, at = [], [], [], [], [], {}
    for n, (p, co) in enumerate(placed):
        if not keep[n]:
            continue
        own, rot = places[(p.like or p).key], turns[n].to_3x3().inverted_safe().transposed()
        for i in sorted(keep[n]):
            face = []
            for v in p.faces[i]:
                if (n, v) not in at:
                    at[n, v] = len(V)
                    V.append(co[v])
                face.append(at[n, v])
            F.append(face)
            UV += own[i][0]
            NO += [None if p.like else (rot @ Vector(q)).normalized() for q in own[i][1]]
            MAT.append(int(p.team))
    o = mesh_of(path.stem, V, F)
    me = o.data
    for m in mats:
        me.materials.append(m)
    me.uv_layers.new(name="UVMap").uv.foreach_set("vector", np.array(UV, np.float32).ravel())
    me.polygons.foreach_set("material_index", MAT)
    me.polygons.foreach_set("use_smooth", [True] * len(F))
    for p in me.polygons:  # stones that borrow a picture keep their own flat faces
        for i in p.loop_indices:
            if NO[i] is None:
                NO[i] = p.normal.copy()
    me.normals_split_custom_set(NO)
    tone = np.ones((len(me.loops), 4), np.float32)
    for p in me.polygons:
        d = np.array(p.normal)
        x = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))
        x /= max(np.linalg.norm(x), 1e-9)
        rays = [Vector(r) for r in ball @ np.stack([x, np.cross(d, x), d])]
        for i in p.loop_indices:
            start = me.vertices[me.loops[i].vertex_index].co.lerp(p.center, .12) + p.normal * .03
            near = 0
            for r in rays:
                hit = tree.ray_cast(start, r, 1.6)
                near += 0 if hit[0] is None else (1 - hit[3] / 1.6) ** .8
            tone[i, :3] = 1 - .62 * min(1, max(0, near / len(rays) - .06))
    c = me.color_attributes.new("Tone", "BYTE_COLOR", "CORNER")
    c.data.foreach_set("color", tone.ravel())
    me.color_attributes.active_color = c
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=str(path), use_selection=True, use_active_scene=True, export_format="GLB", export_tangents=True, export_image_format="JPEG", export_image_quality=90)
    factor(path, colour)
    q = np.array([tuple(v) for v in V])
    out = {"triangles": sum(len(f) - 2 for f in F), "low": q.min(0).round(2).tolist(), "high": q.max(0).round(2).tolist()}
    bpy.data.objects.remove(o)
    return out
