"""Light body of the Daemon, reduced from the high detail model (T302).

blender -b -P make_light_body.py -- <high.glb> <out dir> [triangles]

Same way as the Human Peasant (T297), with more triangles left on head, hands and claws. Axes: front +X,
up +Z. Writes body-light.glb and body-light.blend, prints STATS.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reduce import *
from bake import bake_from_high, export, load_high, unwrap

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; target = int(args[2]) if len(args) > 2 else 4200
HEAD, HANDS, FEET = 2.3, 1.35, .95                                        # how much larger each part counts when reducing
high = load_high(src); low = close(high, 'body_light', .0028)
p = points(low); bottom, H = p[:, 2].min(), np.ptp(p[:, 2]); r = (p[:, 2] - bottom) / H; Z = lambda t: bottom + t * H
mask = (abs(p[:, 1]) < .09) & (p[:, 0] > 0) & (r > .48) & (r < .70)
smooth(low, (r > .20) & (r < .89) & (abs(p[:, 1]) < .38) & ~mask, 5)       # veins and folds stay in the normal picture
head = p[(r > .89) & (abs(p[:, 1]) < .08)].mean(0); hand = p[abs(p[:, 1]) > .42].mean(0)
decimate(low, target, [Stretch(1, [(-.35, HANDS), (-.31, 1), (.31, 1), (.35, HANDS)], (hand[0], 0, hand[2])),
                       Stretch(2, [(Z(.18), FEET), (Z(.24), 1), (Z(.86), 1), (Z(.91), HEAD)], (head[0], 0, 0))])
c = np.array([q.center for q in low.data.polygons]); t = (c[:, 2] - bottom) / H
print('faces: head', int((t > .89).sum()), 'hands', int((abs(c[:, 1]) > .40).sum()), 'feet', int((t < .2).sum()), 'all', len(c))
unwrap(low, 60, .003); unfold(low)
bake_from_high(high, low, out, 2048, .010, .026, angle=66)
pull('body/v001/front.png', {'hide': (RED, HIDE), 'cloth': (BLUE, None)}); calm(); export(low, high, out, 'body-light')
