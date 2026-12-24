"""Poses of the Dwarven Smith that test the grip and the weights (T213); a starting point for his clips.

make(rig, grip, name, bones) sets the pose. The hands are put in place by the two-bone IK of the Dwarf
Crossbow, from grip.json written by join.py. For each hand: where the haft is held, where the head of
the hammer points, where the striking face looks, and the elbow.
"""
import importlib.util, os
from mathutils import Vector as V
_s = importlib.util.spec_from_file_location('crossbow_poses', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-crossbow/rig/poses.py'))
base = importlib.util.module_from_spec(_s); _s.loader.exec_module(base)
turn, apply, basis, arm = base.turn, base.apply, base.basis, base.arm
STAND, STEP, STOOP = base.STAND, base.STEP, base.STOOP
KNEEL = {'thigh_l': turn(-72, -6), 'calf_l': turn(4), 'foot_l': turn(0), 'thigh_r': turn(-8, 6), 'calf_r': turn(84), 'foot_r': turn(52), 'ball_l': turn(0), 'ball_r': turn(0)}
mirror = lambda h: tuple((-v[0], *v[1:]) for v in h)
HANG = ((-.390, -.030, .660), (-.05, -.72, -.69), (-.05, .69, -.72), (-.5, .8, 0))
POSES = {
    'stand': dict(body={**STAND, 'spine_03': turn(4), 'neck_01': turn(2), 'head': turn(0)}, r=HANG, l=mirror(HANG)),
    'raise': dict(body={**STAND, 'spine_02': turn(-4, 0, -6), 'spine_03': turn(-8, 0, -16), 'clavicle_r': turn(0, 24, -6), 'neck_01': turn(-2, 0, -6), 'head': turn(2)},
                  r=((-.31, .06, 1.42), (.10, .62, .78), (0, -.78, .62), (-.9, -.3, .2)), l=((.34, -.24, .80), (-.10, -.86, .40), (.0, -.42, -.9), (.8, .6, -.1))),
    'strike': dict(body={**STOOP, 'thigh_l': turn(-38, -4), 'calf_l': turn(14), 'thigh_r': turn(-14, 6), 'calf_r': turn(30), 'spine_01': turn(12), 'spine_02': turn(20, 0, 8), 'spine_03': turn(28, 0, 20), 'clavicle_r': turn(28, 0, 30), 'neck_01': turn(18), 'head': turn(12)},
                   r=((-.13, -.485, .725), (.08, -.96, -.10), (0, -.10, -1), (-.9, .2, .3)), l=((.40, -.12, .74), (.05, -.80, -.55), (0, .55, -.80), (.6, .8, .1))),
    'work': dict(body={**KNEEL, 'spine_01': turn(8), 'spine_02': turn(16), 'spine_03': turn(24), 'neck_01': turn(20), 'head': turn(18)},
                 r=((-.25, -.385, .675), (.35, -.90, .15), (0, .1, -1), (-.9, .4, .1)), l=((.28, -.330, .600), (-.45, -.85, -.10), (0, 0, -1), (.9, .4, .1))),
    'stride': dict(body={**STEP, 'spine_02': turn(6, 0, 6), 'spine_03': turn(10, 0, 10), 'neck_01': turn(4), 'head': turn(2)},
                   r=((-.38, -.20, .70), (0, -.92, -.35), (0, .38, -.92), (-.5, .8, 0)), l=((.40, .12, .64), (.05, -.60, -.80), (0, .80, -.60), (.5, .8, 0))),
}


def make(rig, grip, name, bones):
    p = POSES[name]; turns = dict(p['body']); turns.setdefault('pelvis', turn(0)); info = {}
    apply(rig, turns, bones)
    for q in 'rl':
        hold, head, face, elbow = p[q]; g = grip[q]
        info[q] = arm(rig, turns, q, basis(head, face) @ basis(g['along'], g['away']).inverted(), (g['at'], hold, elbow))
    apply(rig, turns, bones)
    return turns, info
