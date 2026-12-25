"""Light body of the Eagle, reduced from the high detail model (T345).

blender -b -P make_light_body.py -- <body high.glb> <folder of piece_views.py> <out dir> [triangles]

Same way as the Daemon (T302): closed with voxels, reduced with more triangles left on head and feet, baked at
2048 px. Axes: front +X, up +Z; the body is 1 long.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from colours import *
from reduce import *
from bake import bake_from_high, export, load_high, unwrap

args = sys.argv[sys.argv.index('--') + 1:]; src, views, out = args[:3]; target = int(args[3]) if len(args) > 3 else 3400
HEAD, FEET = 1.7, 1.5                                                      # how much larger each part counts when reducing
high = load_high(src); low = close(high, 'body_light', .0028)
p = points(low); front, foot = p[:, 0].max(), p[:, 2].min()
smooth(low, (p[:, 0] < front - .29) & (p[:, 2] > foot + .20), 5)          # feathers stay in the normal picture
decimate(low, target, [Stretch(0, [(front - .32, 1), (front - .24, HEAD)], (0, 0, p[p[:, 0] > front - .25][:, 2].mean())),
                       Stretch(2, [(foot + .14, FEET), (foot + .20, 1)], (p[p[:, 2] < foot + .12][:, 0].mean(), 0, 0))])
unwrap(low, 60, .003); unfold(low)
bake_from_high(high, low, out, 2048, .010, .026, angle=66)
match([os.path.join(views, f'body-{v}.png') for v in ('front', 'left')], {'white': LIGHT, 'yellow': BRIGHT, 'brown': PLAIN}); matte(.55); calm(); export(low, high, out, 'body-light')
