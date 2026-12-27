"""Pictures of a College model with the light and angles of its approved ones (T487).

    blender -b --factory-startup --python-exit-code 1 -P look.py -- <model.glb> <out dir> <1|2|3> <view,...> <warlords-media> [scale]

Views: front, left, back, right (stage 3 straight on, 1 and 2 from 30 degrees above), high and rear (38 degrees),
crown, gate, window, turret (close up); `game`, alone: on the meadow, with the dwarves or the Smiths at work.
The sides show no crane, stock or rails, as the approved ones.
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
ST = pieces.concept(STAGE, MEDIA)
T = ST.T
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
CLOSE = {"crown": (38, 20, (0, 0, 11.6), 6.5), "gate": (20, 47, (1.5, -1.4, 1.7), 5), "window": (25, -20, (-.4, -1.6, 2.6), 5.5), "turret": (15, 35, (0, 0, 8.4), 7)}
if VIEWS == ["game"]:  # light and camera of the approved picture
    import field
    C = ST.C
    step = C.axes(C.DOOR)[1] * 2.9
    if STAGE == 3:
        field.battlefield((3.8, 6.4), (step.x, step.y), (15.0, -14.0), 22, 42000)
        field.dwarves(MEDIA, C.SPOTS)
        for o in bpy.data.objects:
            if o.type == "EMPTY" and o.name.startswith("dwarf"):
                o.scale *= C.DWARF / 1.40
                o.location.z *= C.DWARF / 1.40
    else:
        ST.S.JOBS = {STAGE: ST.crew()}
        ST.S.people()
        for i in range(len(ST.S.JOBS[STAGE])):
            bpy.data.objects[f"smith{i}"].scale = (ST.R.SMITH,) * 3
        field.battlefield((12.0, 15.5), (step.x, step.y), (15.0, -14.0), 22, 42000)
    s.render.film_transparent = False
    bg.inputs["Strength"].default_value, sun.energy, sun.angle = .80, 2.6, math.radians(9)
    so.rotation_euler = (math.radians(46), 0, math.radians(-42))
    cam.type, cam.angle = "PERSP", math.radians(54)
    shot("game", 38, 0, (0, 7.2 if STAGE == 3 else 5.3, 0), 20 / math.tan(math.radians(27)), (2048, 1152))
    raise SystemExit
bg.inputs["Strength"].default_value, sun.energy, cam.type = .95, 2.3, "ORTHO"
for view in VIEWS:
    turn = SIDES.get(view, 180 if view == "rear" else CLOSE[view][1] if view in CLOSE else 0)
    so.rotation_euler = (math.radians(48), 0, math.radians(-28 + turn))
    for o in model:
        o.hide_render = view in SIDES and o.name.split(".")[0] in ("crane", "stock", "props")
    if view in CLOSE:
        pitch, turn, at, cam.ortho_scale = CLOSE[view]
        shot(view, pitch, turn, at, 60, (1400, 1400))
    elif view in ("high", "rear"):
        cam.ortho_scale = 15.6 if STAGE == 3 else 27.5
        shot(view, 38, turn, (0, 0, 6.6) if STAGE == 3 else (1.2, 0, 3.4), 60, (1000, 1600) if STAGE == 3 else (2048, 1536))
    else:
        cam.ortho_scale = 16.4
        shot(view, 0 if STAGE == 3 else 30, turn, (0, 0, 7.1 if STAGE == 3 else 2.0 if STAGE == 1 else 4.0), 60, (2048, 2048))
