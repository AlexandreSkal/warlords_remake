"""Poses of the Minotaur that test the grip, the chain and the weights (T308); a starting point for his clips.

make(rig, grip, name, bones) sets the pose; bones: every bone, parents first, all_bones(rig) gives them.
The right hand goes to its place by the two-bone IK of the Dwarf Crossbow: where the grip is held, where the
chain leaves it, where the fingers point, and the elbow. chain: the direction of the first link and of the
ball; the links between turn evenly from one to the other. The left arm hangs, or goes where arm_l says.
The flail is 92 cm from the cap to the lowest stud: he must hold the grip level at 1.0 m or higher, or
the ball goes into the floor.
"""
import importlib.util, os
from mathutils import Vector as V
_s = importlib.util.spec_from_file_location('crossbow_poses', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../dwarves/dwarf-crossbow/rig/poses.py'))
base = importlib.util.module_from_spec(_s); _s.loader.exec_module(base)
turn, apply, basis, arm = base.turn, base.apply, base.basis, base.arm
CHAIN = [f'chain_{i:02d}' for i in range(1, 7)]
STAND = {'thigh_l': turn(-6, -2), 'calf_l': turn(8), 'foot_l': turn(0), 'thigh_r': turn(4, 2), 'calf_r': turn(14), 'foot_r': turn(0), 'ball_l': turn(0), 'ball_r': turn(0)}
STEP = {'thigh_l': turn(-28), 'calf_l': turn(-6), 'foot_l': turn(-6), 'thigh_r': turn(20), 'calf_r': turn(46), 'foot_r': turn(34), 'ball_r': turn(10)}
WIDE = {'thigh_l': turn(-24, -5), 'calf_l': turn(10), 'foot_l': turn(0), 'thigh_r': turn(16, 6), 'calf_r': turn(26), 'foot_r': turn(0, 0, -20), 'ball_l': turn(0), 'ball_r': turn(0, 0, -20)}
DOWN = (0, 0, -1)
POSES = {
    'stand': dict(body={**STAND, 'spine_03': turn(3), 'neck_01': turn(2), 'head': turn(0)}, r=((-.66, -.17, 1.12), (-.12, -.97, .10), (.10, -.15, -.98), (-.6, .8, 0)), chain=(DOWN, DOWN)),
    'walk': dict(body={**STEP, 'spine_02': turn(6, 0, 5), 'spine_03': turn(12, 0, 9), 'neck_01': turn(6), 'head': turn(2)}, r=((-.70, -.10, 1.16), (-.30, -.94, .10), (.05, -.10, -.99), (-.6, .8, 0)), chain=((-.05, .10, -1), (-.10, .50, -.86)), swing=.22),
    'raise': dict(body={**WIDE, 'spine_02': turn(-4, 0, -6), 'spine_03': turn(-8, 0, -16), 'clavicle_r': turn(0, 20, -6), 'neck_01': turn(-1, 0, -6), 'head': turn(2)}, r=((-.60, .06, 2.05), (-.10, .10, .99), (.10, -.98, .10), (-.9, -.2, -.1)), chain=((-.12, .80, .58), (-.10, .75, -.65)), swing=-.25),
    'strike': dict(body={**WIDE, 'spine_01': turn(8), 'spine_02': turn(16, 0, 6), 'spine_03': turn(24, 0, 16), 'clavicle_r': turn(12, 0, 20), 'neck_01': turn(14), 'head': turn(8)}, r=((-.30, -.70, 1.20), (.08, -.93, .30), (.05, -.35, -.93), (-.9, .3, .2)), chain=((.05, -.95, -.30), (.05, -.85, -.52)), swing=.25),
    'sweep': dict(body={**WIDE, 'spine_01': turn(4, 0, -6), 'spine_02': turn(8, 0, -14), 'spine_03': turn(10, 0, -26), 'clavicle_r': turn(0, 4, -8), 'neck_01': turn(6, 0, -12), 'head': turn(4, 0, -4)}, r=((-.88, .02, 1.36), (-.72, -.68, .05), (-.45, .45, -.75), (-.3, .9, -.4)), chain=((-.93, -.30, -.10), (-.95, .20, -.22)), arm_l=((.70, -.45, -.55), (.20, -.95, .10))),
}


def all_bones(rig):
    return [{'name': b.name, 'parent': b.parent.name if b.parent else None} for b in rig.data.bones]


def make(rig, grip, name, bones):
    p = POSES[name]; turns = dict(p['body']); turns.setdefault('pelvis', turn(0)); info = {}
    apply(rig, turns, bones)
    hold, head, point, elbow = p['r']; g = grip['r']; info['r'] = arm(rig, turns, 'r', basis(head, point) @ basis(g['along'], g['away']).inverted(), (g['at'], hold, elbow))
    first, last = V(p['chain'][0]).normalized(), V(p['chain'][1]).normalized(); hand = turns['hand_r']; was = hand @ V(g['along'])
    for i, b in enumerate(CHAIN):                                 # each link turns the shortest way from the one before
        to = first.slerp(last, i / 5); hand = was.rotation_difference(to).to_matrix() @ hand; was = to; turns[b] = hand
    b = p.get('swing', 0); up, fore = p.get('arm_l', ((.46, .04 + b, -.88), (.24, -.24 + b, -.94)))
    side = (0, -1, 0) if 'arm_l' not in p else (0, -.5, .8)
    turns['upperarm_l'] = basis(up, side) @ basis((1, 0, 0), (0, -1, 0)).inverted(); turns['lowerarm_l'] = turns['hand_l'] = basis(fore, side) @ basis((1, 0, 0), (0, -1, 0)).inverted()
    apply(rig, turns, bones)
    return turns, info
