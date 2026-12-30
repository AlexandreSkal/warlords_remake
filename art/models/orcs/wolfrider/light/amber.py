"""The eyes of the light rider: the amber of the high model instead of the Orc's red, and no shine on lids and brow (T677).

    blender -b --factory-startup --python-exit-code 1 -P amber.py -- <eyes.glb> <out.glb>

Runs after `touch_up.py ... eyes`, which paints the eyes of the Orc, and before `tusks.py`.
"""
import sys
import bpy
import numpy as np

src, dst = sys.argv[sys.argv.index('--') + 1:][:2]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
o = next(x for x in bpy.data.objects if x.type == 'MESH'); me = o.data; bs = next(n for n in me.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def behind(sock):
    n = sock.links[0].from_node
    while n.type != 'TEX_IMAGE': n = next(i for i in n.inputs if i.links).links[0].from_node
    return n.image


def pixels(i): a = np.empty(i.size[0] * i.size[1] * 4, np.float32); i.pixels.foreach_get(a); return a.reshape(i.size[1], i.size[0], 4)


def cover(keep, size):
    """Texels of these triangles."""
    got = np.zeros((size, size), bool)
    for t in keep:
        q = np.array([me.uv_layers.active.data[l].uv for l in t.loops]) * size; x0, y0 = np.floor(q.min(0)).astype(int) - 1; x1, y1 = np.ceil(q.max(0)).astype(int) + 1; gx, gy = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); M = np.vstack([q.T, [1, 1, 1]])
        if abs(np.linalg.det(M)) < 1e-9: continue
        k = np.einsum('ij,jkl->ikl', np.linalg.inv(M), np.stack([gx + .5, gy + .5, np.ones(gx.shape)])).min(0) > -.05; got[np.clip(gy[k], 0, size - 1), np.clip(gx[k], 0, size - 1)] = True
    return got


me.calc_loop_triangles(); place = lambda t: sum((o.matrix_world @ me.vertices[v].co for v in t.vertices), o.location * 0) / 3
face = [(t, place(t)) for t in me.loop_triangles]; eyes = [t for t, p in face if abs(p.y) < .055 and .398 < p.z < .437 and p.x > .045]; brow = [t for t, p in face if abs(p.y) < .07 and .33 < p.z < .46 and p.x > .03]
im = behind(bs.inputs['Base Color']); a = pixels(im); c = a[..., :3]; iris = cover(eyes, im.size[0]) & (c[..., 0] > 1.6 * c[..., 1]) & (c[..., 0] > .35); c[iris] = np.clip(c[iris][:, :1] * np.array([1.08, .62, .12]), 0, 1)
im.pixels.foreach_set(a.ravel()); im.update(); im.pack(); print('iris texels', int(iris.sum()))
im = behind(bs.inputs['Roughness']); a = pixels(im); k = cover(brow, im.size[0]); a[k, 1] = np.maximum(a[k, 1], .68); a[k, 2] = 0; im.pixels.foreach_set(a.ravel()); im.update(); im.pack()
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', export_tangents=False); print('SAVED', len(me.loop_triangles))
