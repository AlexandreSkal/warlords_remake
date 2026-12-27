"""The meadow of the approved pictures with nothing on it, for the film (T490). From ../mortar/empty_ground.py.

    blender -b --factory-startup --python-exit-code 1 -P empty_ground.py -- <out dir> <before|site|after>

`before`: untouched meadow; `site`: trodden for the work, as in the pictures of the stages; `after`: as in that of the
finished building. Light and camera of look.py, `game`.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pieces

OUT, WHICH = sys.argv[sys.argv.index("--") + 1:]
T = pieces.concept(3).T
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
import field

if WHICH == "before":
    field.battlefield((.1, .2), (-30.0, -29.0), (-31.0, -30.0), 22, 42000)  # the path stays outside the picture
else:
    field.battlefield(*(((14.5, 18.5), (1.0, -8.0)) if WHICH == "site" else ((6.6, 9.6), (.6, -4.5))), (13.0, -17.0), 22, 42000)
s, bg, sun, so, cam, co = T.studio(48)
s.render.threads_mode, s.render.threads = "FIXED", 8
s.render.film_transparent = False
bg.inputs["Strength"].default_value, sun.energy, sun.angle = .80, 2.6, math.radians(9)
so.rotation_euler = (math.radians(46), 0, math.radians(-42))
cam.angle, a, d = math.radians(54), math.radians(38), 20 / math.tan(math.radians(27))
co.location = Vector((0, 2.0 - d * math.cos(a), d * math.sin(a)))
co.rotation_euler = (Vector((0, 2.0, 0)) - co.location).to_track_quat("-Z", "Y").to_euler()
s.render.resolution_x, s.render.resolution_y = 1920, 1080
s.render.filepath = f"{OUT}/ground-{WHICH}.png"
bpy.ops.render.render(write_still=True)
