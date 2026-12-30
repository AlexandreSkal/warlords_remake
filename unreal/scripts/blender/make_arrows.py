"""The shapes of the arrows (T611), into content/effects: an arrow, a bolt, a spear and
the band of air behind them. make_effects.py imports them.
  blender -b --factory-startup --python-exit-code 1 -P scripts/blender/make_arrows.py -- [look.png]
An arrow is 1 m long, its tip at the origin and its nock at -X; the game gives
it its length. First texture coordinate: how far from the tip (0-1), for the
quiver; the second: 1 on what takes the colour of its side. The second pair is
the place across the shaft, for the shader that flies it."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.realpath(os.path.join(HERE, "../../../content/effects"))
STEEL, EDGE, WOOD, DARK, FEATHER = (0.16, 0.17, 0.19), (0.50, 0.52, 0.55), (0.33, 0.20, 0.09), (0.07, 0.04, 0.02), (0.78, 0.74, 0.66)


class Shape:
    def __init__(self):
        self.verts, self.faces, self.looks = [], [], []

    def face(self, corners, colour, side=0.0):
        """Its corners are its own, so the edges stay hard."""
        first = len(self.verts)
        self.verts += corners
        self.faces.append(tuple(range(first, first + len(corners))))
        self.looks.append((colour, side))

    def rod(self, start, end, r0, r1, colour, sides=6):
        ring = [(math.cos(i * math.tau / sides), math.sin(i * math.tau / sides)) for i in range(sides)]
        for (y0, z0), (y1, z1) in zip(ring, ring[1:] + ring[:1]):
            self.face([(start, y0 * r0, z0 * r0), (start, y1 * r0, z1 * r0), (end, y1 * r1, z1 * r1), (end, y0 * r1, z0 * r1)], colour)

    def head(self, wide, thick, widest, end, neck):
        """A blade: tip, two cutting edges, a ridge on each flat side."""
        for s in (1, -1):
            for y, colour in ((wide, EDGE), (-wide, STEEL)):
                self.face([(0, 0, 0), (-widest, y, 0), (-widest, 0, s * thick)], colour)
                self.face([(-widest, y, 0), (-end, y * neck, 0), (-end, 0, s * thick * 0.8), (-widest, 0, s * thick)], colour)

    def vane(self, turn, start, end, high, foot):
        c, s = math.cos(turn), math.sin(turn)
        on = lambda x, r: (x, c * r, s * r)
        length = end - start
        self.face([on(-start, foot), on(-start - length * 0.35, foot + high * 0.75), on(-end + length * 0.1, foot + high), on(-end - length * 0.05, foot + high * 0.7), on(-end, foot)], FEATHER, 1.0)

    def build(self, name):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.verts, [], self.faces)
        uv, across, col = me.uv_layers.new(name="UVMap"), me.uv_layers.new(name="Across"), me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        for poly, (colour, side) in zip(me.polygons, self.looks):
            for i in poly.loop_indices:
                x, y, z = me.vertices[me.loops[i].vertex_index].co
                uv.data[i].uv = (min(-x, 1.0), 1.0 - side)  # Unreal turns the second one round
                across.data[i].uv = (y * 5 + 0.5, z * 5 + 0.5)
                col.data[i].color = (*colour, 1.0)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


def arrow():
    s = Shape()
    s.head(0.034, 0.012, 0.085, 0.13, 0.35)
    s.rod(-0.12, -0.17, 0.0135, 0.0135, DARK)
    s.rod(-0.17, -0.98, 0.0105, 0.0105, WOOD)
    s.rod(-0.98, -1.0, 0.014, 0.014, DARK)
    for i in range(3):
        s.vane(math.radians(90 + 120 * i), 0.72, 0.95, 0.043, 0.009)
    return s.build("SM_FxArrow")


def bolt():
    s = Shape()
    s.head(0.045, 0.036, 0.09, 0.19, 0.5)
    s.rod(-0.17, -0.24, 0.028, 0.026, STEEL)
    s.rod(-0.24, -0.97, 0.023, 0.020, WOOD)
    s.rod(-0.97, -1.0, 0.024, 0.024, DARK)
    for i in range(3):
        s.vane(math.radians(90 + 120 * i), 0.62, 0.94, 0.062, 0.018)
    return s.build("SM_FxBolt")


def spear():
    """The one the Barbarian holds (T658): 1.93 m in the game, a broad leaf of stone bound to a bare shaft, no feathers."""
    s = Shape()
    s.head(0.026, 0.008, 0.055, 0.095, 0.4)
    s.rod(-0.080, -0.125, 0.0105, 0.0100, DARK)
    s.rod(-0.125, -1.0, 0.0080, 0.0068, WOOD)
    return s.build("SM_FxSpear")


def band(parts=20):
    me = bpy.data.meshes.new("SM_FxBand")
    me.from_pydata([(i / parts - 0.5, j - 0.5, 0) for i in range(parts + 1) for j in (0, 1)], [], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(parts)])
    uv = me.uv_layers.new(name="UVMap")
    for loop in me.loops:
        x, y, _ = me.vertices[loop.vertex_index].co
        uv.data[loop.index].uv = (x + 0.5, y + 0.5)
    ob = bpy.data.objects.new("SM_FxBand", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def look(objects, path):
    scene = bpy.context.scene
    mat = bpy.data.materials.new("look")
    nodes = mat.node_tree.nodes
    paint = nodes.new("ShaderNodeVertexColor")
    paint.layer_name = "Color"
    mat.node_tree.links.new(paint.outputs[0], next(n for n in nodes if n.type == "BSDF_PRINCIPLED").inputs[0])
    for i, ob in enumerate(objects):
        ob.data.materials.append(mat)
        ob.location.y = -0.3 * i
        ob.rotation_euler.x = 0.5
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.rotation_euler = 4, (0.6, 0.4, 0)
    eye = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
    eye.data.type, eye.data.ortho_scale = "ORTHO", 1.15
    eye.location, eye.rotation_euler = (-0.5, -0.15 - 3, 3), (math.radians(45), 0, 0)
    for ob in (sun, eye):
        scene.collection.objects.link(ob)
    scene.camera = eye
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.render.resolution_x, scene.render.resolution_y = 1200, 600
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
made = [arrow(), bolt(), spear(), band()]
for each in made:
    bpy.ops.object.select_all(action="DESELECT")
    each.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, each.name[5:].lower() + ".fbx"), use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_NONE", mesh_smooth_type="FACE", colors_type="LINEAR", path_mode="STRIP", bake_anim=False)
    print("INFO", each.name, len(each.data.polygons), "faces")
rest = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if rest:
    look(made[:3], os.path.abspath(rest[0]))
