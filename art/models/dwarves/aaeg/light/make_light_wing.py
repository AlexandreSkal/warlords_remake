"""Light left wing of the Eagle, reduced from the high detail model (T345).

blender -b -P make_light_wing.py -- <wing high.glb> <folder of piece_views.py> <out dir> [triangles]

The right wing is its mirror with the same picture. Axes: upper side +X, tip +Z, leading edge +Y; the wing is 1 long.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from colours import *
from reduce import *
from bake import bake_from_high, export, load_high, unwrap

args = sys.argv[sys.argv.index('--') + 1:]; src, views, out = args[:3]; target = int(args[3]) if len(args) > 3 else 1176
THICK = .6                                                                 # below 1 the outline wins over the relief: the split feathers of the tip stay whole
high = load_high(src); low = close(high, 'wing_light', .0026)
smooth(low, points(low)[:, 2] < .22, 3)
put(low, points(low) * (THICK, 1, 1)); decimate(low, target); put(low, points(low) * (1 / THICK, 1, 1))
unwrap(low, 66, .004); unfold(low)
bake_from_high(high, low, out, 2048, .012, .03, angle=60)
match([os.path.join(views, f'wing-{v}.png') for v in ('front', 'back')], {'white': LIGHT, 'orange': BRIGHT, 'brown': PLAIN}); matte(.55); calm(); export(low, high, out, 'wing-light')
