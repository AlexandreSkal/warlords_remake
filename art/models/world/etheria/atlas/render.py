"""Photograph a square of region.py from the fixed camera of the campaign map (T716).

    blender -b --python render.py -- <region folder> --out picture.png [--ppu 96] [--window x0,y0,x1,y1] [--samples 48]

--ppu is pixels for a unit of the world (1/200 of it); --window is what is taken, in units of the world picture: x to the east, y down the
picture, see `atlas.py`. The camera has no perspective and always the same slope, so that pictures taken one by one fit together.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parents[1]))
from climates import PLANTS  # noqa: E402

STEEP = math.radians(48)           # how far below the horizon the camera looks
SCANS = Path.home() / "Projects/warlords/unreal/WarlordsSpike/SourceArt/PolyHaven"
EDGE = 24                          # pixels more on each side of a plate
MEAN = {}


def arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--ppu", type=float, default=96)
    parser.add_argument("--window")
    parser.add_argument("--plates", type=int, help="take the window in squares of so many pixels, --out is their folder; those already there stay")
    parser.add_argument("--most", type=int, default=6, help="plates in one run: Blender keeps some memory of each; run again until it says ALL PLATES")
    parser.add_argument("--samples", type=int, default=48)
    parser.add_argument("--scans", type=Path, default=SCANS)
    return parser.parse_args(sys.argv[sys.argv.index("--") + 1:])


def put(name, data):
    thing = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(thing)
    return thing


def land(height, frame):
    n, cell = height.shape[0], frame["units"] / frame["n"]
    at = (np.arange(n, dtype=np.float32) + 0.5) * cell
    points = np.empty((n, n, 3), np.float32)
    points[..., 0], points[..., 1], points[..., 2] = frame["west"] + at[None, :], frame["north"] - at[:, None], height
    first = np.arange(n * n, dtype=np.int32).reshape(n, n)
    faces = np.stack([first[1:, :-1], first[1:, 1:], first[:-1, 1:], first[:-1, :-1]], -1).reshape(-1)
    mesh = bpy.data.meshes.new("land")
    mesh.vertices.add(n * n)
    mesh.vertices.foreach_set("co", points.ravel())
    mesh.loops.add(len(faces))
    mesh.loops.foreach_set("vertex_index", faces)
    mesh.polygons.add(len(faces) // 4)
    mesh.polygons.foreach_set("loop_start", np.arange(0, len(faces), 4, dtype=np.int32))
    mesh.polygons.foreach_set("use_smooth", np.ones(len(faces) // 4, bool))
    mesh.update(calc_edges=True)
    return put("land", mesh)


class Nodes:
    """A material written as calls; sockets are given by name or, after _, by number."""

    def __init__(self, name, frame=None):
        self.material, self.frame = bpy.data.materials.new(name), frame
        self.material.use_nodes = True
        self.tree = self.material.node_tree
        self.shader = next(n for n in self.tree.nodes if n.type == "BSDF_PRINCIPLED")

    def add(self, kind, out=0, settings=None, **inputs):
        node = self.tree.nodes.new("ShaderNode" + kind)
        for key, value in (settings or {}).items():
            setattr(node, key, value)
        self.feed(node, inputs)
        return node.outputs[out]

    def feed(self, node, inputs):
        for key, value in inputs.items():
            socket = node.inputs[int(key[1:])] if key[0] == "_" else node.inputs[key.replace("_", " ")]
            if isinstance(value, bpy.types.NodeSocket):
                self.tree.links.new(value, socket)
            else:
                socket.default_value = value

    def math(self, kind, a, b=0.0, c=0.0):
        return self.add("Math", settings={"operation": kind}, _0=a, _1=b, _2=c)

    def mix(self, a, b, part):
        return self.add("Mix", 2, {"data_type": "RGBA"}, _0=part, _6=a, _7=b)

    def laid(self, path, data=True):
        """A picture of region.py over the whole square."""
        west, north, units = (self.frame[key] for key in ("west", "north", "units"))
        place = self.add("Mapping", _0=self.add("NewGeometry"), _1=(-west / units, 1 - north / units, 0), _3=(1 / units, 1 / units, 1))
        image = bpy.data.images.load(str(path), check_existing=True)
        if data:
            image.colorspace_settings.name = "Non-Color"
        return self.add("TexImage", settings={"image": image, "extension": "EXTEND", "interpolation": "Cubic"}, _0=place)

    def scan(self, path, size, data=False):
        """A scanned material from three sides, `size` units wide."""
        image = bpy.data.images.load(str(path), check_existing=True)
        if data:
            image.colorspace_settings.name = "Non-Color"
        if path not in MEAN:
            pixels = np.empty(len(image.pixels), np.float32)
            image.pixels.foreach_get(pixels)
            MEAN[path] = pixels.reshape(-1, 4)[::97, :3].mean(0)
        warp = self.add("TexNoise", 1, _0=self.add("NewGeometry"), Scale=0.6, Detail=2.0)
        bent = self.add("VectorMath", settings={"operation": "MULTIPLY_ADD"}, _0=warp, _1=(0.5, 0.5, 0.5), _2=self.add("NewGeometry"))
        place = self.add("Mapping", _0=bent, _3=(1 / size, 1 / size, 1 / size))
        return self.add("TexImage", settings={"image": image, "projection": "BOX", "projection_blend": 0.3}, _0=place), MEAN[path]

    def dyed(self, path, size, tint, keep):
        """The grain of a scan in the colour of the kingdom; `keep` is how much of its own colour stays."""
        near, mean = self.scan(path, size)
        far, _ = self.scan(path, size * 2.7)
        colour = self.mix(near, far, self.add("MapRange", _0=self.add("TexNoise", _0=self.add("NewGeometry"), Scale=0.5, Detail=3.0), _1=0.4, _2=0.6))
        grain = self.add("VectorMath", settings={"operation": "DIVIDE"}, _0=colour, _1=tuple(max(float(part), 0.01) for part in mean))
        ours = self.add("VectorMath", settings={"operation": "MULTIPLY"}, _0=grain, _1=tint[:3] if isinstance(tint, tuple) else tint)
        return self.mix(ours, colour, keep)


def ground(folder, frame, scans):
    m = Nodes("ground", frame)

    def file(name):
        inside = scans / name / f"{name}_diff_2k.jpg"
        return inside if inside.exists() else next((scans / name / "textures").glob("*diff*"))

    tint = m.laid(folder / "tint.png", False)
    cover, cover2 = (m.add("SeparateColor", settings={}, _0=m.laid(folder / f"{name}.png")).node.outputs for name in ("cover", "cover2"))
    grass = m.mix(m.dyed(file("leafy_grass"), 2.6, tint, 0.12), m.dyed(file("forest_leaves_04"), 1.9, tint, 0.05), 0.3)
    dry = m.mix(m.dyed(file("dry_ground_rocks"), 3.2, tint, 0.2), m.dyed(file("sandy_gravel_02"), 4.5, tint, 0.1), 0.45)
    stone = m.mix(m.dyed(file("rock_face_02"), 2.4, m.mix(tint, (0.17, 0.165, 0.16, 1), m.math("SUBTRACT", 0.72, m.math("MULTIPLY", cover[2], 0.62))), 0.15),
                  m.dyed(file("aerial_rocks_02"), 3.4, m.mix(tint, (0.21, 0.20, 0.19, 1), 0.45), 0.1), 0.4)
    snow = m.dyed(file("snow_field_aerial"), 5.0, (0.80, 0.85, 0.93, 1), 0.0)
    sand = m.dyed(file("coast_sand_01"), 2.5, (0.50, 0.41, 0.27, 1), 0.2)
    floor = m.dyed(file("forest_leaves_04"), 1.6, (0.035, 0.042, 0.018, 1), 0.1)
    colour = m.mix(grass, dry, cover[2])
    colour = m.mix(colour, (0.05, 0.075, 0.022, 1), m.math("MULTIPLY", cover2[2], 0.35))
    colour = m.mix(colour, floor, m.math("MULTIPLY", cover2[0], 0.85))
    cover3 = m.add("SeparateColor", settings={}, _0=m.laid(folder / "cover3.png")).node.outputs
    mud = m.mix(m.dyed(file("dry_ground_rocks"), 2.2, tint, 0.0), m.dyed(file("forest_leaves_04"), 1.3, tint, 0.0), 0.5)
    colour = m.mix(colour, mud, m.math("MULTIPLY", cover3[1], 0.9))
    colour = m.mix(colour, sand, m.math("MULTIPLY", cover2[1], 0.8))
    colour = m.mix(colour, stone, cover[0])
    colour = m.mix(colour, snow, cover[1])
    track = m.dyed(file("sandy_gravel_02"), 1.1, m.mix(m.mix(tint, (0.60, 0.50, 0.36, 1), 0.72), (0.092, 0.083, 0.062, 1), cover3[1]), 0.1)
    colour = m.mix(colour, track, m.math("MULTIPLY", cover3[0], 0.9))
    rough, _ = m.scan(file("aerial_rocks_02"), 1.7)
    grain = m.math("ADD", m.add("RGBToBW", _0=rough), m.math("MULTIPLY", m.add("TexNoise", _0=m.add("NewGeometry"), Scale=14.0, Detail=5.0, Roughness=0.65), 0.7))
    m.feed(m.shader, {"Base_Color": colour, "Roughness": m.math("SUBTRACT", 0.93, m.math("MULTIPLY", cover3[1], 0.35)), "Specular_IOR_Level": 0.15,
                      "Normal": m.add("Bump", Strength=m.math("SUBTRACT", 0.75, m.math("MULTIPLY", cover[1], 0.5)), Distance=0.03, Height=grain)})
    return m.material


def water(folder, frame):
    m = Nodes("water", frame)
    parts = m.add("SeparateColor", _0=m.laid(folder / "water.png")).node.outputs
    colour = m.mix((0.014, 0.066, 0.072, 1), (0.004, 0.020, 0.040, 1), parts[0])
    broad = m.add("TexNoise", _0=m.add("NewGeometry"), Scale=0.16, Detail=5.0, Roughness=0.6)
    colour = m.mix(colour, (0.006, 0.040, 0.058, 1), m.add("MapRange", _0=broad, _1=0.45, _2=0.75, _4=0.55))
    colour = m.mix(colour, (0.034, 0.075, 0.055, 1), m.math("MULTIPLY", parts[2], 0.6))
    cover = m.add("SeparateColor", _0=m.laid(folder / "cover3.png")).node.outputs
    river = m.mix((0.040, 0.066, 0.048, 1), (0.008, 0.034, 0.040, 1), parts[0])
    colour = m.mix(colour, river, m.math("MULTIPLY", cover[2], 0.85))
    # The water of a swamp is brown, with green scum in patches.
    scum = m.add("MapRange", _0=m.add("TexNoise", _0=m.add("NewGeometry"), Scale=2.6, Detail=9.0, Roughness=0.72), _1=0.52, _2=0.70)
    murk = m.mix(m.mix((0.030, 0.032, 0.014, 1), (0.012, 0.017, 0.010, 1), parts[0]), (0.058, 0.076, 0.018, 1), m.math("MULTIPLY", scum, 0.75))
    colour = m.mix(colour, murk, m.math("MULTIPLY", cover[1], 0.95))
    colour = m.mix(colour, (0.72, 0.79, 0.80, 1), parts[1])
    waves = m.add("TexNoise", _0=m.add("NewGeometry"), Scale=5.0, Detail=6.0, Roughness=0.6, Distortion=0.5)
    m.feed(m.shader, {"Base_Color": colour, "Roughness": 0.3, "Specular_IOR_Level": 0.22, "Normal": m.add("Bump", Strength=0.3, Distance=0.03, Height=waves)})
    return m.material


def leaves(name, dark, bright):
    m = Nodes(name)
    own, clump = m.add("ObjectInfo", "Random"), m.add("TexNoise", _0=m.add("NewGeometry"), Scale=0.9, Detail=3.0)
    broad = m.math("MULTIPLY", m.math("SUBTRACT", m.add("TexNoise", _0=m.add("NewGeometry"), Scale=0.17, Detail=4.0), 0.5), 1.5)
    part = m.add("MapRange", _0=m.math("ADD", m.math("ADD", m.math("MULTIPLY", own, 0.55), m.math("MULTIPLY", clump, 0.9)), broad), _1=0.3, _2=1.1)
    colour = m.mix((*dark, 1), (*bright, 1), part)
    up = m.add("SeparateXYZ", 2, _0=m.add("NewGeometry", "Normal"))
    cold = m.add("Attribute", "Fac", {"attribute_type": "INSTANCER", "attribute_name": "frost"})
    white = m.math("MULTIPLY", m.add("MapRange", _0=m.math("ABSOLUTE", up), _1=0.15, _2=0.75), cold)
    m.feed(m.shader, {"Base_Color": m.mix(colour, (0.72, 0.78, 0.86, 1), white), "Roughness": 0.8, "Specular_IOR_Level": 0.2})
    return m.material


def tree(name, material, bark, quads, trunk):
    """quads: n x 4 x 3 leaves; trunk: height and thickness."""
    high, thick = trunk
    ring = [(math.cos(i * math.tau / 5), math.sin(i * math.tau / 5)) for i in range(5)]
    points = [(thick * x, thick * y, 0) for x, y in ring] + [(0, 0, high)]
    faces = [(i, (i + 1) % 5, 5) for i in range(5)]
    start = len(points)
    points += [tuple(p) for quad in quads for p in quad]
    faces += [tuple(start + i * 4 + k for k in range(4)) for i in range(len(quads))]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    mesh.materials.append(material)
    mesh.materials.append(bark)
    mesh.polygons.foreach_set("material_index", [1] * 5 + [0] * len(quads))
    thing = put(name, mesh)
    thing.hide_render = thing.hide_viewport = True
    return thing


def leaf(centre, along, across):
    return [centre - along - across, centre + along - across * 0.6, centre + along * 1.25 + across * 0.2, centre - along * 0.6 + across]


def conifer(rng):
    """Boughs in tiers that hang a little, each a fan of narrow quads."""
    quads, high = [], 0.36
    for tier in range(13):
        up = tier / 12
        z, reach = 0.05 + (high - 0.05) * up, 0.105 * (1 - up) ** 0.85 + 0.008
        for bough in range(int(11 - 5 * up)):
            turn = rng.uniform(0, math.tau)
            out, side = np.array([math.cos(turn), math.sin(turn), -0.42]), np.array([-math.sin(turn), math.cos(turn), 0])
            long = reach * rng.uniform(0.75, 1.15)
            for step in range(4):
                centre = np.array([0, 0, z]) + out * long * (step + 0.6) / 4
                wide = long * 0.24 * (1.25 - step * 0.22)
                quads.append(leaf(centre, side * wide + out * wide * 0.4, out * long * 0.16 + np.array([0, 0, rng.uniform(-0.004, 0.008)])))
    return quads, (high, 0.010)


def crown(rng, wide=0.125, high=0.30, count=950, flat=0.8):
    """Clumps of small leaves on a few boughs, open between them."""
    clumps = [np.array([rng.normal(0, 0.45) * wide, rng.normal(0, 0.45) * wide, high * rng.uniform(0.45, 0.85)]) for _ in range(9)]
    quads = []
    for _ in range(count):
        middle, size = clumps[rng.integers(len(clumps))], wide * 0.52
        way = rng.normal(size=3)
        way /= np.linalg.norm(way)
        way[2] = abs(way[2]) if rng.random() < 0.75 else way[2]
        centre = middle + way * size * rng.uniform(0.75, 1.05) * np.array([1, 1, flat])
        along = np.cross(way + rng.normal(0, 0.45, 3), rng.normal(size=3))
        along *= 0.0135 / max(np.linalg.norm(along), 1e-6)
        across = np.cross(way + rng.normal(0, 0.45, 3), along)
        across *= 0.011 / max(np.linalg.norm(across), 1e-6)
        quads.append(leaf(centre, along, across))
    return quads, (high * 0.6, 0.012)


def bare(rng):
    quads = []
    for number in range(16):
        turn, z = number * 2.4, rng.uniform(0.08, 0.22)
        out = np.array([math.cos(turn), math.sin(turn), 0.8]) * rng.uniform(0.04, 0.09)
        quads.append(leaf(np.array([0, 0, z]) + out / 2, out / 2, np.array([-math.sin(turn), math.cos(turn), 0]) * 0.004))
    return quads, (0.27, 0.014)


def mangrove(rng):
    """A broad, ragged crown on high roots."""
    quads, _ = crown(rng, 0.135, 0.27, 620, 0.45)
    for number in range(9):
        turn = number * math.tau / 9 + rng.uniform(-0.2, 0.2)
        out = np.array([math.cos(turn), math.sin(turn), 0])
        quads.append(leaf(np.array([0, 0, 0.055]) + out * 0.035, out * 0.035 - np.array([0, 0, 0.055]), np.array([-out[1], out[0], 0]) * 0.004))
    return quads, (0.20, 0.011)


def reed(rng):
    quads = []
    for _ in range(26):
        at, turn = np.append(rng.normal(0, 0.028, 2), 0), rng.uniform(0, math.tau)
        up = np.array([rng.normal(0, 0.012), rng.normal(0, 0.012), rng.uniform(0.022, 0.045)])
        quads.append(leaf(at + up, up, np.array([math.cos(turn), math.sin(turn), 0]) * 0.0028))
    return quads, (0.01, 0.001)


GROWN = {"conifer": conifer, "dead": bare, "mangrove": mangrove, "reed": reed}
COLOURS = {"round": ((0.020, 0.050, 0.010), (0.095, 0.150, 0.022)), "conifer": ((0.008, 0.028, 0.012), (0.036, 0.075, 0.026)),
           "palm": ((0.020, 0.065, 0.010), (0.095, 0.150, 0.020)), "violet": ((0.050, 0.110, 0.120), (0.290, 0.075, 0.330)),
           "dusk": ((0.014, 0.018, 0.026), (0.060, 0.034, 0.078)), "gold": ((0.120, 0.075, 0.015), (0.300, 0.160, 0.030)),
           "yellow": ((0.230, 0.150, 0.012), (0.440, 0.300, 0.028)), "dead": ((0.030, 0.023, 0.018), (0.075, 0.058, 0.045)),
           "mangrove": ((0.016, 0.028, 0.010), (0.082, 0.094, 0.026)), "reed": ((0.055, 0.060, 0.016), (0.170, 0.150, 0.045))}
SHAPES = 4


def forest(data):
    rng = np.random.default_rng(9)
    bark = Nodes("trunk")
    bark.feed(bark.shader, {"Base_Color": (0.045, 0.032, 0.022, 1), "Roughness": 0.95})
    for number, name in enumerate(PLANTS):
        of_kind = np.flatnonzero(data["kind"] == number)
        if not len(of_kind):
            continue
        material = leaves(name, *COLOURS[name])
        for form in range(SHAPES):
            chosen = of_kind[form::SHAPES]
            quads, trunk = GROWN.get(name, crown)(rng)
            source = tree(f"{name}-{form}", material, bark.material, quads, trunk)
            cloud = bpy.data.meshes.new(f"{name}-{form}-places")
            cloud.vertices.add(len(chosen))
            cloud.vertices.foreach_set("co", data["at"][chosen].ravel())
            for key in ("size", "frost"):
                cloud.attributes.new(key, "FLOAT", "POINT").data.foreach_set("value", data[key][chosen])
            cloud.update()
            group = bpy.data.node_groups.new(f"plant-{name}-{form}", "GeometryNodeTree")
            for way in ("INPUT", "OUTPUT"):
                group.interface.new_socket("Geometry", in_out=way, socket_type="NodeSocketGeometry")
            add, join = group.nodes.new, group.links.new
            start, end, plant = add("NodeGroupInput"), add("NodeGroupOutput"), add("GeometryNodeInstanceOnPoints")
            shape, turn, size = add("GeometryNodeObjectInfo"), add("FunctionNodeRandomValue"), add("GeometryNodeInputNamedAttribute")
            shape.inputs["Object"].default_value, shape.inputs["As Instance"].default_value = source, True
            turn.data_type, size.data_type = "FLOAT_VECTOR", "FLOAT"
            turn.inputs[0].default_value, turn.inputs[1].default_value = (-0.07, -0.07, 0), (0.07, 0.07, 6.283)
            size.inputs["Name"].default_value = "size"
            join(start.outputs[0], plant.inputs["Points"])
            join(shape.outputs["Geometry"], plant.inputs["Instance"])
            join(turn.outputs[0], plant.inputs["Rotation"])
            join(size.outputs[0], plant.inputs["Scale"])
            join(plant.outputs[0], end.inputs[0])
            put(f"{name}-{form}-planted", cloud).modifiers.new("plant", "NODES").node_group = group


def bridges(spans):
    """A deck of planks from bank to bank, a little arched, with rails."""
    wood = Nodes("planks")
    grain = wood.add("TexNoise", _0=wood.add("NewGeometry"), Scale=30.0, Detail=3.0)
    wood.feed(wood.shader, {"Base_Color": wood.mix((0.075, 0.048, 0.028, 1), (0.19, 0.13, 0.075, 1), grain), "Roughness": 0.9})
    points, faces = [], []

    def beam(a, b, side, half, thick):
        first = len(points)
        for end in (a, b):
            points.extend(end + side * x * half + Vector((0, 0, z * thick)) for x, z in ((-1, 0), (1, 0), (1, -1), (-1, -1)))
        faces.extend([(first, first + 1, first + 5, first + 4), (first + 3, first + 7, first + 6, first + 2), (first, first + 4, first + 7, first + 3),
                      (first + 1, first + 2, first + 6, first + 5), (first, first + 3, first + 2, first + 1), (first + 4, first + 5, first + 6, first + 7)])

    for x0, y0, x1, y1 in spans:
        start, end = Vector((x0, y0, 0.035)), Vector((x1, y1, 0.035))
        way = end - start
        side, count = Vector((-way.y, way.x, 0)).normalized(), max(4, round(way.length / 0.05))
        deck = [start + way * (i / count) + Vector((0, 0, min(0.05, way.length * 0.06) * math.sin(math.pi * i / count))) for i in range(count + 1)]
        for i, (a, b) in enumerate(zip(deck, deck[1:])):
            beam(a + (b - a) * 0.06, b, side, 0.085, 0.014)
            for hand in (-1, 1):
                rail = side * 0.08 * hand
                beam(a + rail + Vector((0, 0, 0.045)), b + rail + Vector((0, 0, 0.045)), side, 0.006, 0.010)
                if i % 3 == 0:
                    beam(a + rail + Vector((0, 0, 0.045)), a + rail + way.normalized() * 0.012 + Vector((0, 0, 0.045)), side, 0.006, 0.12)
    if points:
        mesh = bpy.data.meshes.new("bridges")
        mesh.from_pydata(points, [], faces)
        mesh.materials.append(wood.material)
        put("bridges", mesh)


def light(scene):
    sun = put("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle, sun.data.color = 5.6, math.radians(1.5), (1.0, 0.90, 0.75)
    sun.rotation_euler = Vector((-0.80, 0.30, 0.72)).to_track_quat("Z", "Y").to_euler()       # low, from the west and a little behind
    scene.world = bpy.data.worlds.new("sky")
    scene.world.use_nodes = True
    back = next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND")
    back.inputs[0].default_value, back.inputs[1].default_value = (0.42, 0.56, 0.80, 1), 1.0


def aim(scene, window, ppu):
    """The window of the world picture. Its y is how far down the picture a point of the sea lies: north 100 is y 0."""
    x0, y0, x1, y1 = window
    data = scene.camera.data
    data.type, data.clip_end = "ORTHO", 2000
    data.sensor_fit = "HORIZONTAL"
    data.ortho_scale = x1 - x0
    scene.render.resolution_x, scene.render.resolution_y = round((x1 - x0) * ppu), round((y1 - y0) * ppu)
    middle = Vector(((x0 + x1) / 2, 100 - (y0 + y1) / 2 / math.sin(STEEP), 0))
    look = Vector((0, math.cos(STEEP), -math.sin(STEEP)))
    scene.camera.location = middle - look * 500
    scene.camera.rotation_euler = (math.pi / 2 - STEEP, 0, 0)


def plate(options, x, y):
    """Named after its corner on the picture of the whole world."""
    return options.out.resolve() / f"{x + round(100 * options.ppu)}_{y}.png"


def main():
    options = arguments()
    folder = options.folder.resolve()
    frame, data = json.loads((folder / "region.json").read_text()), np.load(folder / "region.npz")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    land(data["height"], frame).data.materials.append(ground(folder, frame, options.scans))
    west, north, units = frame["west"], frame["north"], frame["units"]
    sea = bpy.data.meshes.new("sea")
    sea.from_pydata([(west, north - units, 0), (west + units, north - units, 0), (west + units, north, 0), (west, north, 0)], [], [(0, 1, 2, 3)])
    sea.materials.append(water(folder, frame))
    put("sea", sea)
    forest({key: data[key] for key in ("at", "kind", "size", "frost")})
    bridges(frame.get("bridges", []))
    light(scene)
    scene.camera = put("camera", bpy.data.cameras.new("camera"))
    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.use_adaptive_sampling = options.samples, True, True
    scene.cycles.adaptive_threshold, scene.cycles.max_bounces = 0.03, 3
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except TypeError as error:
        print(error)
    scene.view_settings.exposure = 0.45
    window = [float(part) for part in options.window.split(",")] if options.window else [west, (100 - north) * math.sin(STEEP), west + units, (100 - north + units) * math.sin(STEEP)]
    if not options.plates:
        aim(scene, window, options.ppu)
        scene.render.filepath = str(options.out.resolve())
        bpy.ops.render.render(write_still=True)
        print("RENDERED", window, scene.render.resolution_x, scene.render.resolution_y)
        return
    scene.render.use_persistent_data = True
    options.out.mkdir(parents=True, exist_ok=True)
    x0, y0, x1, y1 = (round(part * options.ppu) for part in window)
    every = [(x, y) for y in range(y0, y1, options.plates) for x in range(x0, x1, options.plates)]
    todo = [(x, y) for x, y in every if not plate(options, x, y).exists()]
    if not todo:
        print("ALL PLATES")
    for x, y in todo[:options.most]:
        file = plate(options, x, y)
        wide, high = min(options.plates, x1 - x), min(options.plates, y1 - y)
        # The light that is guessed at the edge of a picture differs from its neighbour: take more and cut it off in tiles.py.
        aim(scene, [(x - EDGE) / options.ppu, (y - EDGE) / options.ppu, (x + wide + EDGE) / options.ppu, (y + high + EDGE) / options.ppu], options.ppu)
        scene.render.filepath = str(file.with_suffix(".part.png"))
        bpy.ops.render.render(write_still=True)
        file.with_suffix(".part.png").rename(file)
        print("PLATE", file.name, len(every), flush=True)


if __name__ == "__main__":
    main()
