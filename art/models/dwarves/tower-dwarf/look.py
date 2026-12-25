"""Pictures of a Dwarf Tower model with the light and angles of its approved concept (T361).

    blender -b --factory-startup --python-exit-code 1 -P look.py -- <model.glb> <out dir> <1|2|3> <view,...> [scale] [Smith Attack.glb] [Smith Walk.glb]

Views: front, left, back, right (stage 3 straight on, 1 and 2 from 30 degrees above), high and rear (38 degrees),
crown, foot, window (close up); `game`: the site on a clear ground with the Smiths at work, for compose.py.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pieces

GLB, OUT, STAGE, VIEWS, *rest = sys.argv[sys.argv.index("--") + 1:]
STAGE, VIEWS, K = int(STAGE), VIEWS.split(","), float(rest[0]) if rest else 1.0
Path(OUT).mkdir(parents=True, exist_ok=True)
site = pieces.concept(STAGE, rest[1:])
T = site["T"]
bpy.ops.import_scene.gltf(filepath=GLB)
if "game" in VIEWS and STAGE < 3:
    site["people"]()
s, bg, sun, so, cam, co = T.studio(max(16, int(32 * K)))
s.render.threads_mode, s.render.threads = "FIXED", 8


def shot(name, pitch, turn, target, dist, size):
    p, t = math.radians(pitch), math.radians(turn)
    co.location = Vector(target) + dist * Vector((math.sin(t) * math.cos(p), -math.cos(t) * math.cos(p), math.sin(p)))
    co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
    so.rotation_euler = (math.radians(48), 0, math.radians(28) + t)
    s.render.resolution_x, s.render.resolution_y = (int(v * K) for v in size)
    s.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)


SIDES = {"front": 0, "left": 90, "back": 180, "right": 270}
CLOSE = {"crown": (38, 20, (.6, -1.8, 6.6), 4.2), "foot": (25, -20, (-.6, -2, 1.6), 4.6), "window": (15, 0, (0, -2, 4.4), 3.0), "top": (55, 200, (0, 0, 5), 6)}
for view in VIEWS:
    if view == "game":
        bpy.ops.mesh.primitive_plane_add(size=60)
        ground = bpy.context.object
        ground.is_shadow_catcher = True
        bg.inputs["Strength"].default_value, sun.energy = .46, 1.35
        cam.type, cam.angle = "PERSP", math.radians(54)
        shot("game", 38, 0, (0, 4.5, 0), 20 / math.tan(math.radians(27)), (1672, 941))
        bpy.data.objects.remove(ground)
        continue
    bg.inputs["Strength"].default_value, sun.energy, cam.type = .95, 2.3, "ORTHO"
    if view in CLOSE:
        pitch, turn, at, cam.ortho_scale = CLOSE[view]
        shot(view, pitch, turn, at, 60, (1400, 1400))
    elif view in ("high", "rear"):
        cam.ortho_scale = 13.4
        shot(view, 38, 0 if view == "high" else 180, (0, 0, 5.2) if STAGE == 3 else (2.4, 0, 3.3), 60, (1536, 1536))
    else:
        cam.ortho_scale = {3: 13.0, 1: 6.4, 2: 9.4}[STAGE]
        shot(view, 0 if STAGE == 3 else 30, SIDES[view], (0, 0, {3: 5.75, 1: .55, 2: 2.75}[STAGE]), 60, (2048, 2048))
