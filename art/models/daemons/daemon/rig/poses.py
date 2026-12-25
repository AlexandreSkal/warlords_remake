"""Poses of the Daemon that test the grip, the wings, the lash and the weights (T309); a starting point for his clips.

make(rig, grip, name, bones) sets the pose; bones: every bone, parents first, all_bones(rig) gives them.
He never stands in the game (owner, T244): `lift` is how high the lowest foot is, in metres; `stand` is only a test.
r: where the fist is, from the shoulder in world axes; where the lash leaves it; where the fingers point; the
elbow. The two-bone IK of the Dwarf Crossbow does the rest.
wings: for each of the three bones (beat, fold) in degrees, added to the one before: beat + is up when he
flies, back when he stands; fold + brings the tips to his feet. Both wings do the same unless wings_r is given.
whip: direction of the first bone in the world, the axis it bends about and the degrees each next bone turns (one number or five).
"""
import importlib.util, math, os
import bpy
from mathutils import Matrix, Vector as V
_s = importlib.util.spec_from_file_location('crossbow_poses', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../dwarves/dwarf-crossbow/rig/poses.py'))
base = importlib.util.module_from_spec(_s); _s.loader.exec_module(base)
turn, apply, basis, arm = base.turn, base.apply, base.basis, base.arm
WINGS = {s: [f'wing_{s}_{i:02d}' for i in (1, 2, 3)] for s in 'lr'}; LASH = [f'whip_{i:02d}' for i in range(1, 7)]
def body(pelvis, chest, head, thighs, calves, feet, yaw=0):
    """Lean in degrees of each part; legs as (left, right)."""
    mid = lambda t: pelvis + (chest - pelvis) * t
    r = {'pelvis': turn(pelvis), 'spine_01': turn(mid(.3), 0, yaw * .3), 'spine_02': turn(mid(.65), 0, yaw * .6), 'spine_03': turn(chest, 0, yaw), 'neck_01': turn(chest + (head - chest) * .4, 0, yaw * .5), 'head': turn(head)}
    for i, s in enumerate('lr'): k = 1 if s == 'l' else -1; r.update({'thigh_' + s: turn(thighs[i], -4 * k), 'calf_' + s: turn(calves[i]), 'foot_' + s: turn(feet[i]), 'ball_' + s: turn(feet[i])})
    return r


POSES = {
    'stand': dict(body=body(0, 6, 0, (-6, 6), (8, 16), (0, 0)), r=((-.34, -.16, -.76), (-.10, -.96, -.25), (-.10, -.05, -.99), (-.7, .7, 0)), whip=((-.05, -.72, -.69), (1, 0, 0), (22, 10, -30, -36, -8)), wings=((10, 0), (15, 0), (10, 0)), l=((.62, -.05, -.78), (.30, -.45, -.84))),
    'glide': dict(lift=1.6, body=body(66, 58, 14, (72, 84), (88, 104), (120, 130)), r=((-.06, -.52, -.64), (0, -.80, .60), (-.05, -.60, -.80), (-.9, .4, .2)), whip=((0, -.25, -.97), (1, 0, 0), 48), wings=((22, 0), (6, 0), (-12, 0)), l=((.52, -.62, -.60), (.10, -.80, -.58))),
    'beat': dict(lift=1.6, body=body(52, 46, 8, (58, 76), (84, 108), (110, 130)), r=((-.10, -.50, -.62), (0, -.80, .60), (-.05, -.60, -.80), (-.9, .4, .2)), whip=((0, -.25, -.97), (1, 0, 0), 55), wings=((-12, 0), (-34, 0), (18, 0)), l=((.55, -.60, -.58), (.15, -.85, -.50))),
    'raise': dict(lift=1.4, body=body(24, 14, 6, (4, 34), (52, 78), (70, 100), -18), r=((-.36, .02, .66), (.45, .25, .86), (-.10, -.95, .30), (-1, -.1, -.2)), whip=((-.1, .55, .83), (1, 0, 0), -26), wings=((48, 0), (14, 0), (-10, 0)), l=((.72, -.62, -.10), (.45, -.85, .10))),
    'strike': dict(lift=1.4, body=body(58, 62, 24, (40, 70), (74, 100), (96, 124), 16), r=((.10, -.74, -.42), (.06, -.97, .15), (.06, -.23, -.97), (-.9, .3, .2)), whip=((0, -.72, -.69), (1, 0, 0), 2), wings=((-8, 0), (-28, 0), (14, 0)), l=((.70, -.10, -.70), (.60, -.55, -.55))),
    'fold': dict(body=body(10, 22, 16, (-24, 14), (24, 40), (0, 0)), r=((-.30, -.26, -.72), (-.10, -.96, -.20), (-.10, -.10, -.98), (-.7, .7, 0)), whip=((-.05, -.72, -.69), (1, 0, 0), (22, 10, -30, -36, -8)), wings=((30, 22), (10, 22), (8, 8)), l=((.60, -.25, -.76), (.25, -.65, -.72))),
}


def all_bones(rig):
    return [{'name': b.name, 'parent': b.parent.name if b.parent else None} for b in rig.data.bones]


def make(rig, grip, name, bones):
    p = POSES[name]; turns = dict(p['body']); info = {}; flap = lambda s, b, f: turn(0, f * (1 if s == 'l' else -1), b * (1 if s == 'l' else -1))
    for s in 'lr':
        t = turns['spine_03']
        for b, (beat, fold) in zip(WINGS[s], p.get('wings_r', p['wings']) if s == 'r' else p['wings']): t = t @ flap(s, beat, fold); turns[b] = t
    def lifted():
        apply(rig, turns, bones); q = rig.pose.bones['pelvis']; q.location += rig.data.bones['pelvis'].matrix_local.to_3x3().inverted() @ V((0, 0, p.get('lift', 0)))
        bpy.context.view_layer.update()
    lifted(); hold, head, point, elbow = p['r']; g = grip['r']
    info['r'] = arm(rig, turns, 'r', basis(head, point) @ basis(g['along'], g['away']).inverted(), (g['at'], rig.pose.bones['upperarm_r'].matrix.translation + V(hold), elbow))
    was = turns['hand_r'] @ V(g['along']); to, axis, deg = V(p['whip'][0]).normalized(), V(p['whip'][1]).normalized(), p['whip'][2]; deg = deg if isinstance(deg, tuple) else (deg,) * 5; t = turns['hand_r']
    for i, b in enumerate(LASH):
        t = (was.rotation_difference(to).to_matrix() if i == 0 else Matrix.Rotation(math.radians(deg[i - 1]), 3, axis)) @ t; turns[b] = t
    up, fore = p['l']; inner = (-.3, -1, .1)
    turns['upperarm_l'] = basis(up, inner) @ basis((1, 0, 0), (0, -1, 0)).inverted(); turns['lowerarm_l'] = turns['hand_l'] = basis(fore, inner) @ basis((1, 0, 0), (0, -1, 0)).inverted()
    lifted()
    return turns, info
