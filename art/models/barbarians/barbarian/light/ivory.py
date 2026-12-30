"""Give the bone points of the shield the ivory of the approved view: Tripo made them orange (T634).

    blender -b --factory-startup --python-exit-code 1 -P ivory.py -- <raw shield-high.glb> <out glb>

Bone is what is bright and warm; it takes the mean colour of the same texels in views/shield/front.png and keeps its grain.
"""
import sys
import bpy
import numpy as np
from mathutils import Vector

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
BONE = np.array([float(v) for v in sys.argv[sys.argv.index('--') + 3].split(',')])  # mean of the bone in the view, sRGB 0..1
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
o = next(q for q in bpy.context.scene.objects if q.type == 'MESH')
b = next(n for n in o.data.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
im, todo = None, [b.inputs['Base Color'].links[0].from_node]
while todo:
    n = todo.pop()
    if n.type == 'TEX_IMAGE': im = n.image; break
    todo += [l.from_node for i in n.inputs for l in i.links]
a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, 4); c = a[:, :3].copy()
k = np.clip((c[:, 0] - .52) / .12, 0, 1) * np.clip((c[:, 0] - c[:, 2] - .16) / .10, 0, 1); sure = k > .9
print('STATS bone texels', int(sure.sum()), 'of', len(k), 'mean', c[sure].mean(0).round(3), 'to', BONE)
new = np.clip(c * (BONE / c[sure].mean(0)), 0, 1); a[:, :3] = c + (new - c) * k[:, None]
im.pixels.foreach_set(a.ravel()); im.update(); im.pack()
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_image_format='AUTO')
