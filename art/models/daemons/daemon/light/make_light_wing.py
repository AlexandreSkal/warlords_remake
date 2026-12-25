"""Light left wing of the Daemon, reduced from the high detail model (T302).

blender -b -P make_light_wing.py -- <high.glb> <out dir> [triangles]

One wing is made; the right one is its mirror with the same picture. The thickness counts THICK times when
reducing, so the bones stay raised over the skin. Axes: front +X, up +Z, body at the -Y side.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reduce import *
from bake import bake_from_high, export, load_high, unwrap

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; target = int(args[2]) if len(args) > 2 else 780
THICK = 1.5
high = load_high(src); low = close(high, 'wing_light', .0035)
smooth(low, np.ones(len(low.data.vertices), bool), 3)
put(low, points(low) * (THICK, 1, 1)); decimate(low, target); put(low, points(low) * (1 / THICK, 1, 1))
unwrap(low, 66, .004); unfold(low)
bake_from_high(high, low, out, 2048, .02, .05, angle=60)
pull('wing/v001/front.png', {'skin': (RED, HIDE), 'paint': (BLUE, None)}); matte(.6); calm(); export(low, high, out, 'wing-light')
