"""Pictures of a Brewery model with the light and angles of its approved ones (T478).

    blender -b --factory-startup --python-exit-code 1 -P look.py -- <model.glb> <out dir> <1|2|3> <view,...> <warlords-media> [scale]

Views: front, left, back, right (stage 3 straight on, 1 and 2 from 30 degrees above), high and rear (38 degrees),
crown, gate, window, tower (close up); `game`, alone: on the meadow, with the dwarves or the Smiths at work.
The sides show no crane, stock or barrels and rail, as the approved ones.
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
CLOSE = {"crown": (38, -15, (-.6, 0, 4.4), 8.0), "gate": (20, -46, (-4.4, -3.6, 1.4), 5), "window": (25, 30, (1.8, -4.4, 1.3), 5), "tower": (30, 60, (3.6, 3.0, 4.4), 6.5)}
if VIEWS == ["game"]:  # light and camera of the approved picture
    import field
    C = ST.C
    step = C.at(C.HOME, C.DOOR, 7.3) * C.FIT
    if STAGE == 3:
        field.battlefield((6.4, 9.4), (step.x, step.y), (-15.5, -13.5), 22, 42000)
        field.dwarves(MEDIA, C.SPOTS)
        for o in bpy.data.objects:
            if o.type == "EMPTY" and o.name.startswith("dwarf"):
                o.scale *= C.DWARF / 1.40
                o.location.z *= C.DWARF / 1.40
    else:
        ST.S.JOBS = {STAGE: ST.crew()}
        ST.S.people()
        for i in range(len(ST.S.JOBS[STAGE])):
            bpy.data.objects[f"smith{i}"].scale = (ST.SMITH,) * 3
        field.battlefield((14.0, 18.0), (step.x, step.y), (-15.5, -13.5), 22, 42000)
    s.render.film_transparent = False
    bg.inputs["Strength"].default_value, sun.energy, sun.angle = .80, 2.6, math.radians(9)
    so.rotation_euler = (math.radians(46), 0, math.radians(-42))
    cam.type, cam.angle = "PERSP", math.radians(54)
    shot("game", 38, 0, (0, .5 if STAGE == 3 else 1.8, 0), 20 / math.tan(math.radians(27)), (2048, 1152))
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
        cam.ortho_scale = 13.4 if STAGE == 3 else 25.0
        shot(view, 38, turn, (0, 0, 1.9) if STAGE == 3 else (-3.4, 0, 3.6), 60, (1408, 1408) if STAGE == 3 else (2048, 1536))
    else:
        cam.ortho_scale = 14.8
        shot(view, 0 if STAGE == 3 else 30, turn, (0, 0, 3.7 if STAGE == 3 else 1.9), 60, (2048, 2048))
