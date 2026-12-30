"""Before the join of a unit with a helmet of its own: long hair goes in under its rim (T703).

    blender -b --factory-startup --python-exit-code 1 -P fit_helmet.py -- <body-light.glb> <helmet-light.glb> <out dir> <metres tall> <low> <high> <half width> <back> <most x> [spot=x,y,z,r]

Metres, facing -Y. Between the heights low and high the hair is drawn in to an ellipse (half width, back: how far behind the neck), from nothing at low; x: how far from
the middle hair can be, what lies further out is shoulder. Hair is told by its colour: ears, gold and leather stay. spot: a place of the light helmet where the colour of the crest
got on the metal: the faces round it take the metal beside them.
"""
import os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
body, helmet, out, *n = sys.argv[sys.argv.index('--') + 1:]; tall, low, high, a, b, most = map(float, n[:6]); spot = [list(map(float, x[5:].split(','))) for x in n[6:]]


def load(f):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); o = next(x for x in bpy.data.objects if x.type == 'MESH'); t = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix(); o.data.transform(t)
    for x in list(bpy.data.objects):
        if x != o: bpy.data.objects.remove(x)
    return o
def save(name): bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=os.path.join(out, name), export_format='GLB', export_tangents=True)


def colours(o):
    im = next(q.image for q in o.data.materials[0].node_tree.nodes if q.type == 'BSDF_PRINCIPLED' for q in [next(l.from_node for l in o.data.materials[0].node_tree.links if l.to_socket == q.inputs['Base Color'])] if q.type == 'TEX_IMAGE')
    w, h = im.size; px = np.array(im.pixels[:]).reshape(h, w, 4)[..., :3]; c = np.zeros((len(o.data.vertices), 3)); m = np.zeros(len(c)); uv = o.data.uv_layers.active.data
    for l in o.data.loops: u = uv[l.index].uv; c[l.vertex_index] += px[int(u[1] % 1 * (h - 1)), int(u[0] % 1 * (w - 1))]; m[l.vertex_index] += 1
    return c / m[:, None]


o = load(body); k = 0; C = colours(o); hair = (C[:, 1] > .66 * C[:, 0]) & (C[:, 2] > .46 * C[:, 0]) & (C[:, 0] - C[:, 2] > .04)
for v in o.data.vertices:                                                        # the light piece looks along +X, 1 long
    x, y, z = v.co.y * tall, -v.co.x * tall, v.co.z * tall; y -= .02; r = np.hypot(x / a, y / (b if y > 0 else .16))
    if low < z < high and abs(x) < most and r > 1 and y > -.06 and hair[v.index]: t = min((z - low) / .07, 1); t = t * t * (3 - 2 * t); s = 1 - t + t / r; v.co.y = x * s / tall; v.co.x = -(y * s + .02) / tall; k += 1
print('hair drawn in', k); save('body-light.glb')
o = load(helmet); uv = o.data.uv_layers.active.data
for x, y, z, r in spot:
    far = [((Vector((x, y, z)) - f.center).length, f) for f in o.data.polygons if f.center.y * y > 0]; into = [f for d, f in far if d < r]; take = min((d, f.index) for d, f in far if d > r * 1.6)[1]; at = uv[o.data.polygons[take].loop_indices[0]].uv.copy()
    for f in into:
        for l in f.loop_indices: uv[l].uv = at
    print('spot', len(into))
save('helmet-light.glb')
