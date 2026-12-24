"""Poses of the Dwarf Crossbow that test the grip and the weights (T207); a starting point for his clips.

make(rig, grip, name) gives {bone: turn from rest in the world} for poses.apply() of the Dwarf
Infantry. The hands are put on the crossbow by two-bone IK, from grip.json written by join.py.
"""
import importlib.util, math, os
import bpy
from mathutils import Matrix, Vector
_s = importlib.util.spec_from_file_location('infantry_poses', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light/poses.py'))
base = importlib.util.module_from_spec(_s); _s.loader.exec_module(base)
basis, turn, apply = base.basis, base.turn, base.apply
V = Vector
STAND = {'thigh_l': turn(-6, -3), 'calf_l': turn(8), 'foot_l': turn(0), 'thigh_r': turn(4, 3), 'calf_r': turn(14), 'foot_r': turn(0), 'ball_l': turn(0), 'ball_r': turn(0)}
STEP = {'thigh_l': turn(-32), 'calf_l': turn(-8), 'foot_l': turn(-6), 'thigh_r': turn(24), 'calf_r': turn(52), 'foot_r': turn(38), 'ball_r': turn(10)}
STANCE = {'thigh_l': turn(-20, -5), 'calf_l': turn(8), 'foot_l': turn(0), 'thigh_r': turn(14, 6), 'calf_r': turn(24), 'foot_r': turn(0, 0, -25), 'ball_l': turn(0), 'ball_r': turn(0, 0, -25)}
STOOP = {'thigh_l': turn(-58, -4), 'calf_l': turn(24), 'foot_l': turn(0), 'thigh_r': turn(-44, 6), 'calf_r': turn(34), 'foot_r': turn(0), 'ball_l': turn(0), 'ball_r': turn(0)}
# trunk and legs; crossbow: hand on the stock, where its front and its top point; elbows: where they point; left: on the stock or its own direction
POSES = {
    'carry': dict(body={**STAND, 'spine_03': turn(4), 'neck_01': turn(3), 'head': turn(0)}, hold=(-.38, -.05, .655), front=(-.16, -.72, -.66), top=(.22, -.66, .72), elbow_r=(-.7, .7, -.2), left=None),
    'ready': dict(body={**STAND, 'spine_02': turn(2, 0, -8), 'spine_03': turn(6, 0, -22), 'clavicle_l': turn(6, 0, -44), 'neck_01': turn(3, 0, -8), 'head': turn(0)}, hold=(-.20, -.165, .80), front=(.50, -.84, .20), top=(0, .2, 1), elbow_r=(-.8, .5, -.3), left=-.16, elbow_l=(.8, .1, -.6)),
    'aim': dict(body={**STANCE, 'spine_02': turn(2, 0, -12), 'spine_03': turn(4, 0, -30), 'clavicle_l': turn(4, 0, -50), 'neck_01': turn(4, 0, -14), 'head': turn(6, -8, -4)}, hold=(-.165, -.275, 1.075), front=(0, -1, 0), top=(0, 0, 1), elbow_r=(-1, .3, .25), left=-.085, elbow_l=(.55, 0, -.9)),
    'reload': dict(body={**STOOP, 'spine_01': turn(22), 'spine_02': turn(34), 'spine_03': turn(44), 'neck_01': turn(36), 'head': turn(30)}, hold=(-.07, -.37, .635), front=(.06, -.25, -.97), top=(0, -.97, .25), elbow_r=(-.9, .4, .1), left=-.19, elbow_l=(.9, .2, -.2)),
    'stride': dict(body={**STEP, 'spine_02': turn(6, 0, 6), 'spine_03': turn(10, 0, 10), 'neck_01': turn(4), 'head': turn(2)}, hold=(-.385, -.07, .665), front=(-.10, -.85, -.50), top=(.15, -.5, .85), elbow_r=(-.6, .8, -.2), left=None),
}


def arm(rig, turns, side, hand, at, shoulder=None):
    """Two-bone IK: hand is the turn of the hand, at = (point of the hand at rest, where it must be, elbow); shoulder: where the arm starts, else as posed."""
    rest = lambda b: rig.data.bones[b].head_local
    up_, lo_, ha_ = ('upperarm_' + side, 'lowerarm_' + side, 'hand_' + side); held, goal, pole = map(V, at)
    A = shoulder or rig.pose.bones[up_].matrix.translation; wrist = goal - hand @ (held - rest(ha_)); a, b = (rest(lo_) - rest(up_)), (rest(ha_) - rest(lo_))
    d = wrist - A; n = min(max(d.length, abs(a.length - b.length) + .01), (a.length + b.length) * .995); miss = d.length - n; d.normalize()
    x = (a.length_squared - b.length_squared + n * n) / (2 * n); h = math.sqrt(max(a.length_squared - x * x, 0)); p = (pole - d * pole.dot(d)).normalized()
    elbow = A + d * x + p * h; u, f = elbow - A, A + d * n - elbow; hinge = u.cross(f).normalized(); s0 = V((0, 0, 1 if side == 'r' else -1))
    turns[up_] = basis(u, hinge) @ basis(a, s0).inverted(); fore = basis(f, hinge) @ basis(b, s0).inverted()
    diff = (hand @ fore.inverted()).to_quaternion(); axis = f.normalized(); tw = 2 * math.atan2(V((diff.x, diff.y, diff.z)).dot(axis), diff.w); tw = (tw + math.pi) % (2 * math.pi) - math.pi
    turns[lo_] = Matrix.Rotation(tw * .6, 3, axis) @ fore; turns[up_] = Matrix.Rotation(tw * .15, 3, u.normalized()) @ turns[up_]; turns[ha_] = hand
    return {'reach missing': round(miss, 3), 'wrist': round(math.degrees((hand @ b).angle(f))), 'twist': round(math.degrees(tw)), 'elbow': round(math.degrees(u.angle(f)))}


def make(rig, grip, name, bones):
    p = POSES[name]; turns = dict(p['body']); turns.setdefault('pelvis', turn(0))
    apply(rig, turns, bones); g = grip['crossbow']; F, T = V(p['front']).normalized(), V(p['top']); info = {}
    piece = basis(F, T) @ basis(g['front'], g['top']).inverted(); info['r'] = arm(rig, turns, 'r', piece, (g['at'], p['hold'], p['elbow_r'])); l = grip['l']
    if p['left'] is None:                                         # hangs beside the coat, palm to the body
        turns['upperarm_l'] = basis((.36, .06, -.93), (0, -1, 0)) @ basis((1, 0, 0), (0, -1, 0)).inverted()
        turns['lowerarm_l'] = turns['hand_l'] = basis((.20, -.22, -.95), (0, -1, 0)) @ basis((1, 0, 0), (0, -1, 0)).inverted()
    else:                                                         # palm under the stock, fingers up its far side
        side = F.cross(T).normalized(); up = side.cross(F).normalized(); right = side if side.x < 0 else -side
        palm = (up * math.cos(math.radians(30)) + right * math.sin(math.radians(30)))
        hand = basis(F, palm) @ basis(l['along'], (0, 0, -1)).inverted(); goal = V(p['hold']) + F * (g['fore'] + p['left']) - up * g['under'] * .25
        info['l'] = arm(rig, turns, 'l', hand, (l['at'], goal, p['elbow_l']))
    return turns, info
