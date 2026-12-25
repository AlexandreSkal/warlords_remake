"""The meadow round the Gold Mine for the picture in the game (T342): grass, trodden mud,
cart tracks, stones and Dwarf Infantry (1.40 m) that only give the scale; nobody works,
because the mine comes back by itself. Textures: Poly Haven sparse_grass and
brown_mud_leaves_01, CC0."""
import math
import random

import bpy
from mathutils import Vector, noise

from solid import M, Nodes, group, lumps, stone

# Places as the picture shows them (right, up), as in scale/blockout.py, and the way they face.
SPOTS = [(-6.6, -2.4, 40), (-4.9, -4.4, 75), (-1.6, -5.9, -20), (1.7, -6.1, 200), (4.9, -4.3, 130), (6.9, -1.6, -60), (7.8, 1.7, 250), (-8.6, .8, 100)]
TURN = math.radians(45)
TRODDEN, ROAD = 4.6, 3.9  # radius of the bare ground and place of the cart way; larger at levels 2 and 3
FAR, SIDE = 27, 110  # half of the meadow with grass, and the whole ground
SEEN = None  # (right, up) in the picture -> is it in the frame; saves grass nobody sees


def world_place(x, y):
    return Vector((x * math.cos(TURN) - y * math.sin(TURN), x * math.sin(TURN) + y * math.cos(TURN), 0))


def bare(x, y):
    """How trodden the ground is, 0 to 1."""
    p = world_place(0, 0) * 0 + Vector((x, y, 0))
    d = (Vector((x + .6, y + .4, 0)).length - TRODDEN) / 2.6
    worn = 1 - min(1, max(0, d))
    road = abs(y + ROAD + .35 * math.sin(x * .33)) if x < 1 else 9  # the way of the cart, to the left
    worn = max(worn, .75 * (1 - min(1, max(0, (road - .9) / 1.1))))
    return min(1, max(0, worn + .55 * noise.noise(p * .55) + .25 * noise.noise(p * 1.7)))


def make(tex, dwarves, stage):
    n = Nodes("ground")
    uv = n.add("ShaderNodeMapping", {"Vector": n.add("ShaderNodeNewGeometry"), "Scale": (.24, .24, 1)})

    def photo(name, data=False):
        im = bpy.data.images.load(f"{tex}/{name}_2k.jpg")
        if data:
            im.colorspace_settings.name = "Non-Color"
        return n.add("ShaderNodeTexImage", {"Vector": uv}, image=im)

    grass = n.mix(1, photo("sparse_grass_diff"), (.60, .74, .48, 1), "MULTIPLY")
    mud = n.mix(.55, n.mix(1, photo("brown_mud_leaves_01_diff"), (.44, .38, .33, 1), "MULTIPLY"), (.050, .037, .025, 1))
    worn = n.add("ShaderNodeAttribute", out=2, attribute_name="bare")
    f = n.ramp(n.math("ADD", worn, n.math("MULTIPLY", n.math("SUBTRACT", n.noise(3, 8), .5), .7)), .3, .62)
    c = n.mix(f, grass, mud)
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(.25, 3), .35, .7), .45), c, (.022, .020, .012, 1))
    n.finish(c, n.add("ShaderNodeMapRange", {0: f, 3: .95, 4: .72}), 0, n.math("ADD", n.grey(c), n.math("MULTIPLY", n.noise(7, 8), .25)), .9, .06)
    M["ground"] = n.m
    M["cliff"] = stone("cliff", (.030, .028, .026, 1), (.115, .108, .10, 1))

    size, k = SIDE, round(SIDE * 30 / 11)
    verts, faces, worn_ = [], [], []
    for j in range(k + 1):
        for i in range(k + 1):
            x, y = size * (i / k - .5), size * (j / k - .5)
            b = bare(x, y)
            z = .07 * noise.noise(Vector((x * .5, y * .5, 2)))
            if x < .5:
                for side in (-.42, .42):  # ruts of the cart
                    z -= .07 * math.exp(-((y + ROAD + .35 * math.sin(x * .33) + side) / .13) ** 2)
            near = min(1, max(0, (Vector((x + .6, y + .4)).length - TRODDEN + .6) / 3))
            verts.append((x, y, z * near - .012))
            worn_.append(b)
    for j in range(k):
        for i in range(k):
            p = j * (k + 1) + i
            faces.append((p, p + 1, p + k + 2, p + k + 1))
    mesh = bpy.data.meshes.new("ground")
    mesh.from_pydata(verts, [], faces)
    mesh.attributes.new("bare", "FLOAT", "POINT").data.foreach_set("value", worn_)
    mesh.materials.append(M["ground"])
    for p in mesh.polygons:
        p.use_smooth = True
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("ground", mesh))

    # Grass: blades in tufts where nobody walks.
    g = Nodes("blade")
    tone = g.mix(g.ramp(g.noise(.6, 3), .35, .65), (.050, .070, .018, 1), (.155, .165, .05, 1))
    M["blade"] = g.finish(tone, .9, 0, None, 0)
    rnd = random.Random(9)
    verts, faces = [], []
    for _ in range(round(30000 * (FAR / 27) ** 2)):
        x, y = rnd.uniform(-FAR, FAR), rnd.uniform(-FAR, FAR)
        if SEEN and not SEEN((x + y) * .7071, (y - x) * .7071):
            continue
        if rnd.random() < bare(x, y) * 1.7 or noise.noise(Vector((x * .8, y * .8, 5))) < rnd.uniform(-.35, .25):
            continue
        for _ in range(9):
            a, h = rnd.uniform(0, 6.28), rnd.uniform(.08, .26)
            bx, by = x + rnd.gauss(0, .07), y + rnd.gauss(0, .07)
            q = len(verts)
            verts += [(bx - .018 * math.sin(a), by + .018 * math.cos(a), -.02), (bx + .018 * math.sin(a), by - .018 * math.cos(a), -.02),
                      (bx + h * .55 * math.cos(a), by + h * .55 * math.sin(a), h)]
            faces.append((q, q + 1, q + 2))
    mesh = bpy.data.meshes.new("grass")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(M["blade"])
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("grass", mesh))

    group("ground")
    loose = [((rnd.uniform(-19, 19), rnd.uniform(-19, 19), 0), rnd.uniform(.05, .17)) for _ in range(150)]
    lumps("cliff", [(p, r) for p, r in loose if max(abs(p[0]), abs(p[1])) > 2.6], .2, 2)  # none in the shaft
    for x, y, r in ((9.5, 8.2, .9), (10.9, 7.6, .7), (10.6, -6.6, .7), (11.6, -5.9, .5)):
        lumps("cliff", [(world_place(x + rnd.gauss(0, .5), y + rnd.gauss(0, .3)), r * rnd.uniform(.5, 1)) for _ in range(5)], .25, 3)

    for i, (x, y, face) in enumerate(SPOTS if dwarves else []):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=dwarves[i % len(dwarves)])
        new = [o for o in bpy.data.objects if o not in before]
        for o in new:
            if o.type == "MESH" and not o.find_armature():  # the shape glTF uses to draw bones
                o.hide_render = True
        rig = next((o for o in new if o.type == "ARMATURE"), None)
        act = rig and rig.animation_data and rig.animation_data.action
        if act:  # each at another moment of the clip
            a, b = act.frame_range
            shift = a + (b - a) * (i * .29 % 1)
            rig.animation_data.use_nla = True
            track = rig.animation_data.nla_tracks.new()
            strip = track.strips.new("pose", 0, act)
            strip.action_frame_start, strip.action_frame_end = shift, max(shift + 1, b)
            strip.extrapolation = "HOLD"
            rig.animation_data.action = None
        bpy.context.scene.frame_set(0)
        bpy.context.view_layer.update()
        deps = bpy.context.evaluated_depsgraph_get()
        z = [(o.matrix_world @ v.co).z for o in new if o.type == "MESH" and not o.hide_render for v in o.evaluated_get(deps).data.vertices]
        root = bpy.data.objects.new(f"dwarf{i}", None)
        bpy.context.scene.collection.objects.link(root)
        for o in new:
            if o.parent is None:
                o.parent = root
        s = 1.40 / (max(z) - min(z))
        root.scale = (s, s, s)
        root.location = world_place(x, y) - Vector((0, 0, min(z) * s))
        root.rotation_euler.z = math.radians(face)
        print("DWARF", i, round(s, 2), len(z))
