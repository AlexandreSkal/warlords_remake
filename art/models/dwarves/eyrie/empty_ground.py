"""The meadow of the approved pictures with nothing on it, for the films (T456). From ../foundry/empty_ground.py.

    blender -b --factory-startup --python-exit-code 1 -P empty_ground.py -- <out dir> <before|site|after>

`before`: untouched meadow; `site`: trodden for the work, as in the pictures of the stages; `after`: as in those of the
three finished levels. Light and camera of look.py, `game`.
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
sys.path.insert(0, str(pieces.CONCEPT.parent / "armory/solid"))
import field

GROUND = {"before": ((.1, .2), (-14.0, -13.0)), "site": ((11.5, 15.0), (-2.0, -5.0), (-15.0, -14.5)), "after": ((4.6, 7.4), (-2.0, -5.0), (-15.0, -14.5))}
field.battlefield(*GROUND[WHICH])
s, sky, sun, so, cam, co = ST.studio()
s.render.threads_mode, s.render.threads = "FIXED", 8
s.render.film_transparent = False
s.cycles.samples = 64
sky.inputs[0].default_value, sky.inputs[1].default_value = (.80, .88, 1, 1), .80
sun.energy, sun.angle, sun.color = 2.6, math.radians(9), (1, .97, .93)
so.rotation_euler = (math.radians(46), 0, math.radians(-42))
cam.type, cam.angle, a, d = "PERSP", math.radians(54), math.radians(38), 20 / math.tan(math.radians(27))
co.location = Vector((0, 3.0 - d * math.cos(a), d * math.sin(a)))
co.rotation_euler = (Vector((0, 3.0, 0)) - co.location).to_track_quat("-Z", "Y").to_euler()
s.render.resolution_x, s.render.resolution_y = 1920, 1080
s.render.filepath = f"{OUT}/ground-{WHICH}.png"
bpy.ops.render.render(write_still=True)
