"""What the game dyes in the colour of the side: his cap and mantle, never the fur of the wolf (T677).

    blender -b --factory-startup --python-exit-code 1 -P team_blue.py -- wolf|rider <body-light.glb> <out.glb>

`light_unit_color.ush` takes every texel that is clearly blue for team cloth: (b - max(r, g)) / b over .10 begins to be dyed, over .36 it is whole.
The navy coat of the wolf passed it. Wolf: its blue is held under .06, cold charcoal still. Rider: his cloth, worn and grey in places, is made clearly blue.
Runs last on each light body, before make_tack.py and join.py.
"""
import sys
import bpy
import numpy as np

who, src, dst = sys.argv[sys.argv.index('--') + 1:][:3]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
o = next(x for x in bpy.data.objects if x.type == 'MESH'); n = next(x for x in o.data.materials[0].node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'].links[0].from_node
while n.type != 'TEX_IMAGE': n = next(i for i in n.inputs if i.links).links[0].from_node
im = n.image; a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, 4); s = a[:, :3]
lin = np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4); top = lin[:, :2].max(1); b = lin[:, 2]; blue = (b - top) / (b + 1e-4); mask = lambda v: np.clip((v - .10) / .26, 0, 1); print(who, 'dyed before', round(float(mask(blue).mean()), 4))
if who == 'wolf': lin[:, 2] = np.minimum(b, top / (1 - .06))
else: k = blue > .10; want = np.minimum(np.maximum(.10 + (blue[k] - .10) * 2.6, blue[k]), .62); lin[k, :2] *= ((1 - want) * b[k] / np.maximum(top[k], 1e-6))[:, None]
b, top = lin[:, 2], lin[:, :2].max(1); print(who, 'dyed after', round(float(mask((b - top) / (b + 1e-4)).mean()), 4)); a[:, :3] = np.where(lin <= .0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - .055); im.pixels.foreach_set(a.ravel()); im.update(); im.pack()
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', export_tangents=False)
