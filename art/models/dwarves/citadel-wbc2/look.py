"""Pictures of a Citadel model with the light and angles of its approved concept and sides (T401).

    blender -b --factory-startup --python-exit-code 1 -P look.py -- <model.glb> <out dir> <level> <stage 1|2|3> <view,...> <warlords-media> [scale]

Views: front, left, back, right (stage 3 straight on, 1 and 2 from 30 degrees above), high and rear (38 degrees),
crown, gate, windows, foot (close up); `game`, alone: on the meadow, with the dwarves or the Smiths at work.
The sides show neither crane nor stock nor loose props, as the approved ones.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pieces

GLB, OUT, LEVEL, STAGE, VIEWS, MEDIA, *rest = sys.argv[sys.argv.index("--") + 1:]
LEVEL, STAGE, VIEWS, K = int(LEVEL), int(STAGE), VIEWS.split(","), float(rest[0]) if rest else 1.0
Path(OUT).mkdir(parents=True, exist_ok=True)
ST = pieces.concept(LEVEL, STAGE, MEDIA)
T, L = ST.T, ST.L
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=GLB)
model = [o for o in bpy.data.objects if o not in before]
s, bg, sun, so, cam, co = T.studio(max(12, int(32 * K)))


def shot(name, pitch, turn, target, dist, size):
    p, t = math.radians(pitch), math.radians(turn)
    co.location = Vector(target) + dist * Vector((math.sin(t) * math.cos(p), -math.cos(t) * math.cos(p), math.sin(p)))
    co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = (int(v * K) for v in size)
    s.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)


SIDES = {"front": 0, "left": 90, "back": 180, "right": 270}
CLOSE = {"crown": (38, 20, (.4, 1.0, 8.2 if LEVEL < 5 else 10.5), 9), "gate": (20, -12, (0, -3.2, 2.4), 7), "windows": (25, 32, (4.6, -2.6, 3.6), 8), "foot": (32, 150, (3.4, 5.0, 3.0), 10)}
if VIEWS == ["game"]:  # light and camera of the approved picture
    import field
    if STAGE == 3:
        meadow = L.new(field.battlefield, (8.2, 11.5), (0.0, -7.6))
        field.dwarves(MEDIA, L.C.SPOTS)
    else:
        meadow = L.new(field.battlefield, (13.0, 18.0), (0.0, -11.5))
        ST.S.people()
    tall = 1400 if STAGE < 3 or LEVEL == 5 else 1152
    if tall > 1152:
        L.wider(meadow)
    s.render.film_transparent = False
    bg.inputs["Strength"].default_value, sun.energy, sun.angle = .80, 2.6, math.radians(9)
    so.rotation_euler = (math.radians(46), 0, math.radians(-42))
    cam.type, cam.angle, cam.sensor_fit, cam.shift_y = "PERSP", math.radians(54), "HORIZONTAL", (tall - 1152) / 2 / 2048
    shot("game", 38, 0, (0, 1.0, 0), 20 / math.tan(math.radians(27)), (2048, tall))
    raise SystemExit
bg.inputs["Strength"].default_value, sun.energy = .95, 2.3
cam.type, cam.sensor_fit = "ORTHO", "HORIZONTAL"
for view in VIEWS:
    turn = SIDES.get(view, 180 if view == "rear" else CLOSE[view][1] if view in CLOSE else 0)
    so.rotation_euler = (math.radians(48), 0, math.radians(-28 + turn))
    for o in model:
        o.hide_render = view in SIDES and o.name.split(".")[0] in ("crane", "stock", "props")
    if view in CLOSE:
        pitch, turn, at, cam.ortho_scale = CLOSE[view]
        shot(view, pitch, turn, at, 60, (1400, 1400))
    elif view in ("high", "rear"):
        if STAGE < 3:
            cam.ortho_scale = 27.0
            shot(view, 38, turn, (4.4, 0, 4.2), 60, (1792, 1536))
        else:
            cam.ortho_scale = 17.6
            shot(view, 38, turn, (0, 0, 5.4 if LEVEL == 5 else 3.4), 60, (1280, 1480 if LEVEL == 5 else 1280))
    else:
        cam.ortho_scale = 17.6
        shot(view, 0 if STAGE == 3 else 30, turn, (0, 0, {3: 7.3, 1: .7, 2: 2.4}[STAGE]), 60, (2048, 2048))
