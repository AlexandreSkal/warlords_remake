"""Poses of the Dwarf Hero that test the grips and the weights (T583); a starting point for his clips.

make(rig, grip, name, bones) gives ({bone: turn from rest in the world}, info) for apply() of the Dwarf Infantry.
Each hand is put on its piece by two-bone IK (arm() of the Dwarf Crossbow), from grip.json.
"""
import importlib.util, os
from mathutils import Vector
_s = importlib.util.spec_from_file_location('crossbow_poses', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-crossbow/rig/poses.py'))
base = importlib.util.module_from_spec(_s); _s.loader.exec_module(base)
basis, turn, apply, arm = base.basis, base.turn, base.apply, base.arm
STAND = {'thigh_l': turn(-5, -4), 'calf_l': turn(8), 'foot_l': turn(0), 'thigh_r': turn(4, 4), 'calf_r': turn(12), 'foot_r': turn(0), 'ball_l': turn(0), 'ball_r': turn(0)}
STANCE = {'thigh_l': turn(-26, -6), 'calf_l': turn(10), 'foot_l': turn(0), 'thigh_r': turn(14, 8), 'calf_r': turn(26), 'foot_r': turn(0, 0, -25), 'ball_l': turn(0), 'ball_r': turn(0, 0, -25)}
STEP = {'thigh_l': turn(-30), 'calf_l': turn(-6), 'foot_l': turn(-6), 'thigh_r': turn(22), 'calf_r': turn(48), 'foot_r': turn(36), 'ball_r': turn(10)}
# trunk and legs; r is the hammer, l the standard: place of the hand, where the head of the piece points, where its front looks, elbow
# The standard stands on its spike when the hand is 0.84 m along the pole above the ground
POSES = {
    'guard': dict(body={**STAND, 'spine_03': turn(2), 'neck_01': turn(2), 'head': turn(0)}, r=((-.46, -.20, .86), (-.12, -.50, .88), (-.5, -.8, -.4), (-.5, .9, -.3)), l=((.39, -.20, .84), (0, 0, 1), (.25, -1, 0), (.3, 1, -.2)), planted=True),
    'raised': dict(body={**STAND, 'spine_03': turn(-3), 'clavicle_r': turn(0, 22), 'neck_01': turn(0), 'head': turn(-3)}, r=((-.50, -.18, 1.43), (-.42, .05, .90), (-.6, -.8, 0), (-.9, .2, -.4)), l=((.43, -.18, .835), (.10, 0, 1), (.35, -1, 0), (.3, 1, -.2)), planted=True),
    'strike': dict(body={**STANCE, 'spine_01': turn(6), 'spine_02': turn(12, 0, 8), 'spine_03': turn(20, 0, 18), 'clavicle_r': turn(8, 0, 20), 'neck_01': turn(12), 'head': turn(6)}, r=((-.20, -.47, .86), (.30, -.86, .32), (.15, -.35, -.92), (-.7, .7, -.4)), l=((.40, -.16, .835), (.04, .03, 1), (.35, -1, 0), (.3, 1, -.2)), planted=True),
    'stride': dict(body={**STEP, 'spine_02': turn(5, 0, 4), 'spine_03': turn(8, 0, 6), 'neck_01': turn(4), 'head': turn(1)}, r=((-.44, -.06, .75), (-.08, -.88, .45), (-.3, -.4, -.88), (-.3, 1, -.2)), l=((.38, -.25, .98), (.02, -.12, 1), (0, -1, 0), (.4, 1, -.2)), planted=False),
}


def make(rig, grip, name, bones):
    p = POSES[name]; turns = dict(p['body']); turns.setdefault('pelvis', turn(0)); apply(rig, turns, bones); info = {}
    for side in 'rl':
        at, head, front, elbow = p[side]; g = grip[side]
        info[side] = arm(rig, turns, side, basis(head, front) @ basis(g['along'], g['away']).inverted(), (Vector(g['at']), at, elbow))
    return turns, info
