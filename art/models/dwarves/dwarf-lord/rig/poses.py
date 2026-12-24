"""Poses of the Dwarf Lord that test the grip and the weights (T212); a starting point for his clips.

make(rig, grip, name, bones) gives {bone: turn from rest in the world} for poses.apply() of the Dwarf
Infantry. Both hands are put on the haft by two-bone IK (arm() of the Dwarf Crossbow), from grip.json.
"""
import importlib.util, math, os
import bpy
from mathutils import Matrix, Vector
_s = importlib.util.spec_from_file_location('crossbow_poses', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-crossbow/rig/poses.py'))
base = importlib.util.module_from_spec(_s); _s.loader.exec_module(base)
basis, turn, apply, arm, V = base.basis, base.turn, base.apply, base.arm, Vector
STAND = {'thigh_l': turn(-5, -3), 'calf_l': turn(8), 'foot_l': turn(0), 'thigh_r': turn(4, 3), 'calf_r': turn(12), 'foot_r': turn(0), 'ball_l': turn(0), 'ball_r': turn(0)}
STANCE = {'thigh_l': turn(-26, -6), 'calf_l': turn(10), 'foot_l': turn(0), 'thigh_r': turn(14, 8), 'calf_r': turn(26), 'foot_r': turn(0, 0, -25), 'ball_l': turn(0), 'ball_r': turn(0, 0, -25)}
STEP = {'thigh_l': turn(-30), 'calf_l': turn(-6), 'foot_l': turn(-6), 'thigh_r': turn(22), 'calf_r': turn(48), 'foot_r': turn(36), 'ball_r': turn(10)}
# trunk and legs; hold: right hand; head: where the axe head points; edge: where one blade points;
# edge None: turned to the easiest angle for the right arm; left: distance of the left hand from the right one along the haft (minus: towards the end cap), or None
POSES = {
    'guard': dict(body={**STAND, 'spine_03': turn(2), 'neck_01': turn(2), 'head': turn(0)}, hold=(-.37, -.23, .775), head=(0, 0, 1), edge=(-.45, -1, 0), elbow_r=(-.8, .7, -.3), left=None),
    'carry': dict(body={**STAND, 'spine_02': turn(2, 0, 4), 'spine_03': turn(4, 0, 6), 'clavicle_l': turn(0, 0, -14), 'clavicle_r': turn(0, 0, 10), 'neck_01': turn(2), 'head': turn(0)}, hold=(-.20, -.29, .87), head=(-.92, -.05, .32), edge=None, elbow_r=(-.8, .4, -.5), left=-.34, elbow_l=(.8, .3, -.5)),
    'raised': dict(body={**STANCE, 'spine_01': turn(-3), 'spine_02': turn(-6, 0, -8), 'spine_03': turn(-10, 0, -16), 'clavicle_r': turn(0, 28, -10), 'clavicle_l': turn(0, -24, -28), 'neck_01': turn(0, 0, -6), 'head': turn(4)}, hold=(-.16, -.24, 1.29), head=(-.62, .58, .52), edge=None, elbow_r=(-1, -.1, -.3), left=-.25, elbow_l=(.8, -.5, -.3)),
    'strike': dict(body={**STANCE, 'spine_01': turn(6), 'spine_02': turn(12, 0, 6), 'spine_03': turn(20, 0, 10), 'clavicle_l': turn(10, 0, -24), 'clavicle_r': turn(10, 0, 24), 'neck_01': turn(12), 'head': turn(6)}, hold=(-.19, -.45, .73), head=(-.78, -.60, .10), edge=None, elbow_r=(-.9, .3, -.3), left=-.42, elbow_l=(.9, .3, -.2)),
    'stride': dict(body={**STEP, 'spine_02': turn(6, 0, 6), 'spine_03': turn(9, 0, 10), 'neck_01': turn(4), 'head': turn(2)}, hold=(-.42, -.14, .72), head=(-.10, -.86, .45), edge=None, elbow_r=(-.6, .8, -.2), left=None),
}


def around(rig, turns, side, F, own, goal, elbow):
    """The hand turned round the haft to the angle, with the elbow near its place, that bends and twists the arm least."""
    best = None
    for deg, pole in ((d, e) for d in range(0, 360, 15) for e in (V(elbow), V(elbow) + V((0, .5, .2)), V(elbow) - V((0, .5, .3)), V(elbow) - V((0, 0, .8)))):
        away = Matrix.Rotation(math.radians(deg), 3, F) @ F.orthogonal().normalized(); t = dict(turns)
        i = arm(rig, t, side, basis(F, away) @ basis(own['along'], own['away']).inverted(), (own['at'], goal, pole)); cost = i['wrist'] + .5 * abs(i['twist'])
        if best is None or cost < best[0]: best = cost, t, i
    return best[1:]


def make(rig, grip, name, bones):
    p = POSES[name]; turns = dict(p['body']); turns.setdefault('pelvis', turn(0))
    apply(rig, turns, bones); r, l = grip['r'], grip['l']; F = V(p['head']).normalized(); info = {}
    if p['edge']: info['r'] = arm(rig, turns, 'r', basis(F, p['edge']) @ basis(r['along'], r['away']).inverted(), (r['at'], p['hold'], p['elbow_r']))
    else: turns, info['r'] = around(rig, turns, 'r', F, r, p['hold'], p['elbow_r'])
    if p['left'] is None:                                         # hangs beside the mail, thumb forward
        turns['upperarm_l'] = basis((.46, .04, -.89), (0, -1, 0)) @ basis((1, 0, 0), (0, -1, 0)).inverted()
        turns['lowerarm_l'] = turns['hand_l'] = basis((.22, -.24, -.95), (0, -1, 0)) @ basis((1, 0, 0), (0, -1, 0)).inverted()
    else: turns, info['l'] = around(rig, turns, 'l', F, l, V(p['hold']) + F * p['left'], p['elbow_l'])
    return turns, info
