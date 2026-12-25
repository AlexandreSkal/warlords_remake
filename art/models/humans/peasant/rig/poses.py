"""Poses of the Human Peasant that test the grip and the weights (T303); a starting point for his clips.

make(rig, grip, name, bones) sets the pose. The right hand is put in place by the two-bone IK of the
Dwarf Crossbow, from grip.json: where the handle is held, where the head of the hammer is, where
its point looks, and the elbow. The left hand hangs, or goes to a place with the palm turned.
"""
import importlib.util, os
from mathutils import Vector as V
_s = importlib.util.spec_from_file_location('crossbow_poses', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../dwarves/dwarf-crossbow/rig/poses.py'))
base = importlib.util.module_from_spec(_s); _s.loader.exec_module(base)
turn, apply, basis, arm = base.turn, base.apply, base.basis, base.arm
STAND, STEP = base.STAND, base.STEP
WIDE = {'thigh_l': turn(-26, -6), 'calf_l': turn(10), 'foot_l': turn(0), 'thigh_r': turn(16, 7), 'calf_r': turn(26), 'foot_r': turn(0, 0, -20), 'ball_l': turn(0), 'ball_r': turn(0, 0, -20)}
KNEEL = {'thigh_l': turn(-78, -8), 'calf_l': turn(4), 'foot_l': turn(0), 'thigh_r': turn(-6, 6), 'calf_r': turn(84), 'foot_r': turn(52), 'ball_l': turn(0), 'ball_r': turn(0)}
HANG = ((-.330, -.030, .800), (-.12, -.80, -.55), (-.05, -.55, -.80), (-.6, .8, 0))
POSES = {
    'stand': dict(body={**STAND, 'spine_03': turn(3), 'neck_01': turn(2), 'head': turn(0)}, r=HANG),
    'walk': dict(body={**STEP, 'spine_02': turn(4, 0, 5), 'spine_03': turn(8, 0, 9), 'neck_01': turn(4), 'head': turn(2)}, r=((-.33, -.17, .84), (-.10, -.95, -.20), (-.05, -.20, -.95), (-.6, .8, -.1)), swing=.30),
    'raise': dict(body={**WIDE, 'spine_02': turn(-4, 0, -6), 'spine_03': turn(-8, 0, -16), 'clavicle_r': turn(0, 22, -6), 'neck_01': turn(-1, 0, -6), 'head': turn(2)}, r=((-.30, .05, 1.70), (.05, .55, .83), (0, -.83, .55), (-.9, -.3, .2)), swing=-.35),
    'strike': dict(body={**WIDE, 'spine_01': turn(8), 'spine_02': turn(16, 0, 6), 'spine_03': turn(24, 0, 16), 'clavicle_r': turn(14, 0, 22), 'neck_01': turn(16), 'head': turn(10)}, r=((-.17, -.53, .96), (.06, -.98, -.10), (0, -.10, -1), (-.9, .3, .2)), swing=.35),
    'build': dict(body={**KNEEL, 'spine_01': turn(8), 'spine_02': turn(14), 'spine_03': turn(20), 'neck_01': turn(18), 'head': turn(14)}, r=((-.26, -.44, .82), (.25, -.90, .30), (0, -.30, -.95), (-.9, .4, .1)), l=((.17, -.43, .68), (-.95, -.25, .1), (.1, -.55, -.85), (.9, .4, .1))),
}


def make(rig, grip, name, bones):
    p = POSES[name]; turns = dict(p['body']); turns.setdefault('pelvis', turn(0)); info = {}
    apply(rig, turns, bones)
    for q in 'rl':
        if q in p:                                                # l: along is the line across the palm, away where the fingers point
            hold, head, point, elbow = p[q]; g = grip[q]; info[q] = arm(rig, turns, q, basis(head, point) @ basis(g['along'], g['away']).inverted(), (g['at'], hold, elbow))
    if 'l' not in p:                                              # hangs beside the tunic, thumb forward; swing: how far back it is
        b = p.get('swing', 0)
        turns['upperarm_l'] = basis((.30, .05 + b, -.94), (0, -1, 0)) @ basis((1, 0, 0), (0, -1, 0)).inverted()
        turns['lowerarm_l'] = turns['hand_l'] = basis((.14, -.22 + b, -.95), (0, -1, 0)) @ basis((1, 0, 0), (0, -1, 0)).inverted()
    apply(rig, turns, bones)
    return turns, info
