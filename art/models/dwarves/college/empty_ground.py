"""The meadow of the approved pictures with nothing on it, for the film (T498). From ../trading-post/empty_ground.py.

    blender -b --factory-startup --python-exit-code 1 -P empty_ground.py -- <out dir> <before|site|after> [samples, 48]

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

OUT, WHICH = sys.argv[sys.argv.index("--") + 1:][:2]
T = pieces.concept(3).T
LOOK = 5.6  # height of the point the camera looks at: between those of the pictures of the stages and the finished one
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
import field

if WHICH == "before":
    field.battlefield((.1, .2), (-30.0, -29.0), (-31.0, -30.0), 22, 42000)  # the path stays outside the picture
else:
    C = pieces.concept(3).C
    step = C.axes(C.DOOR)[1] * 2.9
    field.battlefield((12.0, 15.5) if WHICH == "site" else (3.8, 6.4), (step.x, step.y), (15.0, -14.0), 22, 42000)


def again(o, x=0, y=0, turn=0):
    """The meadow goes on past its edge: a copy beside it."""
    q = o.copy()
    q.location, q.rotation_euler = (x, y, 0), (0, 0, turn)
    bpy.context.scene.collection.objects.link(q)
    for child in o.children:  # the blades of grass it carries
        c = child.copy()
        bpy.context.scene.collection.objects.link(c)
        c.parent = q
    return q


# This camera looks higher than that of the lower buildings and sees the ends of the ground (32 m to the sides; the grass ends at y 40).
bpy.context.view_layer.update()
meadow = [o for o in bpy.data.objects if o.type == "MESH" and o.name.split(".")[0] in ("ground", "field")]
assert len(meadow) == 7, [o.name for o in bpy.data.objects]
for o in meadow:
    for x in (-64, 0, 64):
        if x:
            again(o, x)
        if o.name.startswith("field"):
            again(o, x, 80, math.pi)  # turned round, so that its wide end meets the other
s, bg, sun, so, cam, co = T.studio(int(sys.argv[-1]) if sys.argv[-1].isdigit() else 48)
s.render.threads_mode, s.render.threads = "FIXED", 8
s.render.film_transparent = False
bg.inputs["Strength"].default_value, sun.energy, sun.angle = .80, 2.6, math.radians(9)
so.rotation_euler = (math.radians(46), 0, math.radians(-42))
cam.angle, a, d = math.radians(54), math.radians(38), 20 / math.tan(math.radians(27))
co.location = Vector((0, -d * math.cos(a), LOOK + d * math.sin(a)))
co.rotation_euler = (Vector((0, 0, LOOK)) - co.location).to_track_quat("-Z", "Y").to_euler()
s.render.resolution_x, s.render.resolution_y = 1920, 1080
s.render.resolution_percentage = 100 if not sys.argv[-1].isdigit() else 40
s.render.filepath = f"{OUT}/ground-{WHICH}.png"
bpy.ops.render.render(write_still=True)
