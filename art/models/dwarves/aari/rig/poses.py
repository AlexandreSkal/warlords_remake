"""Poses of the Griffon that test its bones (T507); a starting point for its clips.

make(rig, name) sets the pose. bones: (degrees about the bone's own X, Y, Z); for a leg + swings it back.
wings: for shoulder, elbow, wrist and tip feathers (raise, nose up, sweep back), the same for both sides.
lift: metres; the Griffon never stands in the game, and with 0 its paws touch the floor.
"""
import math
from mathutils import Euler, Vector

def fore(arm, low, paw, side='lr'): return {f'{b}_{s}': (a, 0, 0) for s in side for b, a in (('upperarm', arm), ('lowerarm', low), ('hand', paw))}
def hind(thigh, calf, foot, toes, side='lr'): return {f'{b}_{s}': (a, 0, 0) for s in side for b, a in (('thigh', thigh), ('calf', calf), ('foot', foot), ('ball', toes))}
def tail(a, b, c, swing=0): return {'tail_01': (a, 0, swing), 'tail_02': (b, 0, swing), 'tail_03': (c, 0, swing)}
FLY = {**fore(-38, 62, 30), **hind(30, 18, 12, 38), **tail(24, 14, 10)}                              # front paws gathered forward, hind legs trailing
POSES = {
    'stand': dict(lift=0, wings=((6, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0)), bones={}),
    'glide': dict(lift=2, wings=((6, 0, 0), (-2, 0, 0), (-3, 0, 0), (6, 0, 0)), bones=FLY),
    'up': dict(lift=2, wings=((38, 4, 0), (8, 0, 0), (-10, 0, 6), (-14, 0, 0)), bones={**FLY, 'spine_02': (3, 0, 0), 'head': (-4, 0, 0)}),
    'down': dict(lift=2, wings=((-24, -4, -3), (-10, 0, 0), (-8, 0, 0), (16, 0, 0)), bones={**FLY, 'pelvis': (-3, 0, 0), 'head': (4, 0, 0)}),
    'strike': dict(lift=2, wings=((40, 8, -4), (10, 4, 0), (-4, 0, 0), (-10, 0, 0)),
                   bones={**fore(-78, 18, -28, 'l'), **fore(-28, 58, 30, 'r'), **hind(6, 10, 0, 20), **tail(-8, 10, 14, 6), 'pelvis': (-24, 0, 0), 'spine_02': (-6, 0, -8), 'neck_01': (12, 0, 4), 'head': (18, 0, 4), 'jaw': (24, 0, 0)}),
    'fallen': dict(lift=-.51, wings=((-25, -6, 4), (-2, 0, -4), (-4, 0, 14), (3, 0, 4)),
                   bones={**fore(-78, -6, 0), **hind(-58, 122, -58, -6), **tail(38, 10, 14, 10), 'neck_01': (14, 0, 10), 'head': (16, 6, 14), 'jaw': (10, 0, 0)}),
}


def make(rig, name):
    p = POSES[name]; turns = dict(p['bones'])
    for i, (x, y, z) in enumerate(p['wings']): turns[f'wing_l_0{i + 1}'] = (x, -y, z); turns[f'wing_r_0{i + 1}'] = (x, y, -z)
    for b in rig.pose.bones:
        b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = Euler([math.radians(a) for a in turns.get(b.name, (0, 0, 0))]).to_quaternion(); b.location = Vector()
    rig.pose.bones['pelvis'].location = Vector((0, 0, p['lift']))
