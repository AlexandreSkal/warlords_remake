"""Poses of the Titan that test its bones (T540); a starting point for its clips.

make(rig, name) sets the pose; metres and degrees, the group faces -Y.
turns: degrees about the bone's own X, Y, Z. litter: how much `body` moves (x, y, z), hips: the same for both pairs of bearers.
hips may differ by pair. slack: the legs hang on their hips, no foot is held.
feet: for each pair and side (forward, up, toes up in degrees) of the ankle against its place at rest; the knees follow.
fists: where the middle of the king's fist goes, his elbow's direction and the turn of the hand in the world (degrees X, Y, Z, from rest).
Places are those of a litter at rest; they ride on `body`. A fist that is not named stays with its arm.
WBC2 (art/concepts/dwarves/atdx/wbc2-details.md): the bearers walk in step, the throne level; in the attack only the king moves: he leans
forward and lifts the hammer before his face, then lowers it; in death the group bursts in dust and splinters.
"""
import math
import bpy
from mathutils import Euler, Matrix, Vector as V
from titan import ARMS, BONES, FIST, LEG, PAIR, arm_axes

REST = {n: Matrix.Translation(at) @ axes.to_4x4() for n, _, at, axes in BONES}
STAND = {(p, s): (0, 0, 0) for p in PAIR.values() for s in 'lr'}
def stride(l, r): return {(p, s): q for p in PAIR.values() for s, q in (('l', l), ('r', r))}
POSES = {
    'stand': {},
    'step': dict(hips=(0, 0, -.045), litter=(0, 0, -.045), feet=stride((.27, .01, 12), (-.27, .105, -28)), turns={'front_arm': (14, 0, 0), 'rear_arm': (14, 0, 0), 'banner': (5, 0, 0)}),
    'pass': dict(hips=(0, 0, .0), litter=(0, 0, .0), feet=stride((.0, 0, 0), (-.02, .15, -20)), turns={'front_arm': (-8, 0, 0), 'rear_arm': (-8, 0, 0), 'banner': (-4, 0, 0)}),
    'look': dict(turns={'head_fl': (5, 0, 30), 'head_fr': (-10, 0, -25), 'head_rl': (12, 0, -20), 'head_rr': (0, 0, 30), 'head': (6, 0, 14), 'spine_02': (3, 0, 5)}),
    'raise': dict(turns={'spine_01': (3, 0, 0), 'spine_02': (3, 0, -4), 'head': (-8, 0, 0), 'clavicle_r': (-24, 10, 0)}, fists={'r': ((-.27, -.24, 3.0), (-.5, -.6, -.6), (0, 25, 0))}),
    'blast': dict(turns={'spine_01': (12, 0, 0), 'spine_02': (8, 0, 6), 'head': (-12, 0, 0), 'clavicle_r': (-20, 6, 0)}, fists={'r': ((-.22, -.50, 2.76), (-.8, .2, -.7), (55, 10, 0))}),
    'fallen': dict(litter=(0, 0, -1.33), hips={'front': (0, -.30, -.66), 'rear': (0, .30, -.69)}, slack=True, turns={
        'body': (3, 0, 0), 'front': (84, 0, 0), 'rear': (-86, 0, 0), 'front_thigh_l': (-6, 0, 0), 'front_calf_l': (12, 0, 0), 'front_foot_l': (45, 0, 0), 'front_foot_r': (50, 0, 0), 'rear_thigh_r': (-14, 0, 0), 'rear_calf_r': (24, 0, 0),
        'front_arm': (34, 0, 0), 'rear_arm': (-40, 0, 0), 'head_fl': (-12, 0, 20), 'head_fr': (-12, 0, 10), 'head_rl': (-6, 0, 25), 'head_rr': (-6, 0, -20), 'spine_01': (10, 0, 0), 'spine_02': (12, 0, 5), 'head': (22, 0, 10), 'banner': (-3, 0, 0)}),
}


def legs(pair, hips, feet):
    """Two bones that only turn about X: angles so that the ankle gets where it should."""
    out = {}; h, k, a = (V(LEG[n]) for n in ('thigh', 'calf', 'foot')); u, v = k - h, a - k; ang = lambda q: math.atan2(q.x, -q.y)        # 0 straight down, + to the back
    for s in 'lr':
        ahead, up, toes = feet[(pair, s)]; to = V((a.x - ahead - hips[1], a.y + up - hips[2])) - h; d = min(to.length, (u.length + v.length) * .9995)
        bend = math.acos((u.length ** 2 + d * d - v.length ** 2) / (2 * u.length * d)); t = ang(to) - bend; knee = V((math.sin(t), -math.cos(t))) * u.length; c = ang(to.normalized() * d - knee)
        t, c, f = t - ang(u), c - ang(v), math.radians(-toes); out.update({f'{pair}_thigh_{s}': t, f'{pair}_calf_{s}': c - t, f'{pair}_foot_{s}': f - c})
    return out


def make(rig, name):
    p = POSES[name] if isinstance(name, str) else name; feet = {**STAND, **p.get('feet', {})}
    for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'; b.matrix_basis = Matrix.Rotation(0, 4, 'X') if b.name not in p.get('turns', {}) else Euler([math.radians(a) for a in p['turns'][b.name]]).to_matrix().to_4x4()
    rig.pose.bones['body'].location = V(p.get('litter', (0, 0, 0)))
    for pair in PAIR.values():
        hips = p.get('hips', (0, 0, 0)); hips = hips[pair] if isinstance(hips, dict) else hips; rig.pose.bones[pair].location = V(hips)
        for n, a in {}.items() if p.get('slack') else legs(pair, hips, feet).items(): rig.pose.bones[n].matrix_basis = Matrix.Rotation(a, 4, 'X')
    # The left fist stays on his thigh, whatever the back does
    for s, (at, elbow, turn) in {'l': (FIST['l'], (.8, .5, -.8), (0, 0, 0)), **p.get('fists', {})}.items():
        if s == 'l' and not any(k in p.get('turns', {}) for k in ('spine_01', 'spine_02', 'clavicle_l')) and 'l' not in p.get('fists', {}): continue
        reach(rig, s, V(at), V(elbow), Euler([math.radians(a) for a in turn]).to_matrix())


def reach(rig, s, fist, elbow, turn):
    B = rig.pose.bones; bpy.context.view_layer.update(); ride = B['body'].matrix @ REST['body'].inverted(); a, b, c = map(V, ARMS[s]); la, lb = (b - a).length, (c - b).length
    top = B[f'upperarm_{s}'].matrix.translation.copy(); hand = ride.to_3x3() @ turn; wrist = ride @ fist - hand @ (V(FIST[s]) - c); way = wrist - top; d = min(way.length, (la + lb) * .999)
    if way.length > la + lb: print(f'     arm {s} too short by {(way.length - la - lb) * 100:.1f} cm')
    v = way.normalized(); out = (elbow - v * elbow.dot(v)).normalized(); k = (la * la + d * d - lb * lb) / (2 * la * d); mid = top + la * (v * k + out * math.sqrt(1 - k * k)); end = top + v * d
    hinge = (mid - top).cross(end - mid)
    B[f'upperarm_{s}'].matrix = Matrix.Translation(top) @ arm_axes(top, mid, hinge).to_4x4(); bpy.context.view_layer.update()
    B[f'lowerarm_{s}'].matrix = Matrix.Translation(mid) @ arm_axes(mid, end, hinge).to_4x4(); bpy.context.view_layer.update()
    B[f'hand_{s}'].matrix = Matrix.Translation(end) @ (hand @ REST[f'hand_{s}'].to_3x3()).to_4x4(); bpy.context.view_layer.update()
