"""The Dwarven Smiths of the building site, for the construction film (T183).

    blender -b --factory-startup -P smiths.py -- <dwarf-runner.blend> <dir with Idle.glb, Run.glb> <smith concept front.png> <out.blend> [preview.png]

A stand-in until the Dwarven Smith has his own model: the light body of the
Dwarf Runner dressed as the approved Smith concept (leather cap and goggles, red
beard, apron painted from the concept picture, short hammers), on the shared
skeleton, with two clips of building work. Writes every frame of every clip as
a mesh named <clip>-<frame>; make_site.py places them.
"""
import math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

BODY, CLIPS, CONCEPT, OUT, *rest = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=BODY)
scene = bpy.context.scene
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE"); body = next(o for o in bpy.data.objects if o.type == "MESH")
rig.data.pose_position = "POSE"; rest_of = {b.name: b.matrix_local.copy() for b in rig.data.bones}
joint = lambda n: rest_of[n].translation.copy()
WIDE = 1.12  # the Smith is broader than the Runner

# ---- the Runner without his satchel and rope: loose parts of the mesh that hang at the belt
import bmesh
bm = bmesh.new(); bm.from_mesh(body.data); seen = set(); parts = []
weld = {}  # the seams of the picture split the mesh: join by place
for v in bm.verts: weld.setdefault(tuple(round(c, 4) for c in v.co), []).append(v)
for v in bm.verts:
    if v in seen: continue
    todo, part = [v], []; seen.add(v)
    while todo:
        x = todo.pop(); part.append(x)
        for y in [e.other_vert(x) for e in x.link_edges] + weld[tuple(round(c, 4) for c in x.co)]:
            if y not in seen: seen.add(y); todo.append(y)
    parts.append(part)
parts.sort(key=len, reverse=True)
for p in parts:
    c = sum((v.co for v in p), Vector()) / len(p); print("PART", len(p), [round(x, 2) for x in c])
drop = [v for p in parts[1:] for v in p if .30 < (sum((q.co.z for q in p)) / len(p)) < .85]
bmesh.ops.delete(bm, geom=drop, context="VERTS"); bm.to_mesh(body.data); bm.free()
tree = BVHTree.FromPolygons([v.co.copy() for v in body.data.vertices], [tuple(p.vertices) for p in body.data.polygons])


def surface(origin, direction, out, away=2.0):
    """Place just outside the body, seen towards `origin` from `away` metres."""
    d = Vector(direction).normalized(); hit = tree.ray_cast(Vector(origin) + d * away, -d)
    return (hit[0] + d * out) if hit[0] else None


# ---- materials
def plain(name, colour, rough=.8, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*colour, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; return m


picture = plain("smith_apron", (1, 1, 1)); nt = picture.node_tree; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(CONCEPT)
nt.links.new(t.outputs[0], next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"])
leather, steel, brass, wood = plain("smith_leather", (.045, .03, .022), .7), plain("smith_steel", (.16, .16, .17), .45, .8), plain("smith_brass", (.36, .22, .07), .4, .9), plain("smith_wood", (.13, .065, .03))
# red beard: only the grey hair of the head changes colour
m = body.data.materials[0]; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); link = b.inputs["Base Color"].links[0]; src = link.from_socket
attr = nt.nodes.new("ShaderNodeVertexColor"); attr.layer_name = "Hair"; hsv = nt.nodes.new("ShaderNodeSeparateColor"); hsv.mode = "HSV"; nt.links.new(src, hsv.inputs[0])
less = nt.nodes.new("ShaderNodeMath"); less.operation = "LESS_THAN"; less.inputs[1].default_value = .30; nt.links.new(hsv.outputs[1], less.inputs[0])
both = nt.nodes.new("ShaderNodeMath"); both.operation = "MULTIPLY"; nt.links.new(less.outputs[0], both.inputs[0]); nt.links.new(attr.outputs[0], both.inputs[1])
red = nt.nodes.new("ShaderNodeMix"); red.data_type = "RGBA"; red.blend_type = "MULTIPLY"; red.inputs[0].default_value = 1; ins = [i for i in red.inputs if i.type == "RGBA"]; nt.links.new(src, ins[0]); ins[1].default_value = (1.0, .33, .11, 1)
mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; ins = [i for i in mix.inputs if i.type == "RGBA"]; nt.links.new(both.outputs[0], mix.inputs[0]); nt.links.new(src, ins[0]); nt.links.new(next(o for o in red.outputs if o.type == "RGBA"), ins[1])
nt.links.new(next(o for o in mix.outputs if o.type == "RGBA"), b.inputs["Base Color"])
hair = body.data.color_attributes.new("Hair", "FLOAT_COLOR", "POINT"); neck = joint("neck_01").z
for i, v in enumerate(body.data.vertices): k = float(v.co.z > neck - .16 and abs(v.co.x) < .16); hair.data[i].color = (k, k, k, 1)

# ---- clothes: grids of points, each with its bones
made = []


def cloth(name, rows, weights, material, uvs=None, closed=False):
    """rows: lists of points of the same length; weights(point) -> {bone: share}."""
    co = [p for r in rows for p in r]; n = len(rows[0]); faces = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n if closed else n - 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(co, [], faces); me.materials.append(material); o = bpy.data.objects.new(name, me); scene.collection.objects.link(o)
    if uvs:
        flat = [u for r in uvs for u in r]; layer = me.uv_layers.new(name="UVMap")
        for l in me.loops: layer.data[l.index].uv = flat[l.vertex_index]
    for f in me.polygons: f.use_smooth = True
    bind(o, weights); made.append(o); return o


def bind(o, weights):
    for i, v in enumerate(o.data.vertices):
        w = weights(v.co) if callable(weights) else weights
        for bone, share in w.items():
            if share > 0: (o.vertex_groups.get(bone) or o.vertex_groups.new(name=bone)).add([i], share, "REPLACE")
    o.parent = rig; o.modifiers.new("Armature", "ARMATURE").object = rig


def solid(name, material, weights, kind, **k):
    getattr(bpy.ops.mesh, f"primitive_{kind}_add")(**k); o = bpy.context.object; o.name = name; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.data.materials.clear(); o.data.materials.append(material); bind(o, weights); made.append(o); return o


# the concept picture: 1000 px frame, soles at 922, 603 px a metre, middle at 499
px = lambda x, y: (x / 1000, 1 - y / 1000)
EDGE = [(300, 415, 585), (340, 405, 598), (400, 388, 614), (430, 384, 620), (485, 386, 622), (560, 368, 634), (640, 346, 656), (742, 322, 676)]  # row, left and right edge of the apron
edge = lambda y: (np.interp(y, [e[0] for e in EDGE], [e[1] for e in EDGE]) + 7, np.interp(y, [e[0] for e in EDGE], [e[2] for e in EDGE]) - 7)
height = lambda y: (922 - y) / 603
hips = joint("pelvis"); mid_y = joint("spine_02").y


def skirt_weight(p):
    down = max(0, min(1, (.70 - p.z) / .22)) * .95; side = max(0, min(1, .5 + p.x / .20))
    return {"pelvis": 1 - down, "thigh_l": down * side, "thigh_r": down * (1 - side)}


rows, uvs = [], []
for y in (432, 485, 540, 600, 670, 742):
    z = height(y); l, r = edge(y); half = (r - l) / 2 / 603; row, uv = [], []
    for k in range(25):
        a = math.radians(-168 + 14 * k); d = Vector((math.sin(a), -math.cos(a), 0)); p = surface((0, mid_y, z), d, .034); far = (p - Vector((0, mid_y, z))).length if p else 0
        far = max(far, 1 / math.hypot(math.sin(a) / (half * 1.0), math.cos(a) / (half * .90))); row.append(Vector((0, mid_y, z)) + d * far); uv.append(px((l + r) / 2 + math.sin(a) * (r - l) / 2, y))
    rows.append(row); uvs.append(uv)
cloth("skirt", rows, skirt_weight, picture, uvs)
rows, uvs = [], []
chest = lambda p: {"spine_01": max(0, min(1, (.88 - p.z) / .12)), "spine_02": 1 - max(0, min(1, (.88 - p.z) / .12)) - max(0, min(1, (p.z - .93) / .1)), "spine_03": max(0, min(1, (p.z - .93) / .1))}
for y in (300, 340, 385, 436):
    z = height(y); l, r = edge(y); row, uv = [], []
    for k in range(9):
        x = (k / 4 - 1) * (r - l) / 2 / 603; p = surface((x, mid_y, z), (0, -1, 0), .02) or Vector((x, mid_y - .12, z)); row.append(p); uv.append(px((l + r) / 2 + (k / 4 - 1) * (r - l) / 2, y))
    rows.append(row); uvs.append(uv)
cloth("bib", rows, chest, picture, uvs)
for s in (-1, 1):  # straps: up the chest, over the shoulder, crossed on the back
    path = [(s * .13, height(310) + .02 * k, (0, -1, 0)) for k in range(6)] + [(s * .145, None, (0, math.sin(t), math.cos(t))) for t in (-.7, 0, .7)] + [(s * (.13 - .24 * k / 6), 1.10 - .33 * k / 6, (0, 1, 0)) for k in range(7)]
    left, right = [], []
    for x, z, d in path:
        for row, e in ((left, -.024), (right, .024)): row.append(surface((x + e, mid_y, z if z else .98), d, .014, 2 if z else .20) or Vector((x + e, mid_y, z or 1.09)))
    cloth("strap", [left, right], lambda p: {"spine_03": 1} if p.z > .95 else chest(p), leather)
# cap with goggles
head = joint("head"); top = max(v.co.z for v in body.data.vertices); c = Vector((0, head.y - .005, top - .115)); rows = []
for e in (4, 22, 42, 62, 80, 89):
    row = []
    for k in range(18): a = math.tau * k / 18; d = Vector((math.sin(a) * math.cos(math.radians(e)), -math.cos(a) * math.cos(math.radians(e)), math.sin(math.radians(e)))); p = surface(c, d, .020); row.append(p if p else c + d * .1)
    rows.append(row)
cloth("cap", rows, {"head": 1}, leather, closed=True)
for s in (-1, 1):
    p = surface(c + Vector((s * .045, 0, .03)), (s * .10, -1, .1), .020)
    solid("goggle", brass, {"head": 1}, "torus_add"[:-4], major_radius=.034, minor_radius=.009, major_segments=14, minor_segments=5, location=p, rotation=(math.radians(82), 0, s * .25))
    solid("glass", steel, {"head": 1}, "cylinder", radius=.03, depth=.012, vertices=12, location=p, rotation=(math.radians(82), 0, s * .25))
for side, s in (("l", 1), ("r", -1)):  # leather cuffs
    a, b = joint(f"lowerarm_{side}"), joint(f"hand_{side}"); u = (b - a).normalized(); rows = []
    n = u.cross(Vector((0, 0, 1))).normalized(); m2 = u.cross(n)
    for f in (.62, .80, .97): o = a.lerp(b, f); rows.append([(surface(o, n * math.cos(t) + m2 * math.sin(t), .012) or o + (n * math.cos(t) + m2 * math.sin(t)) * .06) for t in (math.tau * k / 10 for k in range(10))])
    cloth("cuff", rows, {f"lowerarm_{side}": 1}, leather, closed=True)
HAMMERS = {}
for side, s in (("l", 1), ("r", -1)):
    h = joint(f"hand_{side}") + (joint(f"hand_{side}") - joint(f"lowerarm_{side}")).normalized() * .075 - Vector((0, 0, .02)); w = {f"hand_{side}": 1}
    HAMMERS[side] = [solid("haft", wood, w, "cylinder", radius=.016, depth=.30, vertices=8, location=h + Vector((0, -.08, 0)), rotation=(math.pi / 2, 0, 0)), solid("hammer", steel, w, "cube", size=1, location=h + Vector((0, -.23, 0)), scale=(.075, .075, .17))]
h = joint("hand_r") + Vector((-.07, 0, -.02)); pole = solid("pole", wood, {"hand_r": 1}, "cylinder", radius=.017, depth=1.0, vertices=8, location=h + Vector((0, -.30, 0)), rotation=(math.pi / 2, 0, 0))

# ---- clips
order = [b.name for b in rig.data.bones]  # parents first
depsgraph = bpy.context.evaluated_depsgraph_get


def pose(world):
    """world: turn of each bone from its rest, in armature space, and where the pelvis is."""
    placed = {}
    for name in order:
        b = rig.data.bones[name]; r = rest_of[name]; turn = world.get(name)
        if b.parent: place = placed[b.parent.name] @ r.translation; base = placed[b.parent.name].to_3x3()
        else: place = r.translation.copy(); base = Matrix.Identity(3)
        if name == "pelvis" and "move" in world: place = place + world["move"]
        t = Matrix.Translation(place) @ (turn if turn is not None else base).to_4x4() @ Matrix.Translation(-r.translation); placed[name] = t
        rig.pose.bones[name].matrix = t @ r; bpy.context.view_layer.update()


def towards(bone, child, direction, base):
    """Turn that points a bone at a direction, starting from the turn of its parent."""
    v = base @ (joint(child) - joint(bone)).normalized(); return v.rotation_difference(Vector(direction).normalized()).to_matrix() @ base


def reach(side, target, trunk, elbow):
    """Two bones of an arm to a place; `elbow` is where the elbow points."""
    a, b, h = joint(f"upperarm_{side}"), joint(f"lowerarm_{side}"), joint(f"hand_{side}"); l1, l2 = (b - a).length, (h - b).length
    top = trunk @ a; d = Vector(target) - top; L = min(d.length, (l1 + l2) * .995); u = d.normalized(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); e = Vector(elbow); e = (e - u * e.dot(u)).normalized()
    knee = top + u * x + e * math.sqrt(max(0, l1 * l1 - x * x)); T = trunk.to_3x3(); up = towards(f"upperarm_{side}", f"lowerarm_{side}", knee - top, T); return up, towards(f"lowerarm_{side}", f"hand_{side}", top + u * L - knee, up)


def working(lean, twist, arms, grip):
    """Stand with bent trunk; arms: side -> (hand, elbow). grip: side -> where the tool points."""
    R = lambda f: Matrix.Rotation(math.radians(twist * f), 3, "Z") @ Matrix.Rotation(math.radians(lean * f), 3, "X"); w = {"pelvis": R(.25), "spine_01": R(.5), "spine_02": R(.75), "spine_03": R(1), "neck_01": R(.9), "head": R(.8)}
    t = Matrix.Translation(joint("pelvis"))  # place of the chest after the bend
    at = Matrix.Identity(4); last = None
    for n in ("pelvis", "spine_01", "spine_02", "spine_03"):
        p = joint(n) if last is None else at @ joint(n); at = Matrix.Translation(p) @ w[n].to_4x4() @ Matrix.Translation(-joint(n)); last = n
    for s, k in (("l", 1), ("r", -1)): w[f"thigh_{s}"] = Matrix.Rotation(math.radians(-k * 5), 3, "Y") @ Matrix.Rotation(math.radians(-4 if s == "l" else 8), 3, "X"); w[f"calf_{s}"] = w[f"thigh_{s}"]; w[f"foot_{s}"] = Matrix.Identity(3)
    for s, (hand, elbow) in arms.items():
        up, low = reach(s, hand, at, elbow); w[f"clavicle_{s}"] = w["spine_03"]; w[f"upperarm_{s}"], w[f"lowerarm_{s}"] = up, low
        g = grip.get(s)
        if g:  # the tool lies along -Y in the rest pose
            v = low @ Vector((0, -1, 0)); w[f"hand_{s}"] = v.rotation_difference(Vector(g).normalized()).to_matrix() @ low
    return w


def hammering(f, n):
    """A blow a second at a bench or a wall in front, chest high."""
    t = f / n; up = .5 + .5 * math.cos(t * math.tau) if t > .62 or t < .02 else None
    k = (t / .55) if t < .55 else max(0, 1 - (t - .55) / .12) if t < .67 else 0; k = k * k * (3 - 2 * k)  # 1 = raised
    hand = Vector((-.13, -.42, .74)).lerp(Vector((-.27, -.13, 1.30)), k); grip = Vector((.10, -1, -.22)).lerp(Vector((.05, .35, 1)), k)
    return working(17 - 11 * k, -6 - 12 * k + 0, {"r": (hand, (-1, .5, -.3)), "l": (Vector((.17, -.40, .76)), (1, .4, -.5))}, {"r": grip, "l": (-.6, -1, -.1)})


def stirring(f, n):
    """Both hands on a pole, round and round in the trough."""
    a = math.tau * f / n; c = Vector((.05 * math.cos(a), -.33 + .07 * math.sin(a), .83)); foot = Vector((-.10 * math.cos(a), -.62 - .16 * math.sin(a), .28)); d = (foot - c).normalized()
    return working(14 + 3 * math.sin(a), 5 * math.cos(a), {"r": (c + Vector((-.05, .02, 0)) - d * .02, (-1, .4, -.4)), "l": (c + Vector((.05, .02, 0)) - d * .20, (1, .4, -.4))}, {"r": d})


def captured(name):
    """Turns of the bones in a clip of the Dwarf Runner."""
    before = set(bpy.data.objects); acts = set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=os.path.join(CLIPS, name + ".glb")); new = [o for o in bpy.data.objects if o not in before]
    r = next(o for o in new if o.type == "ARMATURE"); act = next(a for a in bpy.data.actions if a not in acts); a, b = map(int, act.frame_range); out = []
    for f in range(a, b):
        scene.frame_set(f); w = {}
        for n in order:
            pb = r.pose.bones[n]; m = r.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ r.matrix_world.inverted(); w[n] = m.to_3x3().normalized()
            if n == "pelvis": w["move"] = m @ joint("pelvis") - joint("pelvis")
        out.append(w)
    for o in new: bpy.data.objects.remove(o)
    return out


clips = {"Hammer": [hammering(f, 24) for f in range(24)], "Stir": [stirring(f, 40) for f in range(40)], "Idle": captured("Idle"), "Walk": captured("Run")}
TOOLS = {"Hammer": "r", "Stir": "pole", "Idle": "lr", "Walk": ""}
keep = []
for name, frames in clips.items():
    tools = TOOLS[name]; use = [body] + [o for o in made if not (o is pole and tools != "pole") and not any(o in HAMMERS[s] and (s not in tools or tools == "pole") for s in "lr")]
    for i, w in enumerate(frames):
        pose(w); dg = depsgraph(); bm = bmesh.new(); mats = []
        for o in use:
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); at = len(mats); mats += list(me.materials); n = len(bm.faces); bm.from_mesh(me); bm.faces.ensure_lookup_table()
            for f in bm.faces[n:]: f.material_index = at
            bpy.data.meshes.remove(me)
        for v in bm.verts: v.co.x *= WIDE; v.co.y *= WIDE
        low = min(v.co.z for v in bm.verts if v.co.z > -9)
        me = bpy.data.meshes.new(f"{name}-{i:03d}"); bm.to_mesh(me); bm.free()
        for x in mats: me.materials.append(x)
        me.use_fake_user = True; keep.append(me)
    print("CLIP", name, len(frames), "frames, lowest point", round(low, 3))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
if rest:
    scene.render.engine = "BLENDER_EEVEE"; scene.render.resolution_x, scene.render.resolution_y = 1800, 1000; w = bpy.data.worlds.new("w"); scene.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.7, .7, .7, 1); scene.view_settings.view_transform = "Standard"
    show = ["Hammer-000", "Hammer-013", "Stir-000", "Idle-000", "Walk-004"]
    for r, turn in enumerate((-20, 150)):
        for k, n in enumerate(show): o = bpy.data.objects.new(n, bpy.data.meshes[n]); scene.collection.objects.link(o); o.location = ((k - 2) * 1.35, 0, 1.7 * (1 - r)); o.rotation_euler.z = math.radians(turn)
    sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); sun.data.energy = 2; sun.rotation_euler = (.7, 0, -.6); scene.collection.objects.link(sun)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); scene.collection.objects.link(cam); scene.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = 6.9; cam.location = (0, -9, 1.55 + 1.5); cam.rotation_euler = (math.radians(80), 0, 0)
    scene.render.filepath = rest[0]; bpy.ops.render.render(write_still=True)
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("DONE", len(keep))
