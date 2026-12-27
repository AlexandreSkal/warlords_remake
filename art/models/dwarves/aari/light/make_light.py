"""Light body or left wing of the Griffon, reduced from its high detail model (T504).

blender -b -P make_light.py -- <body|wing> <high.glb> <out dir> [triangles]

Same way as the Daemon and the Eagle: closed with voxels, reduced with more triangles left where the eye looks, the
detail baked at 2048 px. Metres, front +X, up +Z. Writes <piece>-light.glb and .blend, prints STATS.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../../daemons/daemon/light'))
from reduce import *
from bake import bake_from_high, export, load_high, unwrap

args = sys.argv[sys.argv.index('--') + 1:]; piece, src, out = args[:3]
target = int(args[3]) if len(args) > 3 else dict(body=3820, wing=1080)[piece]
high = load_high(src); low = close(high, piece + '_light', dict(body=.005, wing=.0045)[piece]); p = points(low)
if piece == 'body':
    HEAD, FEET = 2.1, 1.25                                                 # how much larger each part counts when reducing
    smooth(low, (p[:, 0] < .72) & (p[:, 2] > .28), 6)                      # feathers and fur stay in the normal picture
    put(low, points(low) / 2)                                              # Stretch knows only -1 to 1
    decimate(low, target, [Stretch(0, [(.31, 1), (.38, HEAD)], (0, 0, .625)), Stretch(2, [(.065, FEET), (.10, 1)], (0, 0, 0))])
    put(low, points(low) * 2)
else:
    smooth(low, p[:, 1] < 1.10, 4)
    THICK = .6                                                             # below 1 the outline wins over the relief
    put(low, points(low) * (1, 1, THICK)); decimate(low, target); put(low, points(low) * (1, 1, 1 / THICK))
unwrap(low, 60, .003); unfold(low)
bake_from_high(high, low, out, 2048, .02, .05, angle=66)
matte(.6); calm(); export(low, high, out, piece + '-light')
