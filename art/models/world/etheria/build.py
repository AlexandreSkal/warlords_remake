"""The world of Etheria as a Blender scene: blender -b --python build.py -- <folder> [--views hero,top] [--samples 64] [--width 1920] [--save]

Reads terrain.npz, ground.png, water.png, foam.png, lava.png and trees.npz; writes <view>.png and, with --save, etheria.blend.
One unit is 1/100 of the width of the old map. North is +y.
"""
import argparse
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
import plane

SIDE = 200.0
OLD = (0.0, 100 - (640 + 768) / 3072 * SIDE)              # middle of the old map
# name: (looks at x, y, z; from which bearing and how steep; how far; lens in degrees)
VIEWS = {
    "hero": ((0, -4, 0), 180, 62, 478, 36), "central": ((OLD[0] + 6, OLD[1] - 4, 0), 180, 46, 100, 45),
    "north": ((8, 78, 1), 200, 28, 66, 45), "west": ((-68, 26, 1), 150, 30, 62, 45), "south": ((-2, -78, 1), 205, 28, 50, 45),
    "east": ((72, 62, 1), 215, 30, 66, 45), "marches": ((66, -52, 0), 190, 32, 56, 45), "heart": ((24, 6, 0), 195, 28, 42, 45),
}


def args():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--views", default="hero")
    parser.add_argument("--samples", type=int, default=64)
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--save", action="store_true")
    return parser.parse_args(sys.argv[sys.argv.index("--") + 1:])


def grid(name, height, side):
    n = height.shape[0]
    at = (np.arange(n, dtype=np.float32) + 0.5) / n * side - side / 2
    points = np.empty((n, n, 3), np.float32)
    points[..., 0], points[..., 1], points[..., 2] = at[None, :], -at[:, None], height
    first = np.arange(n * n, dtype=np.int32).reshape(n, n)
    faces = np.stack([first[1:, :-1], first[1:, 1:], first[:-1, 1:], first[:-1, :-1]], -1).reshape(-1)
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(n * n)
    mesh.vertices.foreach_set("co", points.ravel())
    mesh.loops.add(len(faces))
    mesh.loops.foreach_set("vertex_index", faces)
    mesh.polygons.add(len(faces) // 4)
    mesh.polygons.foreach_set("loop_start", np.arange(0, len(faces), 4, dtype=np.int32))
    mesh.polygons.foreach_set("use_smooth", np.ones(len(faces) // 4, bool))
    mesh.update(calc_edges=True)
    return put(name, mesh)


def put(name, data):
    thing = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(thing)
    return thing


class Nodes:
    """A material written as calls: each returns the node, sockets are given by name or number."""

    def __init__(self, name):
        self.material = bpy.data.materials.new(name)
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

    def picture(self, path, data=False):
        """A picture laid over the whole world, seen from above."""
        place = self.add("Mapping", _0=self.add("NewGeometry"), _1=(0.5, 0.5, 0), _3=(1 / SIDE, 1 / SIDE, 1))
        image = bpy.data.images.load(str(path))
        if data:
            image.colorspace_settings.name = "Non-Color"
        node = self.tree.nodes.new("ShaderNodeTexImage")
        node.image, node.extension, node.interpolation = image, "EXTEND", "Cubic"
        self.tree.links.new(place, node.inputs[0])
        return node


def ground_material(folder):
    m = Nodes("ground")
    colour = m.picture(folder / "ground.png").outputs[0]
    where = m.add("NewGeometry")
    grain = m.add("TexNoise", settings={"noise_dimensions": "3D"}, Vector=where, Scale=9.0, Detail=6.0, Roughness=0.7)
    dapple = m.add("MapRange", _0=grain, _1=0.25, _2=0.75, _3=0.72, _4=1.25)
    mixed = m.add("VectorMath", settings={"operation": "SCALE"}, _0=colour, Scale=dapple)
    m.feed(m.shader, {"Base_Color": mixed, "Roughness": 0.92, "Specular_IOR_Level": 0.15,
                      "Normal": m.add("Bump", Strength=0.35, Distance=0.05, Height=grain),
                      "Emission_Color": (1.0, 0.16, 0.02, 1),
                      "Emission_Strength": m.add("Math", settings={"operation": "MULTIPLY"}, _0=m.picture(folder / "lava.png", True).outputs[0], _1=4.0)})
    return m.material


def water_material(folder):
    m = Nodes("water")
    picture = m.picture(folder / "water.png")
    where = m.add("NewGeometry")
    waves = m.add("TexNoise", Vector=where, Scale=1.6, Detail=7.0, Roughness=0.62, Distortion=0.4)
    foam = m.picture(folder / "foam.png", True).outputs[0]
    white = m.add("Mix", 2, {"data_type": "RGBA"}, _0=foam, _6=picture.outputs[0], _7=(0.75, 0.82, 0.84, 1))
    m.feed(m.shader, {"Base_Color": white, "Roughness": m.add("MapRange", _0=foam, _3=0.16, _4=0.7), "Specular_IOR_Level": 0.45,
                      "Normal": m.add("Bump", Strength=0.22, Distance=0.10, Height=waves)})
    return m.material


def leaf_material(name, dark, bright, frost=0.8):
    m = Nodes(name)
    chance = m.add("ObjectInfo", "Random")
    colour = m.add("Mix", 2, {"data_type": "RGBA"}, _0=chance, _6=(*dark, 1), _7=(*bright, 1))
    up = m.add("SeparateXYZ", 2, _0=m.add("NewGeometry", "Normal"))
    cold = m.add("Attribute", "Fac", {"attribute_type": "INSTANCER", "attribute_name": "frost"})
    snow = m.add("Math", settings={"operation": "MULTIPLY"}, _0=m.add("MapRange", _0=up, _1=0.0, _2=0.6), _1=cold)
    m.feed(m.shader, {"Base_Color": m.add("Mix", 2, {"data_type": "RGBA"}, _0=snow, _6=colour, _7=(0.75, 0.8, 0.86, 1)), "Roughness": 0.9, "Specular_IOR_Level": 0.1})
    return m.material


def shape(name, points, faces, material):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    mesh.materials.append(material)
    thing = put(name, mesh)
    thing.hide_render = thing.hide_viewport = True
    return thing


def conifer(material):
    rng, points, faces = np.random.default_rng(1), [], []
    for low, high, wide in ((0.05, 0.22, 0.085), (0.14, 0.31, 0.066), (0.24, 0.42, 0.042)):
        start, sides = len(points), 9
        for i in range(sides):
            reach = wide * (1.15 if i % 2 else 0.8) * rng.uniform(0.9, 1.1)
            points.append((reach * math.cos(i * 2 * math.pi / sides), reach * math.sin(i * 2 * math.pi / sides), low))
        points.append((0, 0, high))
        faces += [(start + i, start + (i + 1) % sides, start + sides) for i in range(sides)]
    return shape("conifer", points, faces, material)


def blobs(name, material, places):
    import bmesh
    rng, mesh = np.random.default_rng(2), bmesh.new()
    for x, y, z, size, squash in places:
        made = bmesh.ops.create_icosphere(mesh, subdivisions=2, radius=size)["verts"]
        for vertex in made:
            vertex.co = Vector((vertex.co.x, vertex.co.y, vertex.co.z * squash)) * rng.uniform(0.82, 1.15) + Vector((x, y, z))
    data = bpy.data.meshes.new(name)
    mesh.to_mesh(data)
    data.materials.append(material)
    thing = put(name, data)
    thing.hide_render = thing.hide_viewport = True
    return thing


def forest(folder):
    trees = np.load(folder / "trees.npz")
    kinds = [blobs("round", leaf_material("leaves", (0.018, 0.045, 0.010), (0.075, 0.105, 0.022)),
                   [(0, 0, .15, .085, .95), (.05, .02, .11, .06, .9), (-.04, .04, .12, .062, .9), (0, -.05, .10, .058, .9)]),
             conifer(leaf_material("needles", (0.010, 0.030, 0.014), (0.032, 0.062, 0.026))),
             blobs("jungle", leaf_material("palms", (0.020, 0.065, 0.010), (0.095, 0.150, 0.020)),
                   [(0, 0, .26, .105, .45), (.05, .03, .20, .07, .6), (-.05, -.03, .17, .07, .6)])]
    for number, kind in enumerate(kinds):
        chosen = trees["kind"] == number
        cloud = bpy.data.meshes.new(f"trees-{number}")
        cloud.vertices.add(int(chosen.sum()))
        cloud.vertices.foreach_set("co", trees["at"][chosen].ravel())
        for name in ("size", "frost"):
            cloud.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", trees[name][chosen])
        cloud.update()
        group = bpy.data.node_groups.new(f"plant-{number}", "GeometryNodeTree")
        for way in ("INPUT", "OUTPUT"):
            group.interface.new_socket("Geometry", in_out=way, socket_type="NodeSocketGeometry")
        add, link = group.nodes.new, group.links.new
        start, end, plant = add("NodeGroupInput"), add("NodeGroupOutput"), add("GeometryNodeInstanceOnPoints")
        source, turn, size = add("GeometryNodeObjectInfo"), add("FunctionNodeRandomValue"), add("GeometryNodeInputNamedAttribute")
        source.inputs["Object"].default_value = kind
        source.inputs["As Instance"].default_value = True
        turn.data_type, size.data_type = "FLOAT_VECTOR", "FLOAT"
        turn.inputs[0].default_value, turn.inputs[1].default_value = (-0.08, -0.08, 0), (0.08, 0.08, 6.283)
        size.inputs["Name"].default_value = "size"
        link(start.outputs[0], plant.inputs["Points"])
        link(source.outputs["Geometry"], plant.inputs["Instance"])
        link(turn.outputs[0], plant.inputs["Rotation"])
        link(size.outputs[0], plant.inputs["Scale"])
        link(plant.outputs[0], end.inputs[0])
        put(f"trees-{number}", cloud).modifiers.new("plant", "NODES").node_group = group
        print("trees", number, int(chosen.sum()))


def light():
    sun = put("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle, sun.data.color = 4.2, math.radians(1.2), (1.0, 0.93, 0.82)
    sun.rotation_euler = (math.radians(52), 0, math.radians(-128 + 180))     # low, from the north-west
    world = bpy.data.worlds.new("sky")
    bpy.context.scene.world = world
    world.use_nodes = True
    back = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    back.inputs[0].default_value, back.inputs[1].default_value = (0.42, 0.56, 0.78, 1), 0.65


def aim(scene, name, width):
    data = scene.camera.data
    data.shift_x = 0
    if name == "top":
        data.type, data.ortho_scale = "ORTHO", SIDE
        scene.camera.location, scene.camera.rotation_euler = (0, 0, 100), (0, 0, 0)
        scene.render.resolution_x = scene.render.resolution_y = width
        return
    data.type, data.sensor_fit = "PERSP", "HORIZONTAL"
    if name == "old":                                       # the camera of the WBC2 screen, over the old map
        eye = plane.camera()
        x, y, z = eye["position"]
        scene.camera.location = (OLD[0] + x * 100, OLD[1] + y * 100, z * 100)
        scene.camera.rotation_euler = (math.pi / 2 - eye["pitch"], 0, 0)
        data.angle, data.shift_x = math.radians(eye["fov"]), eye["shift_x"]
        scene.render.resolution_x, scene.render.resolution_y = width, width * 3 // 4
        return
    target, bearing, steep, away, lens = VIEWS[name]
    turn, tilt = math.radians(bearing), math.radians(steep)
    offset = Vector((math.sin(turn) * math.cos(tilt), math.cos(turn) * math.cos(tilt), math.sin(tilt))) * away
    scene.camera.location = Vector(target) + offset
    scene.camera.rotation_euler = (-offset).to_track_quat("-Z", "Y").to_euler()
    data.angle = math.radians(lens)
    scene.render.resolution_x, scene.render.resolution_y = width, width * 9 // 16


def main():
    options = args()
    folder = options.folder.resolve()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    grid("land", np.load(folder / "terrain.npz")["height"], SIDE).data.materials.append(ground_material(folder))
    far = 700.0
    sea = bpy.data.meshes.new("sea")
    sea.from_pydata([(-far, -far, 0), (far, -far, 0), (far, far, 0), (-far, far, 0)], [], [(0, 1, 2, 3)])
    sea.materials.append(water_material(folder))
    put("sea", sea)
    forest(folder)
    light()
    scene.camera = put("camera", bpy.data.cameras.new("camera"))
    scene.camera.data.clip_end = 3000
    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising = options.samples, True
    scene.cycles.max_bounces, scene.cycles.use_adaptive_sampling = 4, True
    scene.render.use_persistent_data = True
    looks = [item.identifier for item in type(scene.view_settings).bl_rna.properties["look"].enum_items]
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        print("looks:", looks)
    for name in options.views.split(","):
        aim(scene, name, options.width)
        scene.render.filepath = str(folder / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print("rendered", name)
    if options.save:
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(folder / "etheria.blend"), compress=True)


main()
