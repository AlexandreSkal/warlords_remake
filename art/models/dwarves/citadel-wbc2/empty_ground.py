"""The meadow of the approved pictures with nothing on it, for the films (T413).

    blender -b --factory-startup --python-exit-code 1 -P empty_ground.py -- <out dir> <before|site|after>

`before`: untouched meadow; `site`: trodden for the work, as in the pictures of the stages; `after`: as in that of a
finished level. Light, camera and frame of stages.py, `game` (2048 x 1400, 40 m wide), the same for all the films.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pieces

OUT, WHICH = sys.argv[sys.argv.index("--") + 1:]
ST = pieces.concept(1)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
import field

GROUND = {"before": ((.1, .2), (-14.0, -13.0)), "site": ((13.0, 18.0), (0.0, -11.5)), "after": ((8.2, 11.5), (0.0, -7.6))}
ST.L.wider(ST.L.new(field.battlefield, *GROUND[WHICH]))
s, bg, sun, so, cam, co = ST.T.studio(48)
s.render.threads_mode, s.render.threads = "FIXED", 8
s.render.film_transparent = False
bg.inputs["Strength"].default_value, sun.energy, sun.angle = .80, 2.6, math.radians(9)
so.rotation_euler = (math.radians(46), 0, math.radians(-42))
cam.type, cam.angle, cam.sensor_fit, cam.shift_y = "PERSP", math.radians(54), "HORIZONTAL", 124 / 2048
a, d = math.radians(38), 20 / math.tan(math.radians(27))
co.location = Vector((0, 1 - d * math.cos(a), d * math.sin(a)))
co.rotation_euler = (Vector((0, 1, 0)) - co.location).to_track_quat("-Z", "Y").to_euler()
s.render.resolution_x, s.render.resolution_y = 1920, 1312
s.render.filepath = f"{OUT}/ground-{WHICH}.png"
bpy.ops.render.render(write_still=True)
