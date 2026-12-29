"""Give the Rune Elder the proportions of the first Dwarf Hero (T613; the owner found model/body v002 a caricature).

    blender -b --factory-startup -P hero_shape.py -- <body.glb, high or light> <out.glb>

One smooth change of the whole space, so face, clothes and texture stay those of v002: head to seven tenths, shoulders and belt
higher, trunk and robe narrower and less deep, hands smaller. Landmarks measured on dwarf-hero model/light v001 at 1.50 m.
Axes in and out: front +X, longest side 1.
"""
import sys
import bpy
import numpy as np
from mathutils import Matrix

HEAD, WIDE, DEEP = .71, .86, .83                                 # head; trunk across; trunk front to back
#        sole  hem  belt  arms  fur   mouth  eyes  crown
Z = np.array([(0, 0), (.17, .185), (.745, .860), (.99, 1.115), (1.10, 1.210), (1.21, 1.300), (1.33, 1.386), (1.50, 1.507)])
X = np.array([(0, 0), (.30, .30 * WIDE), (.64, .618), (.88, .818)])      # middle, side of the trunk, wrist, finger tips
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
ramp = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def soft(points, width=.05):
    """The line through the points with its corners rounded over `width`."""
    t = np.linspace(-.2, 1.8, 4001); a, b = points.T; s = np.diff(b) / np.diff(a)
    y = np.interp(t, a, b); y = np.where(t < a[0], b[0] + (t - a[0]) * s[0], np.where(t > a[-1], b[-1] + (t - a[-1]) * s[-1], y))
    n = int(width / (t[1] - t[0])) | 1; k = np.hanning(n + 2)[1:-1]; y = np.convolve(np.pad(y, n // 2, mode='reflect', reflect_type='odd'), k / k.sum(), 'valid')
    return lambda v: np.interp(v, t, y)


def shape(p):
    """Points in metres, front -Y, x to his left, 1.50 m high."""
    x, y, z = p.T; a = np.abs(x); up, side = soft(Z), soft(X)
    head = ramp(z, 1.00, 1.19) * (1 - ramp(a, .21, .37)); hand = ramp(a, .62, .70)
    nx = side(a) - side(0.); nx *= 1 - (1 - HEAD / WIDE) * head
    ny = y * DEEP * (1 - head) + (y * HEAD - .025) * head
    axis = up(.995); nz = up(z); nz = nz + (axis + (nz - axis) * .86 - nz) * hand
    return np.stack([np.sign(x) * nx, ny, nz], 1)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
    o = next(o for o in bpy.data.objects if o.type == 'MESH'); m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix()
    for e in [e for e in bpy.data.objects if e != o]: bpy.data.objects.remove(e)
    me = o.data; c = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3); low = c[:, 2].min(); s = 1.5 / np.ptp(c[:, 2])
    p = shape(np.stack([c[:, 1] * s, -c[:, 0] * s, (c[:, 2] - low) * s], 1)); q = np.stack([-p[:, 1], p[:, 0], p[:, 2]], 1)
    q = (q - (q.min(0) + q.max(0)) / 2) / np.ptp(q, axis=0).max()
    sharp = me.has_custom_normals
    if sharp: bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.mesh.customdata_custom_splitnormals_clear()
    me.vertices.foreach_set('co', q.ravel()); me.update()
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB'); print('SHAPED', len(c), 'points', np.ptp(p, axis=0).round(3))


if __name__ == '__main__': main()
