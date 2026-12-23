"""Key the attack variants (T141): diagonal cut, backhand, leap and shield bash.

blender -b dwarf-infantry.blend --python-exit-code 1 -P make_attack_variants.py -- [--save [out.blend]]

Also called by build_assembly.py, after make_attack.py. A clip is a few key
poses of what matters in a blow: where the pelvis and feet go, how the torso
turns, where the hands are and where the axe points. Everything between is
interpolated without overshoot, solved per frame (two-bone IK for arms and
legs, feet planted) and keyed on every frame. A value left out of a key means
"as in Idle frame 1", so the first and last frames match Idle exactly.

Axes: -Y is the dwarf's front, -X its right (axe side), +Z up. Metres, degrees.
  pelvis  offset (x, y, z) from Idle
  hips    pelvis (yaw, pitch); chest: spine (yaw, pitch) added on top of hips.
          yaw + turns the right shoulder forward, pitch + leans forward
  hand_r, hand_l   wrist position from its shoulder
  haft    direction from the grip to the axe head
  edge    direction the blade faces
  pole_r, pole_l   side the elbow points to
  face    direction the shield faces
A clip's STEPS move the feet: (foot, first frame, last frame, (x, y) reached,
lift). A foot leaves the floor before it travels and is still while it stands.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_attack  # noqa: E402

SPINE = ('spine_01', 'spine_02', 'spine_03', 'spine_04', 'spine_05')
FOREARM_ROLL = 0.65     # share of the hand's roll taken by the forearm
WRIST_MAX = 60          # degrees between forearm and hand

CLIPS = {
    # Step in with the left foot; cut from high right to low left.
    'AttackDiagonal': {
        1: {},
        6: dict(pelvis=(-.03, .03, -.03), hips=(-10, -2), chest=(-14, -4), hand_r=(-.26, -.13, -.07), haft=(-.35, .0, .9),
                edge=(-.2, -1, .1), pole_r=(-.6, .5, -.6)),
        11: dict(pelvis=(-.04, .04, -.04), hips=(-18, -4), chest=(-24, -6), hand_r=(-.26, .01, .14), haft=(-.75, .55, .45),
                 edge=(-.3, -.6, .7), pole_r=(-.8, .3, -.3), hand_l=(.10, -.20, -.24)),
        14: dict(pelvis=(.02, -.09, -.06), hips=(12, 6), chest=(16, 12), hand_r=(.02, -.29, -.12), haft=(-.1, -.93, .05),
                 edge=(.75, -.1, -.65), pole_r=(-1, .0, -.1), hand_l=(.12, -.10, -.30)),
        16: dict(pelvis=(.03, -.09, -.08), hips=(20, 8), chest=(24, 14), hand_r=(.12, -.22, -.21), haft=(.65, -.65, -.35),
                 edge=(.7, .3, -.6), pole_r=(-1, -.1, .1), hand_l=(.14, -.04, -.31)),
        20: dict(pelvis=(.02, -.06, -.06), hips=(12, 5), chest=(14, 8), hand_r=(.02, -.23, -.26), haft=(.4, -.85, -.1),
                 edge=(.4, .1, -.9), pole_r=(-1, .1, .0)),
        24: dict(pelvis=(.0, -.02, -.03), hips=(4, 2), chest=(4, 3)),
        29: {},
    },
    # Coil to the left with the axe over the shield, sweep out to the right.
    'AttackBackhand': {
        1: {},
        6: dict(pelvis=(.02, .02, -.03), hips=(10, 2), chest=(16, 2), hand_r=(.06, -.26, -.10), haft=(.3, -.45, .85),
                edge=(.1, -.9, -.45), pole_r=(-.7, -.2, -.7), hand_l=(.13, .02, -.31)),
        11: dict(pelvis=(.04, .02, -.05), hips=(20, 3), chest=(26, 3), hand_r=(.16, -.24, .02), haft=(.72, -.1, .7),
                 edge=(-.2, -.95, .1), pole_r=(-.5, -.6, -.6), hand_l=(.15, .05, -.29)),
        14: dict(pelvis=(-.02, -.08, -.06), hips=(-6, 5), chest=(-8, 8), hand_r=(-.10, -.32, -.06), haft=(.25, -.95, .05),
                 edge=(-.95, -.25, -.1), pole_r=(.2, -.3, -1), hand_l=(.13, .0, -.31)),
        16: dict(pelvis=(-.03, -.08, -.06), hips=(-16, 4), chest=(-22, 6), hand_r=(-.29, -.16, -.10), haft=(-.75, -.65, -.05),
                 edge=(-.7, .7, -.1), pole_r=(.1, .2, -1), hand_l=(.11, -.06, -.31)),
        20: dict(pelvis=(-.02, -.05, -.05), hips=(-10, 3), chest=(-12, 4), hand_r=(-.26, -.12, -.20), haft=(-.4, -.9, -.05),
                 edge=(-.5, .1, -.85), pole_r=(-.2, .4, -.9)),
        24: dict(pelvis=(.0, -.02, -.03), hips=(-3, 2), chest=(-3, 2)),
        29: {},
    },
    # Crouch, hop forward with the axe overhead, slam it down on landing.
    'AttackLeap': {
        1: {},
        6: dict(pelvis=(0, .03, -.12), hips=(-4, 10), chest=(-6, 14), hand_r=(-.20, -.14, -.22), haft=(-.1, -.7, .7),
                edge=(-.1, -.7, -.7), pole_r=(-.4, .9, -.3), hand_l=(.12, .02, -.31)),
        8: dict(pelvis=(0, .0, -.03), hips=(-5, 3), chest=(-7, 2), hand_r=(-.25, -.17, .05), haft=(-.1, -.2, 1),
                edge=(0, -1, -.2), pole_r=(-.8, .4, -.5), hand_l=(.14, -.05, -.28)),
        10: dict(pelvis=(0, -.03, .07), hips=(-6, -4), chest=(-8, -10), hand_r=(-.17, -.08, .26), haft=(-.05, .3, .95),
                 edge=(0, -.95, .3), pole_r=(-.9, .0, -.4), hand_l=(.17, -.12, -.22)),
        12: dict(pelvis=(0, -.09, .07), hips=(-4, 0), chest=(-6, -6), hand_r=(-.14, -.10, .27), haft=(0, .2, 1),
                 edge=(0, -1, .1), pole_r=(-1, -.1, -.3), hand_l=(.18, -.12, -.20)),
        14: dict(pelvis=(0, -.12, -.09), hips=(6, 14), chest=(6, 18), hand_r=(.02, -.29, -.18), haft=(.05, -.95, -.1),
                 edge=(0, -.1, -1), pole_r=(-1, .1, .0), hand_l=(.15, .0, -.29)),
        16: dict(pelvis=(0, -.12, -.15), hips=(6, 18), chest=(8, 24), hand_r=(.03, -.23, -.27), haft=(.05, -.85, -.45),
                 edge=(0, .3, -1), pole_r=(-1, .1, .1), hand_l=(.15, .02, -.30)),
        20: dict(pelvis=(0, -.09, -.09), hips=(3, 10), chest=(4, 12), hand_r=(-.04, -.20, -.29), haft=(.1, -.95, -.05),
                 edge=(0, 0, -1), pole_r=(-1, .4, .05)),
        23: dict(pelvis=(0, -.05, -.05), hips=(1, 5), chest=(1, 5), pole_r=(-.8, .8, .0)),
        26: dict(pelvis=(0, -.02, -.03), hips=(0, 2), chest=(0, 2)),
        29: {},
    },
    # Load on the right leg, step in with the left and punch with the shield.
    'AttackShieldBash': {
        1: {},
        6: dict(pelvis=(-.02, .03, -.05), hips=(8, 4), chest=(12, 6), hand_l=(.10, -.12, -.24), face=(.75, -.65, .1),
                pole_l=(.8, .5, -.3), hand_r=(-.16, -.02, -.31)),
        11: dict(pelvis=(-.03, .05, -.08), hips=(16, 5), chest=(20, 8), hand_l=(.02, -.18, -.16), face=(.45, -.9, .05),
                 pole_l=(1, .3, -.2), hand_r=(-.20, .0, -.28)),
        14: dict(pelvis=(.0, -.15, -.06), hips=(-14, 8), chest=(-18, 8), hand_l=(-.15, -.29, -.05), face=(-.05, -1, .05),
                 pole_l=(1, -.3, .1), hand_r=(-.24, .06, -.24)),
        16: dict(pelvis=(.0, -.16, -.07), hips=(-18, 9), chest=(-22, 9), hand_l=(-.15, -.29, -.06), face=(-.1, -1, .05),
                 pole_l=(1, -.3, .1), hand_r=(-.24, .07, -.23)),
        20: dict(pelvis=(.01, -.08, -.05), hips=(-8, 5), chest=(-10, 5), hand_l=(.02, -.20, -.18), face=(.45, -.9, .05),
                 pole_l=(1, .1, -.1), hand_r=(-.19, .0, -.29)),
        24: dict(pelvis=(.0, -.03, -.03), hips=(-2, 2), chest=(-3, 2)),
        29: {},
    },
}

# Every foot is back at (0, 0) by the last frame.
STEPS = {
    'AttackDiagonal': [('l', 8, 13, (.01, -.13), .05), ('l', 20, 27, (0, 0), .035)],
    'AttackBackhand': [('r', 8, 13, (-.01, -.13), .05), ('r', 20, 27, (0, 0), .035)],
    'AttackLeap': [('l', 7, 14, (.02, -.12), .09), ('r', 7, 14, (-.02, -.10), .09),
                   ('l', 18, 23, (0, 0), .035), ('r', 22, 28, (0, 0), .035)],
    'AttackShieldBash': [('l', 8, 13, (.0, -.17), .05), ('l', 20, 27, (0, 0), .035)],
}


# ------------------------------------------------------------------ helpers
def pchip(xs, ys, x):
    """Monotone cubic interpolation: no overshoot past a key."""
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n       # flat ends: clips blend from and to a standing pose
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    i = next(k for k in range(n - 1) if x <= xs[k + 1])
    t = (x - xs[i]) / h[i]
    return ((2 * t ** 3 - 3 * t ** 2 + 1) * ys[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i]
            + (-2 * t ** 3 + 3 * t ** 2) * ys[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1])


def foot_at(steps, side, f):
    """Offset (x, y, lift) of a foot: lifts first, then travels, then lands."""
    at = Vector((0, 0))
    for foot, a, b, to, lift in steps:
        if foot != side or f <= a:
            continue
        to = Vector(to)
        if f >= b:
            at = to
            continue
        t = (f - a) / (b - a)
        at = at.lerp(to, t * t * (3 - 2 * t))
        return Vector((at.x, at.y, lift * math.sin(math.pi * t) ** 0.7))
    return Vector((at.x, at.y, 0))


def frame_of(main, side):
    """Right-handed basis with x along main and y towards side."""
    x = main.normalized()
    y = (side - x * side.dot(x)).normalized()
    return Matrix((x, y, x.cross(y))).transposed()


def turn(axis, deg):
    return Matrix.Rotation(math.radians(deg), 3, axis)


def about(rot, point):
    return Matrix.Translation(point) @ rot.to_4x4() @ Matrix.Translation(-point)


def roll_about(rot, axis):
    """Angle of the part of a rotation that spins about axis."""
    q = rot.to_quaternion()
    a = 2 * math.atan2(Vector((q.x, q.y, q.z)).dot(axis), q.w)
    return (a + math.pi) % (2 * math.pi) - math.pi


class Skeleton:
    """Forward kinematics on plain matrices, from the Idle pose."""

    def __init__(self, rig):
        self.bones = list(rig.data.bones)     # parents come first
        self.local = {b.name: (b.parent.matrix_local.inverted() @ b.matrix_local if b.parent else b.matrix_local.copy())
                      for b in self.bones}
        self.basis = {pb.name: pb.matrix_basis.copy() for pb in rig.pose.bones}
        self.idle = self.solve({})
        self.children = {b.name: [c.name for c in b.children_recursive] for b in self.bones}

    def solve(self, basis):
        out = {}
        for b in self.bones:
            m = self.local[b.name] @ basis.get(b.name, self.basis[b.name])
            out[b.name] = out[b.parent.name] @ m if b.parent else m
        return out

    def move(self, pose, bone, by):
        for n in [bone] + self.children[bone]:
            pose[n] = by @ pose[n]

    def to_basis(self, pose):
        return {b.name: self.local[b.name].inverted() @ (pose[b.parent.name].inverted() if b.parent else Matrix()) @ pose[b.name]
                for b in self.bones}


def limb(sk, pose, upper, lower, end, target, pole):
    """Two-bone IK: put the head of end on target, the joint towards pole."""
    a, j, e = (pose[n].translation.copy() for n in (upper, lower, end))
    l1, l2 = (j - a).length, (e - j).length
    d = target - a
    dist = min(max(d.length, abs(l1 - l2) * 1.05), (l1 + l2) * 0.995)
    d = d.normalized()
    goal = a + d * dist
    along = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    side = (pole - d * pole.dot(d)).normalized()
    j1 = a + d * along + side * math.sqrt(max(l1 * l1 - along * along, 0))
    side0 = (j - a) - (e - a).normalized() * (j - a).dot((e - a).normalized())
    sk.move(pose, upper, about(frame_of(j1 - a, side) @ frame_of(j - a, side0).inverted(), a))
    j, e = pose[lower].translation.copy(), pose[end].translation.copy()
    # The hinge plane is the same before and after, so only the swing is left.
    n = (j1 - a).cross(goal - a)
    sk.move(pose, lower, about(frame_of(goal - j, n) @ frame_of(e - j, n).inverted(), j))
    return (target - goal).length


def bend_of(sk, pose):
    fore = pose['hand_r'].translation - pose['lowerarm_r'].translation
    hand = (pose['index_01_r'].translation + pose['pinky_01_r'].translation) / 2 - pose['hand_r'].translation
    return fore, hand


# ------------------------------------------------------------------- clips
def build_clip(rig, sk, name, keys, steps, grip, shield_face):
    frames = sorted(keys)
    f0, f1 = frames[0], frames[-1]
    idle = sk.idle
    pos = lambda n: idle[n].translation.copy()
    swivel = {s: (pos(f'lowerarm_{s}') - pos(f'upperarm_{s}')) for s in 'lr'}
    axe = idle['hand_r'].to_3x3() @ grip
    rest = dict(pelvis=(0, 0, 0), hips=(0, 0), chest=(0, 0),
                hand_r=pos('hand_r') - pos('upperarm_r'), hand_l=pos('hand_l') - pos('upperarm_l'),
                haft=axe.col[2], edge=axe.col[0], pole_r=None, pole_l=None, face=idle['lowerarm_l'].to_3x3() @ shield_face)
    for s in 'lr':      # the exact elbow side of Idle
        d = (pos(f'hand_{s}') - pos(f'upperarm_{s}')).normalized()
        rest[f'pole_{s}'] = (swivel[s] - d * swivel[s].dot(d)).normalized()
    unit = ('haft', 'edge', 'pole_r', 'pole_l', 'face')

    def value(key, f):
        cols = []
        for k in frames:
            v = Vector(keys[k].get(key, rest[key]))
            cols.append(v.normalized() if key in unit else v)
        return Vector([pchip(frames, [c[i] for c in cols], f) for i in range(len(cols[0]))])

    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    make_attack._set_action(rig, act)
    prev, worst, short = {}, (0, 0), 0.0
    for f in range(f0, f1 + 1):
        pose = {n: m.copy() for n, m in idle.items()}
        X, Z = Vector((1, 0, 0)), Vector((0, 0, 1))
        hips, chest = value('hips', f), value('chest', f)
        centre = pose['pelvis'].translation.copy()
        sk.move(pose, 'pelvis', Matrix.Translation(value('pelvis', f)) @ about(turn(Z, hips[0]) @ turn(X, hips[1]), centre))
        for b in SPINE:
            at = pose[b].translation.copy()
            sk.move(pose, b, about(turn(Z, chest[0] / len(SPINE)) @ turn(X, chest[1] / len(SPINE)), at))
        # Eyes stay on the target: neck and head undo most of the torso turn.
        for b, share in (('neck_01', .45), ('head', .85)):
            back = (idle[b].to_3x3() @ pose[b].to_3x3().inverted()).to_quaternion()
            sk.move(pose, b, about(Quaternion().slerp(back, share).to_matrix(), pose[b].translation.copy()))
        # Legs: feet where the key puts them, soles flat.
        for s in 'lr':
            foot = foot_at(steps, s, f)
            target = pos(f'foot_{s}') + foot
            knee = pos(f'calf_{s}') - pos(f'thigh_{s}')
            d = (pos(f'foot_{s}') - pos(f'thigh_{s}')).normalized()
            pole = (knee - d * knee.dot(d)).normalized()
            pole = pole.lerp(Vector((0, -1, 0)), min(1, abs(value('pelvis', f)[2]) / .06 + foot.length / .06))
            short = max(short, limb(sk, pose, f'thigh_{s}', f'calf_{s}', f'foot_{s}', target, pole))
            at = pose[f'foot_{s}'].translation.copy()
            sk.move(pose, f'foot_{s}', about(idle[f'foot_{s}'].to_3x3() @ pose[f'foot_{s}'].to_3x3().inverted(), at))
        # Arms.
        for s in 'lr':
            target = pose[f'upperarm_{s}'].translation + value(f'hand_{s}', f)
            limb(sk, pose, f'upperarm_{s}', f'lowerarm_{s}', f'hand_{s}', target, value(f'pole_{s}', f))
        # Axe: aim the hand, let the forearm take part of the roll, limit the wrist.
        haft, edge = value('haft', f).normalized(), value('edge', f)
        edge = (edge - haft * edge.dot(haft)).normalized()
        want = Matrix((edge, haft.cross(edge), haft)).transposed() @ grip.inverted()
        fore, _ = bend_of(sk, pose)
        delta = want @ pose['hand_r'].to_3x3().inverted()
        roll = math.degrees(roll_about(delta, fore.normalized()))
        sk.move(pose, 'lowerarm_r', about(turn(fore.normalized(), roll * FOREARM_ROLL), pose['lowerarm_r'].translation.copy()))
        sk.move(pose, 'hand_r', about(want @ pose['hand_r'].to_3x3().inverted(), pose['hand_r'].translation.copy()))
        fore, hand = bend_of(sk, pose)
        bend = math.degrees(fore.angle(hand))
        worst = max(worst, (bend, f))
        if bend > WRIST_MAX:
            sk.move(pose, 'hand_r', about(turn(hand.cross(fore).normalized(), bend - WRIST_MAX), pose['hand_r'].translation.copy()))
        # Shield: roll the forearm until it faces the right way.
        at, tip = pose['lowerarm_l'].translation.copy(), pose['hand_l'].translation
        axis = (tip - at).normalized()
        now, goal = pose['lowerarm_l'].to_3x3() @ shield_face, value('face', f)
        now, goal = (v - axis * v.dot(axis) for v in (now, goal))
        ang = math.degrees(math.atan2(now.cross(goal).dot(axis), now.dot(goal)))
        sk.move(pose, 'lowerarm_l', about(turn(axis, ang), at))

        basis = sk.to_basis(pose) if f0 < f < f1 else sk.basis
        for pb in rig.pose.bones:
            pb.rotation_mode = 'QUATERNION'
            loc, q, scale = basis[pb.name].decompose()
            if pb.name in prev and prev[pb.name].dot(q) < 0:
                q.negate()
            prev[pb.name] = q.copy()
            pb.location, pb.rotation_quaternion, pb.scale = loc, q, scale
            moves = pb.name in ('root', 'pelvis')
            pb.keyframe_insert('rotation_quaternion', frame=f, group=pb.name)
            if moves or f == f0:
                pb.keyframe_insert('location', frame=f, group=pb.name)
            if f == f0:
                pb.keyframe_insert('scale', frame=f, group=pb.name)
    act.frame_range = (f0, f1)
    act.use_frame_range = True
    print(f'VARIANT {name}: wrist wanted {worst[0]:.0f} deg at frame {worst[1]}, legs short by {short * 1000:.0f} mm')
    return act


def build(rig, scene, clips=CLIPS):
    idle = bpy.data.actions['Idle']
    make_attack._set_action(rig, idle)
    scene.frame_set(int(round(idle.frame_range[0])))
    bpy.context.view_layer.update()
    sk = Skeleton(rig)
    # Axe axes (x edge, z haft) in the hand, and the shield face in the forearm.
    hand, fore = (rig.pose.bones[b].matrix.to_3x3() for b in ('hand_r', 'lowerarm_l'))
    grip = hand.inverted() @ bpy.data.objects['socket_hand_r_weapon'].matrix_world.to_3x3()
    face = fore.inverted() @ (bpy.data.objects['socket_lowerarm_l_shield'].matrix_world.to_3x3() @ Vector((0, -1, 0)))
    return [build_clip(rig, sk, name, keys, STEPS[name], grip, face) for name, keys in clips.items()]


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    build(bpy.data.objects['DwarfRig'], bpy.context.scene)
    if '--save' in argv:
        out = argv[argv.index('--save') + 1] if len(argv) > argv.index('--save') + 1 else bpy.data.filepath
        bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
