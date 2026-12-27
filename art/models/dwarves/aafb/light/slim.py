"""The change the owner asked for on 2026-12-27: a slimmer body and larger wings (T529).

blender -b --factory-startup --python-exit-code 1 -P slim.py -- <light-set.glb v001> <out.glb v002>
The body behind the neck gets SLIM of its width and height; head, ears and length stay. Each wing grows by GROW from its
shoulder, which follows the slimmer side of the body. Points here face -Y, +X is the left, 0 in the middle, as in the
light set after TURN; rig/firebat.py moves the bones with the same two functions.
"""
import os, sys
import numpy as np

SLIM = .80; GROW = 1.15; SHOULDER = np.array((.150, -.112, .0115))


def body(p):
    p = np.array(p, float); t = np.clip((p[..., 1] + .30) / .15, 0, 1); k = 1 - (1 - SLIM) * t * t * (3 - 2 * t); p[..., 0] *= k; p[..., 2] *= k; return p


def wing(p, back=False):
    """Of either side. back: from the new shape to the first one."""
    p = np.array(p, float); side = np.where(p[..., :1] < 0, -1, 1) * np.array((1, 0, 0)) + np.array((0, 1, 1)); a, b = SHOULDER * side, body(SHOULDER) * side
    return a + (p - b) / GROW if back else b + (p - a) * GROW


if __name__ == '__main__':
    import bpy
    from mathutils import Matrix
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; turn = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o.type == 'MESH']:
        m = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix(); o.data.transform(turn @ m); p = np.array([v.co for v in o.data.vertices])
        p = (body if o.name.startswith('body') else wing)(p); o.data.vertices.foreach_set('co', p.ravel()); o.data.transform(turn.inverted()); o.data.update()
        print('SLIM', o.name, p.min(0).round(3), p.max(0).round(3))
    for o in [o for o in bpy.data.objects if o.type != 'MESH']: bpy.data.objects.remove(o)
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_tangents=True)
