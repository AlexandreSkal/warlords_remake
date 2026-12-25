"""Poses of the Eagle that test its bones (T351); a starting point for its clips.

make(rig, name) sets the pose. bones: (degrees about the bone's own X, Y, Z). wings: for shoulder, elbow, wrist
and tip feathers (raise, nose up, sweep back), the same for both sides unless wings_r is given.
lift: metres; the bird never stands in the game, and with 0 its toes touch the floor.
"""
import math
from mathutils import Euler, Vector

def legs(thigh, calf, foot, toes): return {f'{b}_{s}': (a, 0, 0) for s in 'lr' for b, a in (('thigh', thigh), ('calf', calf), ('foot', foot), ('ball', toes))}
def fan(deg): return {'tail_l': (0, 0, -deg), 'tail_r': (0, 0, deg)}                              # + opens it
TUCKED = legs(52, 22, 30, 25)                                                                    # legs back under the tail, claws half closed
POSES = {
    'glide': dict(lift=2, wings=((6, 0, 0), (-2, 0, 0), (-3, 0, 0), (6, 0, 0)), bones={**TUCKED, 'head': (4, 0, 0)}),
    'up': dict(lift=2, wings=((36, 4, 0), (8, 0, 0), (-12, 0, 6), (-14, 0, 0)), bones={**TUCKED, 'pelvis': (4, 0, 0), 'head': (-4, 0, 0)}),
    'down': dict(lift=2, wings=((-24, -6, -4), (-10, 0, 0), (-8, 0, 0), (16, 0, 0)), bones={**TUCKED, 'pelvis': (-3, 0, 0), 'head': (3, 0, 0), 'tail': (-6, 0, 0)}),
    'dive': dict(lift=2, wings=((8, 0, 6), (-4, 0, -14), (-6, 0, 34), (0, 0, 12)), bones={**TUCKED, **fan(-7), 'pelvis': (24, 0, 0), 'neck_01': (-8, 0, 0), 'head': (-8, 0, 0)}),
    'strike': dict(lift=2, wings=((38, 10, -4), (12, 4, 0), (-4, 0, 0), (-10, 0, 0)), bones={**legs(-16, -14, -18, -22), **fan(9), 'pelvis': (-52, 0, 0), 'neck_01': (24, 0, 0), 'head': (28, 0, 0), 'tail': (-22, 0, 0)}),
    'fallen': dict(lift=-.165, wings=((-5, -17, 4), (-3, -3, -4), (-4, 0, 12), (3, 0, 4)), wings_r=((-5, -17, 8), (-1, -3, -10), (-4, 0, 26), (3, 0, 8)),
                   bones={**legs(80, 6, 25, 15), 'pelvis': (0, 0, 0), 'neck_01': (10, 0, 14), 'head': (8, 12, 22), 'tail': (-4, 0, 6)}),
}


def make(rig, name):
    p = POSES[name]; turns = dict(p['bones'])
    for i in range(4):
        x, y, z = p['wings'][i]; turns[f'wing_l_0{i + 1}'] = (x, -y, z); x, y, z = p.get('wings_r', p['wings'])[i]; turns[f'wing_r_0{i + 1}'] = (x, y, -z)
    for b in rig.pose.bones:
        b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = Euler([math.radians(a) for a in turns.get(b.name, (0, 0, 0))]).to_quaternion(); b.location = Vector()
    rig.pose.bones['pelvis'].location = Vector((0, 0, p['lift']))
