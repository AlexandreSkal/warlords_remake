"""Pictures of an Eyrie model with the light and angles of its approved ones (T451).

    blender -b --factory-startup --python-exit-code 1 -P look.py -- <model.glb> <out dir> <1|2|3, level-2, level-3> <view,...> <warlords-media> [scale]

Views: front, left, back, right (finished straight on, stages 1 and 2 from 30 degrees above, without crane),
high and rear (38 degrees), nest, stripe, foot, rock (close up); `game`, alone: on the meadow with the stock, and the dwarves of the
concept or the Smiths at work.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pieces

GLB, OUT, WHAT, VIEWS, MEDIA, *rest = sys.argv[sys.argv.index("--") + 1:]
LEVEL, STAGE = (int(WHAT[-1]), 3) if WHAT.startswith("level") else (1, int(WHAT))
VIEWS, K = VIEWS.split(","), float(rest[0]) if rest else 1.0
Path(OUT).mkdir(parents=True, exist_ok=True)
ST = pieces.concept(STAGE, MEDIA, LEVEL)
if VIEWS == ["game"]:
    sys.path.insert(0, str(pieces.CONCEPT.parent / "armory/solid"))
    import field
    if STAGE < 3:  # the Smiths need to know where rock and decks are
        ST.load("rock")
        ST.ROCK = pieces.rock_tree(bpy.data.objects["crag"])
        ST.T.PART = "works"
        ST.works()
        crew = ST.crew()
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o)
        ST.S.JOBS = {STAGE: crew}
        ST.S.people()
        for i in range(len(crew)):
            bpy.data.objects[f"smith{i}"].scale = (ST.SMITH,) * 3
        field.battlefield((11.5, 15.0), (-2.0, -5.0), (-15.0, -14.5))
    else:
        field.battlefield((4.6, 7.4), (-2.0, -5.0), (-15.0, -14.5))
        field.dwarves(MEDIA, [(-3.0, -6.0), (.3, -6.0), (3.4, -6.6), (6.4, -4.0), (7.0, 0), (-6.2, -3.6), (5.4, 4.2)], None, (2.4, .3, -.5, -1.3, 1.3, 1.9, 2.4))
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=GLB)
model = [o for o in bpy.data.objects if o not in before]
ST.K = K
s, sky, sun, so, cam, co = ST.studio()


def shot(name, pitch, turn, target, dist, size):
    p, t = math.radians(pitch), math.radians(turn)
    co.location = Vector(target) + dist * Vector((math.sin(t) * math.cos(p), -math.cos(t) * math.cos(p), math.sin(p)))
    co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = (int(v * K) for v in size)
    s.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)


SIDES = {"front": 0, "left": 90, "back": 180, "right": 270}
up = 0 if LEVEL == 1 else 1.6
CLOSE = {"nest": (38, -20, (-.2, .4, 6.4 + up), 6.2), "stripe": (20, 15, (.6, -2.6, 1.5), 6.2), "foot": (30, 160, (0, 2.4, 2.4), 7.5), "rock": (12, -10, (0, -.8, 4.3 + up / 2), 6.2)}
if LEVEL == 3:
    CLOSE["nest"] = (38, -20, (.8, .2, 7.6), 9)
if VIEWS == ["game"]:
    s.render.film_transparent = False
    s.cycles.samples = max(16, int(64 * K))
    sky.inputs[0].default_value, sky.inputs[1].default_value = (.80, .88, 1, 1), .80
    sun.energy, sun.angle, sun.color = 2.6, math.radians(9), (1, .97, .93)
    so.rotation_euler = (math.radians(46), 0, math.radians(-42))
    cam.type, cam.angle = "PERSP", math.radians(54)
    shot("game", 38, 0, (0, 3.0, 0), 20 / math.tan(math.radians(27)), (2048, 1152))
    raise SystemExit
sky.inputs[0].default_value, sky.inputs[1].default_value = (1, 1, 1, 1), .85
sun.energy, sun.angle, cam.type = 2.8, math.radians(18), "ORTHO"
for view in VIEWS:
    turn = SIDES.get(view, 180 if view == "rear" else CLOSE[view][1] if view in CLOSE else 0)
    so.rotation_euler = (math.radians(44), 0, math.radians(-30 + turn))
    for o in model:
        o.hide_render = o.name.startswith("stock") or view in SIDES and o.name.startswith("crane")
    if view in CLOSE:
        pitch, turn, at, cam.ortho_scale = CLOSE[view]
        shot(view, pitch, turn, at, 60, (1400, 1400))
    elif view in ("high", "rear"):
        cam.ortho_scale = 14.5 if STAGE == 3 else 19.5
        shot(view, 38, turn, (0, 0, 4.0 + up * .6) if STAGE == 3 else (-3.4, 0, 4.6), 60, (1536, 1536) if STAGE == 3 else (2048, 1536))
    else:
        cam.ortho_scale = ST.SCALE
        shot(view, 0 if STAGE == 3 else 30, turn, (0, 0, ST.MIDDLE if STAGE == 3 else 3.0), 60, (2048, 2048))
