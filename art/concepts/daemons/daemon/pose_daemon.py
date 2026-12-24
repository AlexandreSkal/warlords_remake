"""Step 2 of the flying pose of option A (T244): pose the daemon and render him.

Usage: blender -b --python pose_daemon.py -- <work folder> <pose> <yaw> <out.png> [pixels per metre] [battle|shadow]

The body of the approved sheet becomes a simple solid (front picture before, back
picture behind), gets bones and takes the poses of the WBC2 frames: `level`,
`windup`, `strike`. A pose study, not a game model: nothing here goes to the game.
Camera 38 degrees down as in the game, orthographic. `battle` uses the sun of the
battle picture; `shadow` gives only the shadow on the ground under that sun.
"""
import sys
import math
import numpy as np
import bpy
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index("--") + 1:]
WORK, POSE, YAW, OUT = args[0] + "/", args[1], float(args[2]), args[3]
PPM = float(args[4]) if len(args) > 4 else 300
SHADOW = "shadow" in args
BATTLE = SHADOW or "battle" in args
S = 2.60 / 739            # metres per pixel of the 560 x 800 crop
CX, FEET = 278, 780

# Angles in degrees round the axes of the standing body: x < 0 swings a limb
# forward, x > 0 backward; z turns; y opens sideways. Wings: up > 0.
POSES = {
    "level": dict(pitch=72, height=2.0, wing=(24, 0), whip="coil", bones={
        "spine": (4, 0, 0), "chest": (-4, 0, 0), "neck": (-28, 0, 0), "head": (-36, 0, 0),
        "arm.R": (-72, 22, 0), "fore.R": (-42, 0, 0), "arm.L": (-62, -24, 0), "fore.L": (-34, 0, 0),
        "thigh.R": (6, 5, 0), "shin.R": (22, 0, 0), "foot.R": (32, 0, 0),
        "thigh.L": (12, -5, 0), "shin.L": (34, 0, 0), "foot.L": (32, 0, 0)}),
    "windup": dict(pitch=28, height=1.7, wing=(-34, 14), whip="up", bones={
        "spine": (6, 0, 0), "chest": (8, 0, -14), "neck": (-12, 0, 8), "head": (-14, 0, 8),
        "clav.R": (0, 14, 0), "arm.R": (0, 112, 0), "fore.R": (24, 38, 0), "arm.L": (-52, -26, 0), "fore.L": (-48, 0, 0),
        "thigh.R": (-14, 6, 0), "shin.R": (48, 0, 0), "foot.R": (28, 0, 0),
        "thigh.L": (-34, -6, 0), "shin.L": (72, 0, 0), "foot.L": (24, 0, 0)}),
    "strike": dict(pitch=58, height=2.0, wing=(40, 4), whip="down", bones={
        "spine": (12, 0, 4), "chest": (10, 0, 16), "neck": (-26, 0, -8), "head": (-22, 0, -8),
        "clav.R": (-10, 0, 0), "arm.R": (-88, 2, 0), "fore.R": (-10, 0, 0), "arm.L": (18, -62, 0), "fore.L": (-38, 0, 0),
        "thigh.R": (-22, 6, 0), "shin.R": (76, 0, 0), "foot.R": (28, 0, 0),
        "thigh.L": (4, -6, 0), "shin.L": (52, 0, 0), "foot.L": (28, 0, 0)}),
}
pose = POSES[POSE]

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def at(x, y, depth=0.0):
    """Point of the crop (its own pixels) in metres; the daemon looks along -Y."""
    return Vector(((x - CX) * S, -depth * S, (FEET - y) * S))


def link(ob):
    scene.collection.objects.link(ob)
    return ob


def material(name, image=None, colour=None, rough=0.62, two=None, bump=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    bsdf = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = rough
    if image:
        t = n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(image)
        l.new(t.outputs["Color"], bsdf.inputs["Base Color"])
        if two:
            l.new(t.outputs["Alpha"], bsdf.inputs["Alpha"])
        b = n.new("ShaderNodeBump")
        b.inputs["Distance"].default_value = bump
        l.new(t.outputs["Color"], b.inputs["Height"])
        l.new(b.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        bsdf.inputs["Base Color"].default_value = (*colour, 1)
    return m


def body():
    solid, depth = np.load(WORK + "body.npy")
    solid = solid.copy()
    step = 3
    rows, cols = range(0, 800 - step, step), range(0, 560 - step, step)
    yy, xx = np.mgrid[0:800, 0:560]
    front, back = depth * 0.92, depth * 0.92

    def bump(cx, cy, rx, ry, k):
        return k * np.exp(-((xx - cx) / rx) ** 2 - ((yy - cy) / ry) ** 2)

    # What a silhouette cannot say: brow and muzzle, gold mask, toes, chest.
    front = front + bump(278, 120, 27, 24, 17) + bump(278, 84, 28, 10, 7) + bump(278, 70, 40, 60, 6)
    front = front + bump(278, 362, 38, 45, 12) + bump(278, 205, 90, 45, 10)
    front = front + bump(180, 752, 60, 32, 62) + bump(385, 752, 60, 32, 62)
    back = back + bump(278, 70, 34, 34, 14) + bump(278, 170, 90, 50, 10)
    # Bumps fade out at the outline, where both halves meet.
    fade = np.clip(depth / 26, 0, 1)
    front, back = depth * 0.92 + (front - depth * 0.92) * fade, depth * 0.92 + (back - depth * 0.92) * fade
    # Near the outline the skin is read a little further in, so no rim shows.
    gy, gx = np.gradient(depth)
    n = np.maximum(np.hypot(gx, gy), 1e-3)
    pull = 9 * (1 - np.clip(depth / 42, 0, 1)) ** 1.5
    py, px = gy / n * pull, gx / n * pull
    verts, index, faces, uvs, mats = [], {}, [], [], []

    used = {(r, c) for r in rows for c in cols
            if sum(solid[a, b] > 0.5 for a in (r, r + step) for b in (c, c + step)) >= 3}

    def vert(r, c, side):
        # Both halves share the points of the outline, or the body has a slit.
        rim = any((a, b) not in used for a in (r - step, r) for b in (c - step, c))
        key = (r, c, 0 if rim else side)
        if key not in index:
            d = 0 if rim else (front[r, c] if side > 0 else -back[r, c])
            index[key] = len(verts)
            verts.append(at(c, r, d))
        return index[key]

    for r in rows:
        for c in cols:
            quad = [(r, c), (r, c + step), (r + step, c + step), (r + step, c)]
            if (r, c) not in used:
                continue
            for side in (1, -1):
                q = quad[::-1] if side > 0 else quad
                f = [vert(a, b, side) for a, b in q]
                if side < 0 and set(f) == set(faces[-1]):
                    continue
                faces.append(f)
                n = (verts[f[1]] - verts[f[0]]).cross(verts[f[2]] - verts[f[1]])
                sole = r > 720 and n.length > 0 and abs(n.normalized().z) > 0.6
                mats.append(2 if sole else 0 if side > 0 else 1)
                for a, b in q:
                    a, b = a + py[a, b], b + px[a, b]
                    if side > 0:
                        uvs.append((b / 560, 1 - a / 800))
                    else:
                        # The back picture is seen from behind, a little lower.
                        uvs.append((1 - (b - 2) / 560, 1 - (a * 0.985 + 9) / 800))
    me = bpy.data.meshes.new("body")
    me.from_pydata(verts, [], faces)
    layer = me.uv_layers.new()
    layer.data.foreach_set("uv", np.array(uvs).ravel())
    me.materials.append(material("front", WORK + "front.png", bump=0.012))
    me.materials.append(material("back", WORK + "back.png", bump=0.012))
    me.materials.append(material("sole", colour=(0.21, 0.035, 0.024)))
    me.polygons.foreach_set("material_index", mats)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    ob = link(bpy.data.objects.new("body", me))
    sm = ob.modifiers.new("smooth", "LAPLACIANSMOOTH")
    sm.iterations, sm.lambda_factor = 2, 0.6
    return ob


BONES = [  # name, head, tail in the enlarged crop (twice the pixels), parent
    ("root", (556, 800), (556, 700), None), ("spine", (556, 700), (556, 520), "root"),
    ("chest", (556, 520), (556, 300), "spine"), ("neck", (556, 300), (556, 230), "chest"),
    ("head", (556, 230), (556, 90), "neck"),
    ("clav.R", (500, 330), (315, 365), "chest"), ("arm.R", (315, 365), (228, 610), "clav.R"),
    ("fore.R", (228, 610), (205, 850), "arm.R"), ("hand.R", (205, 850), (225, 985), "fore.R"),
    ("clav.L", (612, 330), (805, 365), "chest"), ("arm.L", (805, 365), (890, 610), "clav.L"),
    ("fore.L", (890, 610), (908, 850), "arm.L"), ("hand.L", (908, 850), (890, 980), "fore.L"),
    ("thigh.R", (440, 830), (425, 1130), "root"), ("shin.R", (425, 1130), (385, 1430), "thigh.R"),
    ("foot.R", (385, 1430), (365, 1550), "shin.R"),
    ("thigh.L", (670, 830), (700, 1130), "root"), ("shin.L", (700, 1130), (735, 1430), "thigh.L"),
    ("foot.L", (735, 1430), (755, 1550), "shin.L")]


def rig(ob):
    data = bpy.data.armatures.new("bones")
    arm = link(bpy.data.objects.new("bones", data))
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for name, head, tail, parent in BONES:
        b = data.edit_bones.new(name)
        b.head, b.tail = at(head[0] / 2, head[1] / 2), at(tail[0] / 2, tail[1] / 2)
        if parent:
            b.parent = data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    ob.select_set(True)
    arm.select_set(True)
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    for m in ob.modifiers:
        if m.type == "ARMATURE":
            m.use_deform_preserve_volume = True
    for name, (x, y, z) in pose["bones"].items():
        rest = data.bones[name].matrix_local.to_3x3()
        r = (Matrix.Rotation(math.radians(z), 3, "Z") @ Matrix.Rotation(math.radians(y), 3, "Y")
             @ Matrix.Rotation(math.radians(x), 3, "X"))
        pb = arm.pose.bones[name]
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (rest.inverted() @ r @ rest).to_quaternion()
    return arm


def wing(arm, side):
    """The cut wing as a curved sheet, hinged along the spine at the shoulder blade."""
    im = bpy.data.images.load(WORK + "wing.png")
    w, h = im.size
    alpha = np.array(im.pixels[:], "f").reshape(h, w, 4)[::-1]
    k = 2 / 3 * S
    nx, ny = 90, 96
    raise_, sweep = pose["wing"]
    verts, faces, uvs = [], [], []
    dark = alpha[..., :3].max(axis=2)
    for j in range(ny + 1):
        for i in range(nx + 1):
            px, py = i / nx * (w - 1), j / ny * (h - 1)
            out, up = (986 - px) * k, (665 - py) * k
            # Raised or beaten down: the sheet bends more towards the tip.
            a = math.radians(raise_) * (0.75 + 0.5 * max(out, 0) / 2.4)
            y = math.sin(a) * out + 0.10 * math.sin(max(up, 0) * 1.4)
            verts.append((side * math.cos(a) * out, y, up))
    for j in range(ny):
        for i in range(nx):
            block = alpha[j * h // ny:(j + 1) * h // ny + 1, i * w // nx:(i + 1) * w // nx + 1, 3]
            if block.max() < 0.3:
                continue
            q = [j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i]
            faces.append(q)
            uvs += [(i / nx, 1 - j / ny), ((i + 1) / nx, 1 - j / ny), ((i + 1) / nx, 1 - (j + 1) / ny), (i / nx, 1 - (j + 1) / ny)]
    me = bpy.data.meshes.new("wing")
    me.from_pydata(verts, [], faces)
    me.uv_layers.new().data.foreach_set("uv", np.array(uvs).ravel())
    me.materials.append(bpy.data.materials.get("wing") or material("wing", WORK + "wing.png", two=True, rough=0.7, bump=0.03))
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    ob = link(bpy.data.objects.new("wing", me))
    # On the shoulder blades, behind the chest.
    joint = at(CX + side * 30, 178, -78)
    ob.parent, ob.parent_type, ob.parent_bone = arm, "BONE", "chest"
    bpy.context.view_layer.update()
    pb = arm.pose.bones["chest"]
    turn = Matrix.Rotation(math.radians(sweep * side), 4, "Y")
    ob.matrix_world = arm.matrix_world @ pb.matrix @ arm.data.bones["chest"].matrix_local.inverted() @ Matrix.Translation(joint) @ turn
    return ob


def tube(points, r0, r1, name="whip"):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", 1.0, 4, True
    sp = cu.splines.new("NURBS")
    sp.points.add(len(points) - 1)
    sp.use_endpoint_u, sp.order_u, sp.resolution_u = True, 4, 10
    for i, p in enumerate(points):
        sp.points[i].co = (*p, 1)
        sp.points[i].radius = r0 + (r1 - r0) * i / (len(points) - 1)
    m = bpy.data.materials.get("leather")
    if not m:
        m = material("leather", colour=(0.055, 0.026, 0.014), rough=0.55)
        n, l = m.node_tree.nodes, m.node_tree.links
        wave = n.new("ShaderNodeTexWave")
        wave.inputs["Scale"].default_value = 14
        wave.inputs["Distortion"].default_value = 1
        b = n.new("ShaderNodeBump")
        b.inputs["Distance"].default_value = 0.02
        l.new(wave.outputs["Color"], b.inputs["Height"])
        l.new(b.outputs["Normal"], next(x for x in n if x.type == "BSDF_PRINCIPLED").inputs["Normal"])
    cu.materials.append(m)
    return link(bpy.data.objects.new(name, cu))


def whip(arm, forward):
    pb = arm.pose.bones["hand.R"]
    m = arm.matrix_world
    head, tail = m @ pb.head, m @ pb.tail
    grip = head.lerp(tail, 0.72)
    axis = (tail - head).normalized()
    down = Vector((0, 0, -1))
    side = forward.cross(Vector((0, 0, 1))).normalized()
    if pose["whip"] == "coil":
        pts = []
        for i in range(43):
            a = i / 12 * 2 * math.pi
            r = 0.20 + 0.045 * math.sin(a * 0.31)
            pts.append(grip + down * (r - r * math.cos(a)) + (forward * 0.4 + side * 0.75) * (r * math.sin(a)) + forward * (0.05 * math.sin(a * 0.45)))
        pts += [pts[-1] + down * 0.08 + side * 0.08, pts[-1] + down * 0.3 + side * 0.1, pts[-1] + down * 0.5 + side * 0.06]
        tube(pts, 0.024, 0.018)
    elif pose["whip"] == "down":
        end = Vector((grip.x, grip.y, 0.05)) + forward * 1.55
        pts = [grip - axis * 0.08, grip + axis * 0.18]
        for t in (0.25, 0.45, 0.65, 0.85, 1.0):
            pts.append((grip + axis * 0.18).lerp(end, t) + Vector((0, 0, 0.16)) * math.sin(math.pi * t) + side * (0.05 * math.sin(t * 7)))
        pts += [end + forward * 0.22 + Vector((0, 0, 0.10)), end + forward * 0.36 + Vector((0, 0, 0.26))]
        tube(pts, 0.032, 0.011)
    else:
        up = Vector((0, 0, 1))
        path = [(0, 0, 0), (0.05, 0.22, 0.05), (0.18, 0.5, 0.12), (0.05, 0.85, -0.05), (-0.22, 1.1, -0.1), (-0.3, 1.4, 0.1),
                (-0.1, 1.65, 0.2), (0.2, 1.75, 0.1), (0.42, 1.62, 0), (0.45, 1.42, 0)]
        tube([grip + forward * -f + up * u + side * s for f, u, s in path], 0.032, 0.011)


ob = body()
arm = rig(ob)
hips = at(278, 400)
yaw = Matrix.Rotation(math.radians(YAW), 4, "Z")
arm.matrix_world = (Matrix.Translation((0, 0, pose["height"])) @ yaw
                    @ Matrix.Rotation(math.radians(pose["pitch"]), 4, "X") @ Matrix.Translation(-hips))
bpy.context.view_layer.update()
for side in (-1, 1):
    wing(arm, side)
whip(arm, yaw.to_3x3() @ Vector((0, -1, 0)))

# Sun of the battle picture: shadows go right and towards the camera.
sun = link(bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")))
way = Vector((1.143, -0.64, -1)) if BATTLE else Vector((0.45, 0.75, -1))
sun.rotation_euler = way.to_track_quat("-Z", "Y").to_euler()
sun.data.energy, sun.data.angle = (4.6, 0.03) if BATTLE else (2.3, 0.35)
sun.data.color = (1, 0.9, 0.78) if BATTLE else (1, 1, 1)
world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.75, 0.82, 1, 1) if BATTLE else (1, 1, 1, 1)
bg.inputs["Strength"].default_value = 0.22 if BATTLE else 0.45
if SHADOW:
    me = bpy.data.meshes.new("ground")
    me.from_pydata([(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [], [(0, 1, 2, 3)])
    link(bpy.data.objects.new("ground", me)).is_shadow_catcher = True
    for o in scene.objects:
        if o.name != "ground":
            o.visible_camera = False

# The point (0, 0, 0) under the hips is the middle of the picture, 3 m up the frame.
size = 17.0 if SHADOW else 8.5 if BATTLE else 7.0
cam = link(bpy.data.objects.new("cam", bpy.data.cameras.new("cam")))
cam.data.type, cam.data.ortho_scale = "ORTHO", size
tilt = math.radians(90 - 38)
back = Vector((0, -math.sin(tilt), math.cos(tilt)))
cam.rotation_euler = (tilt, 0, 0)
cam.location = back * 20 + (Vector((0, 0, 0)) if BATTLE else Vector((0, 0, pose["height"])))
scene.camera = cam
r = scene.render
r.engine = "CYCLES"
r.resolution_x = r.resolution_y = int(size * PPM)
r.film_transparent = True
r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"
scene.cycles.samples = 12 if SHADOW else 32
scene.cycles.use_denoising = True
scene.cycles.transparent_max_bounces = 16
scene.view_settings.view_transform = "Standard"
r.filepath = OUT
bpy.ops.render.render(write_still=True)
