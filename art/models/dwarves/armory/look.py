"""Pictures of an Armory model with the light and angles of its approved concept (T387).

    blender -b --factory-startup --python-exit-code 1 -P look.py -- <model.glb> <out dir> <1|2|3> <view,...> <warlords-media> [scale]

Views: front, left, back, right (stage 3 straight on, 1 and 2 from 30 degrees above), high and rear (38 degrees),
crown, gate, windows, foot (close up); `game`, alone: on the meadow, with the dwarves or the Smiths at work.
The sides show neither crane nor stock nor weapon racks, as the approved ones.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pieces

GLB, OUT, STAGE, VIEWS, MEDIA, *rest = sys.argv[sys.argv.index("--") + 1:]
STAGE, VIEWS, K = int(STAGE), VIEWS.split(","), float(rest[0]) if rest else 1.0
Path(OUT).mkdir(parents=True, exist_ok=True)
A = pieces.concept(STAGE, MEDIA)
T = A["T"]
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=GLB)
model = [o for o in bpy.data.objects if o not in before]
s, bg, sun, so, cam, co = T.studio(max(16, int(32 * K)))
s.render.threads_mode, s.render.threads = "FIXED", 8


def shot(name, pitch, turn, target, dist, size):
    p, t = math.radians(pitch), math.radians(turn)
    co.location = Vector(target) + dist * Vector((math.sin(t) * math.cos(p), -math.cos(t) * math.cos(p), math.sin(p)))
    co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = (int(v * K) for v in size)
    s.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)


SIDES = {"front": 0, "left": 90, "back": 180, "right": 270}
CLOSE = {"crown": (38, 20, (.6, -1.5, 9.8), 7), "gate": (20, -12, (0, -4.8, 1.7), 5.2), "windows": (15, 25, (1.2, -3.6, 4.8), 5), "foot": (30, 150, (1.5, 3.5, 2.2), 7)}
if VIEWS == ["game"]:  # light and camera of the approved picture
    import field
    if STAGE == 3:
        field.battlefield()
        field.dwarves(MEDIA)
    else:
        field.battlefield((9.0, 14.0))
        A["S"].people()
    s.render.film_transparent = False
    bg.inputs["Strength"].default_value, sun.energy, sun.angle = .80, 2.6, math.radians(9)
    so.rotation_euler = (math.radians(46), 0, math.radians(-42))
    cam.type, cam.angle = "PERSP", math.radians(54)
    shot("game", 38, 0, (0, 4.2, 0), 20 / math.tan(math.radians(27)), (2048, 1152))
    raise SystemExit
bg.inputs["Strength"].default_value, sun.energy, cam.type = .95, 2.3, "ORTHO"
for view in VIEWS:
    turn = SIDES.get(view, 180 if view == "rear" else CLOSE[view][1] if view in CLOSE else 0)
    so.rotation_euler = (math.radians(48), 0, math.radians(-28 + turn))
    for o in model:
        o.hide_render = view in SIDES and o.name.split(".")[0] in ("crane", "stock", "racks")
    if view in CLOSE:
        pitch, turn, at, cam.ortho_scale = CLOSE[view]
        shot(view, pitch, turn, at, 60, (1400, 1400))
    elif view in ("high", "rear"):
        cam.ortho_scale = 17.0 if STAGE == 3 else 21.0
        shot(view, 38, turn, {3: (0, 0, 5.2), 1: (3.9, 0, 3.6), 2: (3.9, 0, 4.0)}[STAGE], 60, (1536, 1536) if STAGE == 3 else (1792, 1536))
    else:
        cam.ortho_scale = 13.6
        shot(view, 0 if STAGE == 3 else 30, turn, (0, 0, {3: 5.95, 1: .75, 2: 3.0}[STAGE]), 60, (2048, 2048))
