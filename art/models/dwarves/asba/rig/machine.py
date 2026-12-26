"""Parts, joints and bones of the Battering Ram, shared by the scripts of this folder (T426).

Places come from ../light/make_light.py: there 1 = a wheel diameter, here metres. At rest every bone has the
axes of the world: +X to the machine's left, +Y to the rear, +Z up. So a turn about +X rolls a wheel
forward, leans a frame forward, and swings a sling (which hangs) to the rear.
"""
from mathutils import Vector as V

SCALE = .68
PARTS = ['body', 'log', 'head', 'sling_f', 'sling_r', 'wheel_fl', 'wheel_fr', 'wheel_ml', 'wheel_mr', 'wheel_rl', 'wheel_rr']
FILES = {p: p.split('_')[0] for p in PARTS}                                                       # the light file of each part
HUBS = {f'wheel_{n}{s}': V((k * 1.05, y, .5)) * SCALE for n, y in (('f', -1.79), ('m', -.68), ('r', 1.51)) for s, k in (('l', 1), ('r', -1))}
SLINGS = {'sling_f': -1.07, 'sling_r': .98}; FRAMES = {'frame_f': -1.65, 'frame_m': -.16, 'frame_r': 1.74}      # y of each
POLE, KNOT, FOOT, ENDS = 2.57, 1.75, .85, 1.12                                                              # heights: ridge pole; knot on the log; feet of the posts; loose rope ends

# name, parent, joint; parents first. The wheels hang from root: the frame rocks and they stay on the ground.
BONES = [('root', None, (0, 0, 0)), ('body', 'root', (0, 0, .5))] + [(w, 'root', at / SCALE) for w, at in HUBS.items()]
BONES += [(f, 'body', (0, y, FOOT)) for f, y in FRAMES.items()]
BONES += [('pole', 'frame_f', (0, FRAMES['frame_f'], POLE))] + [(s, 'pole', (0, y, POLE)) for s, y in SLINGS.items()]
BONES += [('log', 'sling_f', (0, SLINGS['sling_f'], KNOT)), ('head', 'log', (0, -2.72, 1.42))]
BONES += [('ends_f', 'log', (0, SLINGS['sling_f'], ENDS)), ('ends_r', 'log', (0, SLINGS['sling_r'], ENDS))]
BONES = [(n, p, V(at) * SCALE) for n, p, at in BONES]


def bone_of(part, c):
    """The bone of one loose piece: its part and the middle of its box, in wheel diameters. Every piece is stiff."""
    if part == 'body':
        if c.z < 1: return 'body'                                                                 # beams, spikes, iron, axles
        if abs(c.x) < .35 and (abs(c.y) > 2 or c.z > 2.45): return 'pole'                         # with its claws
        return min(FRAMES, key=lambda f: abs(FRAMES[f] - c.y))                                    # posts, bolts, shields
    if part in SLINGS:
        if c.z > 2.4: return 'pole'                                                               # turns round the pole
        if c.z < ENDS: return part.replace('sling', 'ends')                                       # the two loose ends under the log
        return part if c.z > KNOT else 'log'                                                      # ropes and knot; turns round the log
    return part
