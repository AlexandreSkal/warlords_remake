"""Parts, joints and bones of the Catapult, shared by the scripts of this folder (T502).

Places come from ../light/make_light.py: there 1 = a wheel diameter, here metres. At rest every bone has the
axes of the world: +X to the machine's left, +Y to the rear, +Z up. So a turn about +X rolls a wheel forward,
throws the arm (its long end goes up and over to the front), and swings what hangs to the rear.
"""
from mathutils import Vector as V

SCALE = .70
PARTS = ['body', 'arm', 'weight', 'sling', 'ball', 'winch', 'wheel_fl', 'wheel_fr', 'wheel_rl', 'wheel_rr']
FILES = {p: p.split('_')[0] for p in PARTS}                                                       # the light file of each part
HUBS = {f'wheel_{n}{s}': V((k * 1.54, y, .5)) * SCALE for n, y in (('f', -1.38), ('r', 1.38)) for s, k in (('l', 1), ('r', -1))}
AXLE, PIN, RING, NECK, BALL, ROLLER = (0, -.5, 2.95), (0, -1.38, 3.272), (0, 2.74, 2.53), (0, 2.74, 2.014), (0, 2.795, 1.014), (0, .68, 1.07)

# name, parent, joint; parents first. The wheels hang from root: the chassis rocks and they stay on the ground.
BONES = [('root', None, (0, 0, 0)), ('body', 'root', (0, 0, .5))] + [(w, 'root', at / SCALE) for w, at in HUBS.items()]
BONES += [('tower_l', 'body', (.87, -.5, .84)), ('tower_r', 'body', (-.87, -.5, .84))]
BONES += [('winch', 'body', ROLLER), ('lever_l', 'body', (.87, *ROLLER[1:])), ('lever_r', 'body', (-.87, *ROLLER[1:]))]
BONES += [('arm', 'body', AXLE), ('weight', 'arm', PIN), ('cord', 'arm', RING), ('pouch', 'cord', NECK), ('ball', 'pouch', BALL)]
BONES = [(n, p, V(at) * SCALE) for n, p, at in BONES]


def bone_of(part, c):
    """The bone of one loose piece: its part and the middle of its box, in wheel diameters. Every piece is stiff."""
    side = 'l' if c.x > 0 else 'r'
    if part == 'body':
        if (V((0, c.y, c.z)) - V(AXLE)).length < .1: return 'arm'                                  # main axle, collars and end discs turn with the arm
        return 'tower_' + side if c.z > 1.2 and abs(c.x) > .6 else 'body'                          # planks, post, bands, cap
    if part == 'sling': return 'cord' if c.z > 2.12 else 'pouch'
    if part == 'winch': return 'lever_' + side if .75 < abs(c.x) < .99 else 'winch'                # upright pin with its bearing
    return part
