"""Poses of the Dragon that test its bones (T506); a starting point for its clips.

make(rig, name) sets the pose. bones: degrees about the bone's own X, Y, Z. wings: for arm, hand, outer front finger and
the three fingers that cross the skin (raise, nose up, sweep back), the same for both sides unless wings_r is given.
lift: metres; the dragon never stands in the game, and with 0 the claws of its hind feet touch the floor.
WBC2: glide Aadr.rle, up and down AADRw.RLE, draw and fire AADRf.RLE; it has no fall, only a cloud of pieces (AADRd.RLE).
"""
import math
from mathutils import Euler, Vector

def legs(fore, hind): return {f'{b}_{s}': (a, 0, 0) for s in 'lr' for q, w in ((('upperarm', 'lowerarm', 'hand'), fore), (('thigh', 'calf', 'foot'), hind)) for b, a in zip(q, w)}
def tail(a, b, c, side=0): return {'tail_01': (a, 0, side), 'tail_02': (b, 0, side), 'tail_03': (c, 0, side)}
AIR = legs((22, 34, 22), (28, 14, 30))                                                          # legs back under the belly
POSES = {
    'glide': dict(lift=2, wings=((6, 0, 0), (-3, 0, 0), (-4, 0, 0), (2, 0, 0), (2, 0, 0), (0, 0, 0)), bones={**AIR, **tail(2, 2, 2)}),
    'up': dict(lift=2, wings=((46, 2, 0), (14, 0, 4), (-14, 0, 6), (-6, 0, 0), (-4, 0, 0), (-10, 0, 0)), bones={**AIR, **tail(-5, -8, -8), 'pelvis': (4, 0, 0), 'neck_01': (-6, 0, 0), 'head': (4, 0, 0)}),
    'down': dict(lift=2, wings=((-34, -4, -4), (-22, 0, 0), (-12, 0, 6), (6, 0, 0), (6, 0, 0), (14, 0, 0)), bones={**AIR, **tail(7, 9, 9), 'pelvis': (-4, 0, 0), 'neck_01': (5, 0, 0), 'head': (-2, 0, 0)}),
    'draw': dict(lift=2, wings=((34, 6, 22), (16, 0, 24), (-4, 0, 14), (-4, 0, -4), (-3, 0, -2), (-6, 0, 4)), bones={**AIR, **tail(-8, -12, -14), 'pelvis': (-8, 0, 0), 'neck_01': (-34, 0, 0), 'neck_02': (18, 0, 0), 'head': (26, 0, 0), 'jaw': (6, 0, 0)}),
    'fire': dict(lift=2, wings=((16, -8, -3), (8, -4, -18), (-8, 0, -6), (-4, 0, 2), (-4, 0, 5), (-4, 0, 14)), bones={**legs((-12, 10, 10), (6, 8, 16)), **tail(-6, -14, -20), 'pelvis': (-6, 0, 0), 'neck_01': (26, 0, 0), 'neck_02': (12, 0, 0), 'head': (-16, 0, 0), 'jaw': (32, 0, 0)}),
    'fallen': dict(lift=-.44, wings=((3, 0, 6), (-3, 0, 0), (0, 0, 8), (1, 0, 0), (2, 0, -6), (3, 0, -16)), wings_r=((3, 0, 10), (-3, 0, 14), (0, 0, 18), (1, 0, 0), (2, 0, -6), (3, 0, -16)),
                   bones={**legs((78, 6, 10), (82, 0, 10)), **tail(3, 2, 0, 7), 'neck_01': (12, 0, 12), 'neck_02': (10, 0, 14), 'head': (-6, 14, 12), 'jaw': (8, 0, 0)}),
}


def make(rig, name):
    p = POSES[name]; turns = dict(p['bones'])
    for i in range(6):
        x, y, z = p['wings'][i]; turns[f'wing_l_0{i + 1}'] = (x, -y, z); x, y, z = p.get('wings_r', p['wings'])[i]; turns[f'wing_r_0{i + 1}'] = (x, y, -z)
    for b in rig.pose.bones:
        b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = Euler([math.radians(a) for a in turns.get(b.name, (0, 0, 0))]).to_quaternion(); b.location = Vector()
    rig.pose.bones['pelvis'].location = Vector((0, 0, p['lift']))
