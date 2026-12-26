"""Pictures of a Workshop model with the light and angles of its approved ones (T443).

    blender -b --factory-startup --python-exit-code 1 -P look.py -- <model.glb> <out dir> <1|2|3> <view,...> <warlords-media> [scale]

Views: front, left, back, right (stage 3 straight on, 1 and 2 from 30 degrees above), high and rear (38 degrees),
crown, gate, window, foot (close up); `game`, alone: on the meadow, with the dwarves or the Smiths at work.
The sides show no crane, stock or racks, as the approved ones.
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
CLOSE = {"crown": (38, -15, (-.6, .6, 6.6), 8.5), "gate": (20, 45, (1.9, -1.9, 2.2), 6), "window": (25, -45, (-2.6, -1.6, 2.6), 5), "foot": (30, 170, (-.5, 2.5, 2.6), 9)}
if STAGE == 3:  # the inside wall is lit, as in the approved pictures
    lamp = bpy.data.lights.new("inside", "SPOT")
    lamp.energy, lamp.color, lamp.shadow_soft_size, lamp.spot_size = 330, (1.0, .92, .80), .5, math.radians(165)
    lo = bpy.data.objects.new("inside", lamp)
    lo.location = ST.HOME + ST.UP * 4.5
    bpy.context.collection.objects.link(lo)
if VIEWS == ["game"]:  # light and camera of the approved picture
    import field
    if STAGE == 3:
        field.battlefield((5.6, 8.6), (3.6, -3.9), (15.0, -14.0))
        guard = Path(MEDIA) / "art/dwarves/dwarf-crossbow/animation"
        clip = {k: sorted(guard.glob(f"{k}/v*/*.glb"))[-1] for k in ("walk", "idle", "jog")}
        field.dwarves(MEDIA, ST.C.SPOTS, [(clip[k], at) for k, at in (("idle", .2), ("walk", .1), ("walk", .6), ("idle", .5), ("walk", .35), ("jog", .3), ("idle", .7), ("walk", .85))],
                      (2.9, 2.2, 2.6, -.7, -1.6, 1.7, 1.2, -2.0))  # as character.py
    else:
        field.battlefield((11.5, 15.0), (3.6, -3.9), (15.0, -14.0))
        ST.S.JOBS = {STAGE: ST.crew()}
        ST.S.people()
        for i in range(len(ST.S.JOBS[STAGE])):
            bpy.data.objects[f"smith{i}"].scale = (ST.SMITH,) * 3
    s.render.film_transparent = False
    bg.inputs["Strength"].default_value, sun.energy, sun.angle = .80, 2.6, math.radians(9)
    so.rotation_euler = (math.radians(46), 0, math.radians(-42))
    cam.type, cam.angle = "PERSP", math.radians(54)
    shot("game", 38, 0, (0, 3.0, 0), 20 / math.tan(math.radians(27)), (2048, 1152))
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
        cam.ortho_scale = 14.0 if STAGE == 3 else 31.0
        shot(view, 38, turn, (0, 0, 4.2) if STAGE == 3 else (0, 0, 3.0), 60, (1536, 1536) if STAGE == 3 else (1920, 1440))
    else:
        cam.ortho_scale = 11.8
        shot(view, 0 if STAGE == 3 else 30, turn, (0, 0, 4.5 if STAGE == 3 else 2.3), 60, (2048, 2048))
