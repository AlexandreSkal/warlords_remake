"""A Gold Mine model in the meadow of its approved concept, from the game camera (T347).

    blender -b --factory-startup --python-exit-code 1 -P game.py -- <model.glb> <textures> <out.png> <1|2|3> <idle.glb> <walk.glb> [pixels]

`level-2` or `level-3` in the name of the model: the place and the frame of build_level.py (T430, T397).
Same place, camera and dwarves (1.40 m, only for the size) as concept/*/in-game.png.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "content/art/building-standard.json").exists())
sys.path[:0] = [str(ROOT / "art/concepts/common"), str(ROOT / "art/concepts/common/gold-mine")]
import ground
import solid

GLB, TEX, OUT, STAGE, *MEN = sys.argv[sys.argv.index("--") + 1:]
WIDE = int(MEN.pop()) if MEN[-1].isdigit() else 1920
bpy.ops.wm.read_factory_settings(use_empty=True)
solid.materials(TEX, (.1, .1, .1, 1))
BIG, MID = "level-3" in GLB, "level-2" in GLB
if BIG:  # as in build_level.py
    ground.TRODDEN, ground.ROAD, ground.FAR, ground.SIDE = 6.2, 7.5, 80, 260
    ground.SEEN = lambda right, up: up > -16 and abs(right) < 17 + .62 * max(0, up)
    ground.SPOTS = [(-9.4, -2.6, 40), (-7.9, -5.2, 75), (-4.0, -7.9, -20), (2.3, -7.6, 200), (6.0, -5.2, 130), (7.8, -2.2, -60), (9.4, 1.2, 250), (-11.6, .6, 100)]
if MID:
    ground.TRODDEN, ground.ROAD, ground.FAR, ground.SIDE = 5.6, 6.9, 46, 220
    ground.SEEN = lambda right, up: up > -16 and abs(right) < 17 + .62 * max(0, up)
    ground.SPOTS = [(-8.6, -2.2, 40), (-6.9, -4.6, 75), (-3.2, -7.0, -20), (1.6, -6.6, 200), (5.0, -4.6, 130), (6.8, -1.8, -60), (8.4, 1.2, 250), (-10.6, .8, 100)]
ground.make(TEX, MEN, int(STAGE))
bpy.ops.import_scene.gltf(filepath=GLB)
s = bpy.context.scene
w = s.world = bpy.data.worlds.new("w")
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value, bg.inputs[1].default_value = (.40, .44, .49, 1), .75
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
for o in (sun, cam):
    s.collection.objects.link(o)
s.camera = cam


def spot(pitch, turn):
    p, a = math.radians(pitch), math.radians(turn)
    return Vector((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p)))


sun.data.energy, sun.data.angle, sun.data.color = 3.9, .10, (1, .93, .83)
sun.rotation_euler = spot(48, -17).to_track_quat("Z", "Y").to_euler()
cam.data.angle = math.radians(54)
a, up = math.radians(45), 2.3 if BIG else 1.8 if MID else .4
cam.location = Vector((-up * math.sin(a), up * math.cos(a), 1.2)) + spot(38, 45) * 14 / math.tan(math.radians(27))
cam.rotation_euler = spot(38, 45).to_track_quat("Z", "Y").to_euler()
s.render.engine, s.cycles.device, s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = "CYCLES", "CPU", 16, True, 3
s.view_settings.view_transform = "Standard"
s.render.resolution_x, s.render.resolution_y = WIDE, WIDE if BIG else round(WIDE * 2 / 3) if MID else WIDE * 9 // 16
s.render.filepath = OUT
bpy.ops.render.render(write_still=True)
