"""The lizard made ready for a rider: the horns under the saddle go flat, those behind it grow (T676). Metres as in rig/lizard.py of the Basilisk.

    blender -b --factory-startup --python-exit-code 1 -P seat_horns.py -- <mount-high.glb> <out.glb>
"""
import math, os, sys
import bpy
import numpy as np
from mathutils import Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../../../minotaurs/basilisk/rig')]
from lizard import LONG
FLAT = ((-.68, -.455), (-.43, -.235), (-.215, -.065)); GROW = ((-.045, .100, .70, 2.3), (.115, .262, .655, 1.9), (.275, .39, .612, 1.45))        # y from, y to, height of its foot, times


def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def horns(c):
    """New places of the points c (metres); used by the high and the light model alike."""
    X, Y, Z = c.T; new = c.copy()
    back = lambda y: np.interp(y, (-.70, -.44, -.23, -.05, .10), (.768, .790, .755, .715, .682))
    for a, b in FLAT:
        top = back(Y) - 1.1 * X ** 2; k = ramp(Y, a - .015, a + .01) * (1 - ramp(Y, b - .01, b + .015)) * (abs(X) < .13); over = np.maximum(Z - top, 0); new[:, 2] -= over * .93 * k
    for a, b, foot, g in GROW:
        mid = (a + b) / 2; k = (Y > a) * (Y < b) * (1 - ramp(abs(X), .05, .085)); h = np.maximum(Z - foot, 0) * k; new[:, 2] += h * (g - 1); w = np.clip(h / .06, 0, 1)
        new[:, 0] += X * w * (g ** .45 - 1); new[:, 1] += (Y - mid) * w * (g ** .45 - 1)
    return new


if __name__ == '__main__':
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); o = next(x for x in bpy.data.objects if x.type == 'MESH'); m = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix()
    o.data.transform(Matrix.Rotation(math.radians(-90), 4, 'Z') @ m); c = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3).astype(float); c *= LONG / np.ptp(c[:, 1]); c[:, 2] -= c[:, 2].min()
    o.data.vertices.foreach_set('co', horns(c).astype(np.float32).ravel()); o.data.update(); [bpy.data.objects.remove(x) for x in list(bpy.data.objects) if x != o]; o.name = 'mount'; o.data.attributes.remove(o.data.attributes['custom_normal']) if 'custom_normal' in o.data.attributes else None
    o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth(); bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True); print('MOUNT', out)
