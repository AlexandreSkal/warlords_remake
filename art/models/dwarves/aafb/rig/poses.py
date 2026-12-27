"""Poses of the Firebat that test its bones (T527); a starting point for its clips.

make(rig, name) sets the pose. bones: degrees about the bone's own X, Y, Z. wings: for arm, forearm, hand, outer arm and
finger (raise, nose up, sweep back), the same for both sides unless wings_r is given.
lift: metres; the firebat never stands in the game, and with 0 its belly touches the floor.
WBC2 (art/concepts/dwarves/aafb/wbc2-details.md): the wings go from a high U to a low V; in the attack the head reaches
forward and spits a small ball of fire; it has no fall, it bursts in a ball of fire.
"""
import math
from mathutils import Euler, Vector

def ears(x, z): return {'ear_l': (x, 0, z), 'ear_r': (x, 0, -z)}
POSES = {
    'glide': dict(lift=2, wings=((4, 0, 0), (2, 0, 0), (-3, 0, 0), (-4, 0, 0), (0, 0, 0)), bones={}),
    'up': dict(lift=2, wings=((38, 0, 0), (16, 0, 0), (8, 0, 0), (-10, 0, 0), (-8, 0, 0)), bones={'pelvis': (3, 0, 0), 'neck_01': (-3, 0, 0), **ears(8, 0)}),
    'down': dict(lift=2, wings=((-32, 0, 0), (-12, 0, 0), (-8, 0, 0), (8, 0, 0), (12, 0, 0)), bones={'pelvis': (-3, 0, 0), 'neck_01': (3, 0, 0), **ears(-6, 0)}),
    'draw': dict(lift=2, wings=((28, 4, 12), (12, 0, 10), (4, 0, 8), (-8, 0, 6), (-6, 0, 0)), bones={'pelvis': (-12, 0, 0), 'neck_01': (-14, 0, 0), 'head': (18, 0, 0), 'jaw': (5, 0, 0), **ears(-20, 0)}),
    'spit': dict(lift=2, wings=((-14, -4, -12), (-6, 0, -8), (-4, 0, -4), (4, 0, 4), (6, 0, 0)), bones={'pelvis': (10, 0, 0), 'neck_01': (8, 0, 0), 'head': (-10, 0, 0), 'jaw': (32, 0, 0), **ears(-28, 0)}),
    'fallen': dict(lift=.0, wings=((-9, -22, 4), (-4, -3, 6), (7, 4, 8), (2, 1, 6), (0, 0, 0)), wings_r=((-23, -7, 9), (-2, -10, 8), (15, -1, 5), (3, -1, 5), (4, 0, 0)),
                   bones={'pelvis': (0, 5, 0), 'neck_01': (12, 0, 10), 'head': (10, 0, 14), 'jaw': (10, 0, 0), **ears(-30, 0)}),
}


def make(rig, name):
    p = POSES[name]; turns = dict(p['bones'])
    for i in range(5):
        x, y, z = p['wings'][i]; turns[f'wing_l_0{i + 1}'] = (x, -y, z); x, y, z = p.get('wings_r', p['wings'])[i]; turns[f'wing_r_0{i + 1}'] = (x, y, -z)
    for b in rig.pose.bones:
        b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = Euler([math.radians(a) for a in turns.get(b.name, (0, 0, 0))]).to_quaternion(); b.location = Vector()
    rig.pose.bones['pelvis'].location = Vector((0, 0, p['lift']))
