"""Keep the team colour off the skin of the Ogre (T709).

    blender -b --factory-startup --python-exit-code 1 <rig/body v003>/ogre.blend -P skin.py -- <out>

The game dyes all that is clearly blue (`light_unit_color.ush`), and his slate skin was: on a red side he would be red. Skin is the
blue of little saturation, cloth the strong one. It becomes a darker violet slate whose blue is at most a tenth over the red, below what
is dyed. The wood of the club, pale pink in a match, comes down to the red-brown of the sheet; its spikes stay bone.
Writes ogre.blend, ogre.glb and T_Ogre_color.png; shape, weights and clips stay as they are."""
import os
import sys

import bpy
import numpy as np

out = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out, exist_ok=True)
image, body = bpy.data.images["ogre_color"], bpy.data.objects["Ogre"]
w, h = image.size
px = np.empty(w * h * 4, np.float32)
image.pixels.foreach_get(px)
px = px.reshape(h, w, 4)


def step(low, high, x):
    t = np.clip((x - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def linear(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def coded(c): return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def dyed(c): return step(.10, .36, (c[..., 2] - c[..., :2].max(-1)) / (c[..., 2] + 1e-4))


c = linear(px[..., :3])
before = dyed(c)
strong = (px[..., 2] - px[..., 0]) / np.maximum(px[..., 2], .01)
skin = (1 - step(.33, .42, strong)) * (c[..., 2] > c[..., :2].max(-1))
top = c[..., :2].max(-1)
slate = np.stack([top, top * .87, np.minimum(c[..., 2], top * 1.10)], -1) * .80
new = c + (slate - c) * skin[..., None]

# The club: every texel of the faces that follow only the weapon bone, and two more around them.
bone, mesh = body.vertex_groups["weapon_l"].index, body.data
held = np.array([any(g.group == bone and g.weight > .5 for g in v.groups) for v in mesh.vertices])
uv, wood = mesh.uv_layers.active.data, np.zeros((h, w), bool)
mesh.calc_loop_triangles()
for t in mesh.loop_triangles:
    if not held[list(t.vertices)].all():
        continue
    a, b, d = (np.array(uv[i].uv) * (w, h) - .5 for i in t.loops)
    x0, y0 = np.maximum(np.floor(np.minimum(np.minimum(a, b), d)).astype(int) - 2, 0)
    x1, y1 = np.ceil(np.maximum(np.maximum(a, b), d)).astype(int) + 3
    yy, xx = np.mgrid[y0:min(y1, h), x0:min(x1, w)]
    area = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0])
    if abs(area) < 1e-6:
        continue
    inside = np.ones(xx.shape, bool)
    for p, q in ((a, b), (b, d), (d, a)):
        side = ((q[0] - p[0]) * (yy - p[1]) - (q[1] - p[1]) * (xx - p[0])) * np.sign(area)
        inside &= side >= -2 * np.hypot(*(q - p))
    wood[y0:min(y1, h), x0:min(x1, w)] |= inside
light = c @ np.array([.3, .59, .11])
grey = light[..., None]
brown = np.clip(grey + (c - grey) * 1.45, 0, 1) * (.50, .42, .38)  # its own red-brown, stronger: the game takes a quarter of every colour away
new = np.where(wood[..., None], new + (brown - new) * (1 - step(.16, .34, light))[..., None], new)

after = dyed(new)
print(f"SKIN {skin.mean():.1%} of the picture, dyed before {before[skin > .9].mean():.2f}, after {after[skin > .9].mean():.3f}; "
      f"cloth {before[strong > .45].mean():.2f} -> {after[strong > .45].mean():.2f}; club {wood.mean():.1%}")
px[..., :3] = coded(np.clip(new, 0, 1))
image.pixels.foreach_set(px.ravel())
image.update()
image.file_format = "PNG"
image.save(filepath=os.path.join(out, "T_Ogre_color.png"))
# Packing again keeps the old bytes, so the picture comes back from the file and takes the place of the old one.
fresh = bpy.data.images.load(os.path.join(out, "T_Ogre_color.png"))
fresh.pack()
image.user_remap(fresh)
bpy.data.images.remove(image)
fresh.name = "ogre_color"
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "ogre.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(out, "ogre.glb"))
