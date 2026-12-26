"""Every piece of the approved solid of the Ore Mine, detailed and light, in each stage (T360).

run(stage) executes the modelling half of art/concepts/common/ore-mine/character.py, or of build_level.py for levels 2
and 3 (T395, T446), unchanged and keeps, for each
shape it makes, a light twin with few faces. The stages move, turn and squash the detailed pieces; the twin takes the
same movement (`follow`), so every stage lines up with the finished mine. Metres, front -Y, ground 0.
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "content/art/building-standard.json").exists())
CONCEPT = ROOT / "art/concepts/common/ore-mine"
sys.path.insert(0, str(HERE.parent))
from light_solid import fewer  # noqa: E402

START, FIELD = "pyramid(), cap(), gate()", "# ---------------------------------------------------------------- the field"
LEVEL_START, LEVEL_END = "pyramid(), chimney(), gate()", "# Same pixels per metre and ground line"
PAINT = .62  # the owner's parts are painted grey; the game gives the colour as a factor
SWATCH = {"gap", "hole"}  # one plain dark spot on the picture
TEAM = {"blue", "bluewood"}
HEXA = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
SAMPLES = {"ore": (6, 12), "rock": (4, 14), "clay": (5, 8), "cap": (3, 8), "iron": (1, 14)}  # stones: how many, points of the light one


class Piece:
    """One shape in one stage. key: the same piece in all stages; sample: (material, number) for stones."""

    def __init__(self, key, group, mat, made, light, faces, closed=True, sample=None):
        self.key, self.group, self.mat, self.made, self.light, self.faces = key, group, mat, made, light, faces
        self.closed, self.sample, self.size = closed, sample, 0
        self.obj = self.verts = None


def source(neutral, level=1):
    text = (CONCEPT / "character.py").read_text()
    if neutral:
        for old, new in (("(.018, .070, .250), (.032, .112, .350), (.014, .040, .130)", "(.50, .50, .50), (.68, .68, .68), (.33, .33, .33)"),
                         ("if STAGE < 3:  # grey while nobody", "if False:  # grey while nobody"),
                         ('paint("blue", (.115, .105, .100))', 'paint("blue", (.17, .165, .16))'), ('paint("bluewood", (.130, .066, .030))', 'paint("bluewood", (.17, .16, .15))')):
            assert text.count(old) == 1, old
            text = text.replace(old, new)
    if level > 1:  # it runs character.py from its text
        more = (CONCEPT / "build_level.py").read_text()
        read = '(Path(__file__).resolve().parent / "character.py").read_text()'
        assert more.count(read) == 1
        head, body = more.replace(read, repr(text)).split(LEVEL_START)
        return head, LEVEL_START + body.split(LEVEL_END)[0]
    head, body = text.split(START)
    return head, START + body.split(FIELD)[0]


# ---------------------------------------------------------------- few faces
def low_block(size, where):
    """The box itself; a bent one (the tub) gets steps along x."""
    x, y, z = size
    bent = (Vector(where(x / 2, 0, 0)) - (Vector(where(0, 0, 0)) + Vector(where(x, 0, 0))) / 2).length
    n = 1 if bent < .012 else 2 if bent < .04 else 3
    verts = [Vector(where(x * i / n, b, c)) for i in range(n + 1) for b, c in ((0, 0), (y, 0), (y, z), (0, z))]
    faces = [(3, 2, 1, 0), tuple(4 * n + i for i in range(4))]
    faces += [(4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k) for i in range(n) for k in range(4)]
    return verts, faces


LEVEL = 1  # set by run; the larger mines have two hoods and more carts, so their round things get fewer sides


def around(r):
    if LEVEL > 1:
        return 48 if r > 1.5 else 24 if r > .5 else 14 if r > .2 else 8 if r > .1 else 6 if r > .05 else 4
    return 72 if r > 1.5 else 28 if r > .9 else 24 if r > .5 else 20 if r > .3 else 14 if r > .2 else 10 if r > .14 else 8 if r > .1 else 6 if r > .05 else 4


def low_lathe(profile, at, axis, wobble, shape, mat):
    turn, at = Vector(axis).to_track_quat("Z", "Y").to_matrix(), Vector(at)
    big = max(r for r, _ in profile)
    loop = profile[0] == profile[-1] and mat != "hood"
    if loop:  # the rim of a wheel
        rs, zs = [r for r, _ in profile], [z for _, z in profile]
        rows = [(min(rs), min(zs)), (max(rs), min(zs)), (max(rs), max(zs)), (min(rs), max(zs)), (min(rs), min(zs))]
    elif mat == "hood":  # its rows let the ruin beat it in
        n = len(profile) // 2 - 1
        out = [1, 1 + round(n * .35), 1 + round(n * .65), 1 + n]
        rows = [profile[0], *(profile[i] for i in out), *(profile[len(profile) - i] for i in reversed(out))]
    elif big > 1.5:  # the vat keeps its rows: the ruin squashes them
        rows = [p for p in profile if p[1] not in (.35, .9)]
    else:
        rows = [profile[i] for i in fewer([Vector((r, z, 0)) for r, z in profile], .02)]
    teeth = shape and big < .5 and mat == "dark"
    angles = [math.tau * (t + d) / 20 for t in range(20) for d in (.02, .46, .54, .96)] if teeth else [math.tau * i / around(big) for i in range(around(big))]
    n = len(angles)
    grow = 1 if teeth or n > 40 else .5 * (1 + 1 / math.cos(math.pi / n))
    verts, index = [], []
    for r, z in rows:
        if r < 1e-6:
            index.append([len(verts)] * n)
            verts.append(turn @ Vector((0, 0, z)) + at)
            continue
        index.append([len(verts) + i for i in range(n)])
        for a in angles:
            v = Vector((math.cos(a), math.sin(a), z))
            k = shape(a) if shape and (teeth or big > .5) else 1
            rr = r * k * grow + (wobble * noise.noise(Vector((v.x * 1.3, v.y * 1.3, z * .8)) + at) if wobble else 0)
            verts.append(turn @ Vector((v.x * rr, v.y * rr, z)) + at)
    faces = []
    for a, b in zip(index, index[1:]):
        if a[0] == a[1]:
            faces.append(tuple(reversed(b)))
        elif b[0] == b[1]:
            faces.append(tuple(a))
        else:
            faces += [(a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]) for i in range(n)]
    # A flat end needs no point in its middle, so leave out what no face uses.
    used = sorted({i for f in faces for i in f})
    to = {v: i for i, v in enumerate(used)}
    return [verts[i] for i in used], [tuple(to[i] for i in f) for f in faces]


def hull(points, count):
    """A stone of few points: the farthest ones in evenly spread directions."""
    k = np.arange(count) + .5
    z, a = 1 - 2 * k / count, k * math.pi * (1 + 5 ** .5)
    ways = np.stack([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z], 1)
    p = np.array(points)
    b = bmesh.new()
    for i in sorted(set((p @ ways.T).argmax(0))):
        b.verts.new(p[i] * 1.04)
    bmesh.ops.convex_hull(b, input=b.verts)
    for v in [v for v in b.verts if not v.link_faces]:
        b.verts.remove(v)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.verts.index_update()
    out = [v.co.copy() for v in b.verts], [tuple(v.index for v in f.verts) for f in b.faces]
    b.free()
    return out


def outward(verts, faces):
    me = bpy.data.meshes.new("t")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.faces.ensure_lookup_table()
    out = [tuple(v.index for v in f.verts) for f in b.faces]
    b.free()
    bpy.data.meshes.remove(me)
    return out


# ---------------------------------------------------------------- the building script, watched
STONES = {}  # (material, number) -> (verts of radius 1, faces); made once


def run(stage, neutral=True, same=False, level=1):
    """Build one stage; returns its names (as character.py knows them) and its pieces, in metres. `same`: the loose
    stones of the mine are those of the finished one in every stage, so that they can move from one to the next."""
    sys.argv = ["character.py", "--", *([str(level)] if level > 1 else []), "none", "/tmp", "1", "-", str(stage)]
    for m in ("stages", "stages_level"):
        sys.modules.pop(m, None)
    names = {"__name__": "mine", "__file__": str(CONCEPT / "character.py")}
    head, body = source(neutral, level)
    exec(compile(head, "character.py", "exec"), names)
    made, state = [], {"apart": False, "spec": None}
    real = {k: names[k] for k in ("link", "block", "lathe", "lump")}
    pick, first = random.Random(stage), random.Random(3)

    def link(name, verts, faces, mat, *rest, **more):
        o = real["link"](name, verts, faces, mat, *rest, **more)
        spec = state["spec"]
        if spec is None:  # drawn by hand: few faces already, or the filling of the open pyramid
            low, f, extra = [Vector(v) for v in verts], [tuple(q) for q in faces], {}
            if len(verts) > 500:
                k, step = round(math.sqrt(len(verts))), 6
                at = [0, *range(1, k - 1, step), k - 1]
                low = [Vector(verts[j * k + i]) for j in at for i in at]
                m = len(at)
                f, extra = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(m - 1) for i in range(m - 1)], {"closed": False}
        else:
            low, f, extra = spec
        p = Piece((stage if state["apart"] else 0, len(made)), names["GROUP"], mat, np.array([tuple(v) for v in verts]), np.array([tuple(v) for v in low]), f, **extra)
        p.obj = o
        made.append(p)
        return o

    def watched(kind, light):
        def shape(*args, **more):
            state["spec"] = light(*args, **more)
            o = real[kind](*args, **more)
            state["spec"] = None
            return o
        return shape

    def spec_block(size, where, mat, *_, **__):
        verts, faces = low_block(size, where)
        return verts, faces, {}

    def spec_lathe(mat, profile, at=(0, 0, 0), axis=(0, 0, 1), seg=64, wobble=0.0, shape=None, sharp=35):
        line = [tuple(p) for p in profile]
        if mat == "keg":  # a floor, for the one that lies on its side
            line.append((0, 0))
        verts, faces = low_lathe(line, at, axis, wobble, shape, mat)
        flat = not (axis[2] == 1 and max(r for r, _ in profile) > .5)
        return verts, faces, {"closed": flat}

    def spec_lump(mat, at, r, flat=.8, points=16):
        (n, a), (n3, a3) = [(d.randrange(SAMPLES[mat][0]), d.uniform(0, math.tau)) for d in (pick, first)]
        if same and not state["apart"]:
            n, a = n3, a3
        verts, faces = STONES[mat, n]
        m = Matrix.Rotation(a, 3, "Z")
        return [Vector(at) + m @ (v * r) for v in verts], faces, {"sample": (mat, n)}

    global LEVEL
    LEVEL = level
    if not STONES:
        SAMPLES.update({"ore": (6, 10)} if level > 1 else {})
        stones(names, real)
    names.update(link=link, block=watched("block", spec_block), lathe=watched("lathe", spec_lathe), lump=watched("lump", spec_lump))
    names["random"].seed(1)
    for m in ("stages", "stages_level"):
        body = body.replace(f"    {m}.take_apart(", f"    APART(); {m}.take_apart(")
    names["APART"] = lambda: state.update(apart=True)
    exec(compile(body, "character.py", "exec"), names)
    bpy.context.view_layer.update()
    return names, [p for p in made if settle(p)]


def stones(names, real):
    """Sample stones; the state of the dice stays as it was, so the mine does not change."""
    dice, names["rnd"] = names["rnd"], random.Random(360)
    for mat, (n, points) in SAMPLES.items():
        for k in range(n):
            o = real["lump"](mat, (0, 0, 0), 1, .8 if mat != "iron" else 1, 16)
            m = o.data
            verts, faces = hull([tuple(v.co) for v in m.vertices], points)
            STONES[mat, k] = verts, faces
            keep = m.copy()
            keep.use_fake_user = True
            STONES[mat, k, "high"] = keep
            bpy.data.objects.remove(o)
    names["rnd"] = dice


def settle(p):
    """Where the piece is at the end of the stage. False when it was taken away."""
    try:
        o = p.obj
        if o.hide_render or p.group == "cutter" or p.mat == "fire":  # fire is an effect of the game, not a model
            return False
    except ReferenceError:
        return False
    if any(m.type == "BOOLEAN" for m in o.modifiers):  # the dark core with its tunnel
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        p.verts, p.faces = [o.matrix_world @ v.co for v in me.vertices], [tuple(f.vertices) for f in me.polygons]
        return True
    co = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", co)
    now = np.c_[co.reshape(-1, 3), np.ones(len(co) // 3)] @ np.array(o.matrix_world).T[:, :3]
    p.verts = [Vector(v) for v in follow(p.made, now, p.light)]
    p.size = float((now.max(0) - now.min(0)).max())
    if p.closed:
        p.faces = outward(p.verts, p.faces)
    return True


def follow(before, after, points):
    """Move points as the detailed piece moved: one movement for all, and what is left by the nearest corners."""
    use = np.ones(len(before), bool)
    out, rest = moved(before, after, points, use)
    if np.abs(rest).max() < .002:
        return out
    for _ in range(12):  # a broken piece (the vat): the movement is that of the part that kept its shape
        d = np.abs(rest).max(1)
        use = d <= max(np.quantile(d, .4), 1e-5)
        out, rest = moved(before, after, points, use)
    for i, p in enumerate(points):
        d = np.linalg.norm(before - p, axis=1)
        near = np.argsort(d)[:4]
        w = 1 / (d[near] + 1e-4) ** 2
        out[i] += (w[:, None] * rest[near]).sum(0) / w.sum()
    return out


def moved(before, after, points, use):
    """The points after the one movement that fits the corners in `use`, and what each corner is off by."""
    whole, goal = before, after
    before, after = before[use], after[use]
    mid = before.mean(0)
    flat = np.linalg.svd(before - mid, full_matrices=False)
    keep = flat[1] > 1e-5 * flat[1][0]
    inverse = (flat[2][keep].T / flat[1][keep]) @ flat[0][:, keep].T
    move = inverse @ (after - after.mean(0))
    if not keep.all():  # a flat disc: its own scale upwards
        normal = flat[2][~keep][0]
        a, b = flat[2][keep] @ move
        move += np.outer(normal, np.cross(a, b) / max(np.linalg.norm(a), 1e-9) * (1 if np.dot(np.cross(*flat[2][keep]), normal) > 0 else -1))
    return (points - mid) @ move + after.mean(0), goal - ((whole - mid) @ move + after.mean(0))


def detailed(o, closed):
    """The finished mesh of an object in metres, with `home`: where it stands, for soot, dust and grain."""
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.transform(o.matrix_world)
    if o.matrix_world.determinant() < 0:
        me.flip_normals()
    if closed:
        b = bmesh.new()
        b.from_mesh(me)
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        b.to_mesh(me)
        b.free()
    return me


def give_home(me, shift=(0, 0, 0), scale=1):
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    (me.attributes.get("home") or me.attributes.new("home", "FLOAT_VECTOR", "POINT")).data.foreach_set("vector", (co.reshape(-1, 3) * scale + np.array(shift, np.float32)).ravel())
    me.use_fake_user = True
    return me


def use_home(materials, joints):
    """Read places from `home` instead of the point in space, and darken joints by the attribute `joint`."""
    for m in materials:
        N, L = m.node_tree.nodes, m.node_tree.links
        for g in [n for n in N if n.type == "NEW_GEOMETRY"]:
            a = N.new("ShaderNodeAttribute")
            a.attribute_name = "home"
            for link in list(g.outputs["Position"].links):
                L.new(a.outputs["Vector"], link.to_socket)
        for ao in [n for n in N if n.type == "AMBIENT_OCCLUSION"] if joints else ():
            a, low = N.new("ShaderNodeAttribute"), N.new("ShaderNodeMath")
            a.attribute_name, low.operation = "open", "MINIMUM"
            for link in list(ao.outputs["AO"].links):
                L.new(low.outputs[0], link.to_socket)
            L.new(ao.outputs["AO"], low.inputs[0])
            L.new(a.outputs["Fac"], low.inputs[1])


def join(meshes, name):
    bpy.ops.object.select_all(action="DESELECT")
    objects = []
    for me in meshes:
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        o.select_set(True)
        objects.append(o)
    bpy.context.view_layer.objects.active = objects[0]
    if len(objects) > 1:
        bpy.ops.object.join()
    return bpy.context.object


SHOWN = 1.7  # strength of the glow of the finished tub


def prepare(materials):
    for m in materials:
        N = m.node_tree.nodes
        N.new("ShaderNodeEmission").name = "em"
        N.new("ShaderNodeCombineColor").name = "orm"
        N.new("ShaderNodeTexImage").name = "target"


def show(materials, kind, image=None):
    """Connect one property of every material to the light it gives, for a bake of color, orm, glow or normal."""
    for m in materials:
        N, L = m.node_tree.nodes, m.node_tree.links
        q, end = (next(n for n in N if n.type == k) for k in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL"))

        def feed(sock, to):
            if sock.links:
                L.new(sock.links[0].from_socket, to)
            else:
                for link in list(to.links):
                    L.remove(link)
                v = sock.default_value
                to.default_value = tuple(v) if hasattr(v, "__len__") else v
        em = N["em"]
        for link in list(em.inputs[1].links):
            L.remove(link)
        em.inputs[1].default_value = 1
        if kind == "color":
            feed(q.inputs["Base Color"], em.inputs[0])
        elif kind == "orm":
            N["orm"].inputs[0].default_value = 1
            feed(q.inputs["Roughness"], N["orm"].inputs[1])
            feed(q.inputs["Metallic"], N["orm"].inputs[2])
            L.new(N["orm"].outputs[0], em.inputs[0])
        elif kind == "glow":
            feed(q.inputs["Emission Color"], em.inputs[0])
            less = N.get("less") or N.new("ShaderNodeMath")
            less.name, less.operation = "less", "DIVIDE"
            less.inputs[1].default_value = SHOWN
            feed(q.inputs["Emission Strength"], less.inputs[0])
            L.new(less.outputs[0], em.inputs[1])
        if image:
            N["target"].image = image
            N.active = N["target"]
        L.new((q if kind == "normal" else em).outputs[0], end.inputs[0])


KINDS = ("color", "orm", "normal", "glow")


def painted(name, pictures, tone):
    """A game material from the pictures {kind: image}; the vertex colour Tone is the shade of the pieces on each other."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    q = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def picture(kind):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = pictures[kind]
        return n.outputs[0]
    colour = picture("color")
    if tone:
        t, mix = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes.new("ShaderNodeMix")
        t.layer_name, mix.data_type, mix.blend_type = "Tone", "RGBA", "MULTIPLY"
        mix.inputs[0].default_value = 1
        nt.links.new(colour, mix.inputs[6])
        nt.links.new(t.outputs[0], mix.inputs[7])
        colour = mix.outputs[2]
    nt.links.new(colour, q.inputs["Base Color"])
    sep, nm = nt.nodes.new("ShaderNodeSeparateColor"), nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(picture("orm"), sep.inputs[0])
    nt.links.new(sep.outputs[1], q.inputs["Roughness"])
    nt.links.new(sep.outputs[2], q.inputs["Metallic"])
    nt.links.new(picture("normal"), nm.inputs["Color"])
    nt.links.new(nm.outputs[0], q.inputs["Normal"])
    if "glow" in pictures:
        nt.links.new(picture("glow"), q.inputs["Emission Color"])
        q.inputs["Emission Strength"].default_value = SHOWN
    return m
