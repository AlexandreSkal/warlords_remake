"""Poses of the RuneLord that test the grip and the weights (T214); a starting point for his clips.

make(rig, grip, name, bones) gives ({bone: turn from rest in the world}, IK report) for poses.apply()
of the Dwarf Infantry. The hands are put on the staff by the two-bone IK of the Dwarf Crossbow.
"""
import importlib.util, math, os
from mathutils import Vector
_s = importlib.util.spec_from_file_location('crossbow_poses', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-crossbow/rig/poses.py'))
base = importlib.util.module_from_spec(_s); _s.loader.exec_module(base)
basis, turn, apply, arm = base.basis, base.turn, base.apply, base.arm
V = Vector
STANCE = {**base.STANCE, 'foot_r': turn(0, 0, -20), 'ball_r': turn(0, 0, -20)}
HIGH = {**base.STAND, 'thigh_l': turn(-78, -4), 'calf_l': turn(0), 'foot_l': turn(0)}                                # knee up: does it come through the mail?
# trunk and legs; hold: where the right hand is; up: where the head of the staff points; rune: where the rune looks; elbow_*: where elbows point
# left: place of the left hand on the staff, metres above the right one, or None: it hangs
POSES = {
    'stand': dict(body={**base.STAND, 'spine_03': turn(3), 'neck_01': turn(2), 'head': turn(0)}, hold=(-.455, -.18, .815), up=(-.03, -.02, 1), rune=(0, -1, 0), elbow_r=(-.5, .6, -.7), left=None),
    'walk': dict(body={**base.STEP, 'spine_02': turn(4, 0, 5), 'spine_03': turn(7, 0, 8), 'neck_01': turn(3), 'head': turn(2)}, hold=(-.46, -.26, .87), up=(-.05, -.16, 1), rune=(0, -1, -.1), elbow_r=(-.5, .7, -.6), left=None),
    'point': dict(body={**STANCE, 'spine_02': turn(2, 0, -12), 'spine_03': turn(6, 0, -30), 'clavicle_l': turn(6, 0, -52), 'neck_01': turn(3, 0, -14), 'head': turn(0, 0, -4)}, hold=(-.22, -.23, .85), up=(.32, -1.05, .81), rune=(-.28, -.27, -.89), elbow_r=(-.61, .67, -.14), left=.123, elbow_l=(.45, .72, -.87), palm=(-.61, .70, .12)),
    'raise': dict(body={**STANCE, 'spine_02': turn(-3), 'spine_03': turn(-7, 0, -6), 'clavicle_r': turn(0, 14, 0), 'neck_01': turn(-2), 'head': turn(-8)}, hold=(-.40, -.215, 1.25), up=(-.10, -.10, 1), rune=(0, -1, -.1), elbow_r=(-1, .1, -.6), left=None),
    'strike': dict(body={**base.STOOP, 'spine_01': turn(10), 'spine_02': turn(18), 'spine_03': turn(26), 'clavicle_l': turn(22, 0, -46), 'neck_01': turn(20), 'head': turn(14)}, hold=(-.08, -.44, .815), up=(.02, .06, 1), rune=(0, -1, .1), elbow_r=(-.9, .3, -.3), left=-.14, elbow_l=(.9, .3, -.3)),
    'knee': dict(body={**HIGH, 'spine_03': turn(3), 'neck_01': turn(2), 'head': turn(0, 0, 35)}, hold=(-.465, -.18, .85), up=(-.03, -.02, 1), rune=(0, -1, 0), elbow_r=(-.5, .6, -.7), left=None),
}


def make(rig, grip, name, bones):
    p = POSES[name]; turns = dict(p['body']); turns.setdefault('pelvis', turn(0))
    apply(rig, turns, bones); g = grip['staff']; U, R = V(p['up']).normalized(), V(p['rune']); info = {}
    piece = basis(U, R) @ basis(g['up'], g['front']).inverted(); info['r'] = arm(rig, turns, 'r', piece, (g['at'], p['hold'], p['elbow_r'])); l = grip['l']
    if p['left'] is None:                                         # hangs beside the mail, palm to the body
        turns['upperarm_l'] = basis((.46, .04, -.89), (0, -1, 0)) @ basis((1, 0, 0), (0, -1, 0)).inverted()
        turns['lowerarm_l'] = turns['hand_l'] = basis((.20, -.24, -.95), (0, -1, 0)) @ basis((1, 0, 0), (0, -1, 0)).inverted()
    else:                                                         # thumb to the head of the staff; palm: where the palm looks
        hand = basis(U, V(p.get('palm', (-1, 0, -.25)))) @ basis(l['along'], (0, 0, -1)).inverted()
        info['l'] = arm(rig, turns, 'l', hand, (l['at'], V(p['hold']) + U * p['left'], p['elbow_l']))
    return turns, info
