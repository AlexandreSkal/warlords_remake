"""Light head of the Battering Ram, reduced from its high detail model (T404).

blender -b --factory-startup -P make_light_head.py -- <head-high.glb of make_head.py> <out dir> [triangles]

Same way as the Eagle and the Daemon: closed with voxels, tufts smoothed, reduced with more triangles left on the
face, baked at 2048 px. The back of the collar that lies against the log is left out. Machine axes and places.
"""
import os, sys
import bmesh, bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../../../daemons/daemon/light')]
from reduce import calm, close, points, put, smooth, unfold, Stretch
import reduce
from bake import bake_from_high, export, load_high, unwrap

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; target = int(args[2]) if len(args) > 2 else 1200
FACE, LOG_Z, BACK = 1.35, 1.42, -2.73
high = load_high(src)
for im in bpy.data.images: im.name = 'source'                               # calm() looks for the light picture by its name
low = close(high, 'head_light', .008); p = points(low)
print('closed', len(p), 'corners', p.min(0).round(3), p.max(0).round(3))
smooth(low, (p[:, 2] < LOG_Z + .30) & (p[:, 1] < BACK - .20), 3)                                        # tufts stay in the normal picture
move = np.array((0, 3.5, -LOG_Z)); put(low, points(low) + move)                                         # Stretch works between -1 and 1
front = points(low)[:, 1].min(); reduce.decimate(low, target, [Stretch(1, [(front + .45, FACE), (front + .75, 1)], (0, 0, -.35))]); put(low, points(low) - move)
bm = bmesh.new(); bm.from_mesh(low.data)
hid = [f for f in bm.faces if f.normal.y > .5 and all(BACK - .16 < v.co.y < BACK - .01 and np.hypot(v.co.x, v.co.z - LOG_Z) < .32 for v in f.verts)]
print('behind the log', len(hid)); bmesh.ops.delete(bm, geom=hid, context='FACES'); bm.to_mesh(low.data); bm.free()
unwrap(low, 60, .003); unfold(low); bake_from_high(high, low, out, 2048, .03, .08, angle=66)

calm(); export(low, high, out, 'head-light')
