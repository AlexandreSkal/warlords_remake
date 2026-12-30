"""The high detail models of the Firebat (Tripo, dwarves/aafb model/body and model/wing) in the shape and colours of the Giant Bat (T671).

blender -b --factory-startup --python-exit-code 1 -P high_set.py -- <high-set.glb of dwarves/aafb/light/make_set.py ... high> <out dir>
blender ... -P high_set.py -- <light-set.glb v002 of dwarves/aafb model/light> <out dir> light: the same for the light pieces, light-set.glb.
Writes body-high.glb, wing-high.glb (the right one) and high-set.glb, in metres, facing +X as the set of the Firebat. No Tripo run.
"""
import os, sys
import bpy
import numpy as np
from mathutils import Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../dwarves/aafb/rig')]
import make_bat, shape
from firebat import FLOOR, TURN, slim



def places(o, co):
    """Place of every pixel of the picture of a dense model: samples on each face, then the nearest for the rest."""
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); size = o['size']; lo, ve = np.empty(n * 3, 'i4'), np.empty(n * 3, 'i4'); me.loop_triangles.foreach_get('loops', lo); me.loop_triangles.foreach_get('vertices', ve)
    uv = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers[0].data.foreach_get('uv', uv); q = uv.reshape(-1, 2)[lo].reshape(n, 3, 2) * size; p = co[ve].reshape(n, 3, 3).astype('f4')
    pos = np.zeros((size, size, 3), 'f4'); have = np.zeros((size, size), bool); m = 6 if n > 1e5 else 160
    for i in range(m + 1):
        for j in range(m + 1 - i):
            w = np.array((i, j, m - i - j), 'f4') / m; at = np.einsum('i,nij->nj', w, q).astype(int) % size; pos[at[:, 1], at[:, 0]] = np.einsum('i,nij->nj', w, p); have[at[:, 1], at[:, 0]] = True
    for _ in range(12):
        for ax, k in ((0, 1), (0, -1), (1, 1), (1, -1)): h = np.roll(have, k, ax); new = h & ~have; pos[new] = np.roll(pos, k, ax)[new]; have |= new
    return pos, have


src, out, kind = (sys.argv[sys.argv.index('--') + 1:] + ['high'])[:3]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); bpy.context.view_layer.update()
got = {}; F = np.array(FLOOR)
for o in [o for o in bpy.data.objects if o.type == 'MESH']: m = o.matrix_world.copy(); o.parent = None; o.data.transform(TURN @ m); o.matrix_world = Matrix(); got[o.name.split('.')[0]] = o
for o in [o for o in bpy.data.objects if o.type != 'MESH']: bpy.data.objects.remove(o)
done = {}
for name, o in got.items():
    me = o.data; n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); skin = name.startswith('body')
    co = (co if kind == 'light' else (slim.body if skin else slim.wing)(co)) + F                             # first the present shape of the Firebat (T529), then ours
    me.vertices.foreach_set('co', co.ravel()); mat = me.materials[0]; im = next(q for q in mat.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Base Color'].links[0].from_node.image
    if im.name not in done and 'left' not in name:
        while len(me.uv_layers) > 1: me.uv_layers.remove(me.uv_layers[-1])
        o['size'] = im.size[0]; pos, have = places(o, co); a = make_bat.pixels(im); size = im.size[0]; new = a.copy(); c = shape.paint(a[..., :3], pos, np.full((size, size), 0 if skin else 1)); new[..., :3] = np.where(have[..., None], c, shape.EARTH)
        im.pixels.foreach_set(new.ravel()); im.update(); im.pack(); done[im.name] = im
        if skin and kind == 'high': r = next(i for i in bpy.data.images if i.name.startswith('ORM') and i.name[4:] == im.name[6:]); assert r.size[0] == size; r.pixels.foreach_set(shape.matt_eyes(make_bat.pixels(r), pos).ravel()); r.update(); r.pack()
    co = (shape.body if skin else shape.wing)(co) - F; me.vertices.foreach_set('co', co.ravel()); me.transform(TURN.inverted()); me.update(); print('HIGH', name, len(me.polygons), co.min(0).round(3), co.max(0).round(3))
def save(names, file):
    bpy.ops.object.select_all(action='DESELECT')
    for k in names: got[k].select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, file), export_format='GLB', use_selection=True)
if kind == 'high': save(['body_high'], 'body-high.glb'); save(['wing_high'], 'wing-high.glb')
save(list(got), kind + '-set.glb')
