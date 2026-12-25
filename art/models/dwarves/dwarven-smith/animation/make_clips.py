"""Key the clips of the Dwarven Smith after the WBC2 unit ADBX (T217).

blender -b --python-exit-code 1 -P make_clips.py -- <dir with dwarven-smith.blend and grip.json of rig/body> <out dir>
Walk and Jog take body, legs and the swing of the arms from motion capture; the other
clips are tables of key poses, numbered in frames. Everything between is interpolated
and arms and legs are solved with IK on every frame.

Space: (forward, left, up) in metres, unit in place at the origin. Degrees:
  pelvis    offset from rest; hips, chest: (yaw, pitch, roll); yaw + turns to the
            left (right shoulder forward), pitch + leans forward; chest adds to hips
  head      (yaw, pitch, roll) in the world
  foot_*    ankle position and pitch (+ = toes down)
  r_*, l_*  one hammer each, as (forward, outward, up), so both sides read the same:
            at = the hand on the haft for a body standing at rest (it moves with the
            chest, except in a clip with `world`), to = where the head of the hammer
            points, face = where its striking face looks, elbow = where the elbow points
  shoulders left forward, right forward, left up, right up
"""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../../../../pipeline/tools'), os.path.join(HERE, '../../dwarf-infantry/light')]
from captured import Mocap, curve, plant
from humanoid_rig import BONES
from poses import basis

FPS, FOOT_OUT, ANKLE, LEG = 24, 7, .105, .527                                     # LEG: hip to ankle, straight
BALL, DROP = .137, .073                                                          # from the ankle to the ball of the foot: ahead, down


def hands(at, to, face, elbow, *left):
    """Both hammers of a key; the left as the right unless given."""
    a = (at, to, face, elbow); b = left or a; return {s + k: v for s, h in (('r_', a), ('l_', b)) for k, v in zip(('at', 'to', 'face', 'elbow'), h)}


def heel(forward, left, pitch):
    """Ankle of a planted foot whose heel lifts: the ball of the foot stays where it is."""
    a = math.radians(pitch); return forward + BALL - (BALL * math.cos(a) - DROP * math.sin(a)), left, ANKLE - DROP + BALL * math.sin(a) + DROP * math.cos(a), pitch


HANG = ((.030, .395, .655), (.72, .04, -.69), (-.69, .05, -.72), (-.8, .5, 0))
REST = dict(pelvis=(0, 0, -.012), hips=(0, 0, 0), chest=(0, 4, 0), head=(0, 2, 0), foot_l=(.015, .180, ANKLE, 0), foot_r=(-.055, -.180, ANKLE, 0), shoulders=(0, 0, 0, 0), **hands(*HANG))

# The motion of the Dwarf Infantry and the Dwarf Crossbow (same build, same balance speed), with the head level (T196)
WALK = Mocap(LEG, 'heavyset-walk', 'swing-shoulders-walk', mix=.4, frames=24, reach=1.12, sway=1.5, lift=1.7, head=4)
JOG = Mocap(LEG, 'angry-run', 'swing-shoulders-run', mix=.5, frames=15, reach=1.095, sway=1.3, lift=1.1, head=6)
# The Sprint of the Dwarf Runner with a stride for his own speed in the match (T324)
SPRINT = Mocap(LEG, 'long-run', frames=20, reach=.80, roll=1.24, bob=.7, start=3, head=6)
CARRY = hands((.075, .405, .690), (.92, .02, -.38), (-.38, .02, -.92), (-.8, .6, 0))
RUN = hands((.140, .400, .745), (.93, .05, .36), (.36, .02, -.93), (-.8, .6, -.1))

BACK = ((-.060, .270, 1.535), (-.80, -.10, .58), (.58, 0, .80), (.50, .9, .10))                              # over the shoulder
HIT = ((.420, .110, .760), (.92, -.08, -.38), (-.38, 0, -.92), (-.2, .9, .3))
LOW = dict(foot_l=(.215, .180, ANKLE, 0), shoulders=(0, 26, 0, 0))
STRUCK = dict(pelvis=(.110, .010, -.135), hips=(14, 16, 0), chest=(20, 32, 0), head=(4, 26, 0), foot_r=heel(-.055, -.180, 26), **LOW)
BEHIND = ((-.150, .400, .780), (.35, .25, -.90), (-.90, .1, -.35), (-.9, .4, .1))
EYE = dict(chest=(4, 4, 0), head=(-10, 14, -4), l_at=(.02, .400, .660))
FACE = dict(pelvis=(.24, 0, -.500), hips=(4, 90, 0), chest=(2, 4, 0), head=(-14, 76, 0), foot_l=(-.46, .17, .105, 134), foot_r=(-.45, -.18, .105, 134), shoulders=(0, 0, 10, 10),
            **hands((.98, .42, .06), (.55, -.83, 0), (.83, .55, 0), (-.2, 1, .35), (.86, .52, .06), (.75, -.66, 0), (.66, .75, 0), (-.2, 1, .35)))
CLIPS = {
    # Sheet w: a heavy walk, the arms swing wide with the hammers.
    'Walk': dict(loop=True, source='w', mocap=WALK, swing=.85, grip=.5, keys={1: CARRY, WALK.frames + 1: CARRY}),
    # The second way to move, at his balance speed (T189)
    'Jog': dict(loop=True, source='own', mocap=JOG, swing=.55, grip=.25, keys={1: RUN, JOG.frames + 1: RUN}),
    # The faster way to move, at the speed the match gives him (T324)
    'Sprint': dict(loop=True, source='own', mocap=SPRINT, swing=.55, grip=.18, keys={1: RUN, SPRINT.frames + 1: RUN}),
    # Standing: WBC2 holds one frame; ours breathes.
    'Idle': dict(loop=True, source='', keys={
        1: {}, 29: dict(pelvis=(0, .005, -.018), chest=(0, 6, 0), head=(0, 1, 0), shoulders=(0, 0, 1.5, 1.5), **hands((.034, .400, .650), *HANG[1:])), 57: {}}),
    # Sheet f: up over the head while he leans back, holds, steps in and brings it down in front of him with a bent back, comes up slowly. The left hammer is the counterweight.
    'Attack': dict(loop=False, source='f', hit=16, keys={
        1: {},
        4: dict(pelvis=(-.015, 0, -.030), hips=(-6, 0, 0), chest=(-8, 2, 0), head=(-3, 2, 0), shoulders=(0, 0, 0, 6), **hands((.20, .390, .860), (.55, .10, .83), (.83, 0, -.55), (-.5, .9, -.1), (.10, .400, .690), *HANG[1:])),
        8: dict(pelvis=(-.045, -.010, -.035), hips=(-12, -5, 0), chest=(-18, -7, 0), head=(-4, 0, 0), foot_l=(.05, .180, .130, -5), shoulders=(14, -4, 0, 24), **hands((.08, .305, 1.440), (-.35, 0, .94), (.94, 0, .35), (.5, .9, .1), (.250, .330, .800), (.90, 0, .20), (.20, 0, -.98), (-.4, .9, -.2))),
        11: dict(pelvis=(-.030, -.010, -.040), hips=(-14, -6, 0), chest=(-22, -10, 0), head=(-4, 1, 0), foot_l=(.14, .180, .165, -8), shoulders=(18, -6, 0, 28), **hands(*BACK, (.300, .300, .850), (.90, -.10, .40), (.40, 0, -.90), (-.3, .9, -.3))),
        13: dict(pelvis=(.045, 0, -.065), hips=(0, 2, 0), chest=(-2, 4, 0), head=(0, 10, 0), foot_l=(.215, .180, ANKLE, 0), foot_r=heel(-.055, -.180, 12), shoulders=(8, 8, 0, 24), **hands((.220, .240, 1.400), (.20, -.05, .97), (.97, 0, -.20), (.1, .95, .2), (.140, .400, .760), (.80, 0, -.40), (-.40, 0, -.80), (-.7, .7, 0))),
        16: {**STRUCK, **hands(*HIT, *BEHIND)},
        18: {**STRUCK, 'pelvis': (.113, .010, -.143), 'chest': (21, 34, 0), **hands((.415, .110, .745), (.91, -.08, -.42), (-.42, 0, -.91), (-.2, .9, .3), *BEHIND)},
        20: {**STRUCK, 'chest': (19, 31, 0), **hands((.420, .120, .765), (.94, -.08, -.32), (-.32, 0, -.94), (-.2, .9, .3), *BEHIND)},
        25: dict(pelvis=(.085, .005, -.080), hips=(8, 7, 0), chest=(10, 15, 0), head=(2, 12, 0), foot_r=heel(-.055, -.180, 12), foot_l=(.215, .180, ANKLE, 0), shoulders=(0, 12, 0, 0), **hands((.340, .250, .780), (.95, 0, .10), (.10, 0, -.95), (-.5, .9, 0), (-.05, .400, .690), (.60, .1, -.80), (-.80, 0, -.60), (-.8, .5, 0))),
        30: dict(pelvis=(.040, 0, -.045), hips=(3, 3, 0), chest=(4, 9, 0), head=(0, 6, 0), foot_l=(.12, .180, .135, -4), shoulders=(0, 4, 0, 0), **hands((.180, .350, .710), (.92, .03, -.30), (-.30, 0, -.92), (-.7, .7, 0), (.01, .397, .660), *HANG[1:])),
        36: {}}),
    # Sheet a: now and then he lifts his work to his face and looks it over. In WBC2 that is a building plan; here his hammer.
    'IdleInspect': dict(loop=False, source='a', keys={
        1: {},
        8: dict(chest=(3, 4, 0), head=(-6, 10, 0), shoulders=(0, 6, 0, 0), r_at=(.250, .340, .800), r_to=(.80, -.10, .45), r_face=(.45, 0, -.80), r_elbow=(-.6, .8, -.3)),
        15: dict(**EYE, shoulders=(0, 12, 0, 4), r_at=(.355, .150, .960), r_to=(.12, -.18, .97), r_face=(1, .25, -.08), r_elbow=(-.2, .8, -.7)),
        24: dict(**EYE, shoulders=(0, 12, 0, 4), r_at=(.350, .145, .970), r_to=(.08, -.14, .97), r_face=(.80, .70, 0), r_elbow=(-.2, .8, -.7)),
        34: {**EYE, 'head': (-12, 12, 6), 'shoulders': (0, 12, 0, 4), 'r_at': (.350, .160, .965), 'r_to': (.14, -.10, .97), 'r_face': (.85, -.60, -.15), 'r_elbow': (-.2, .9, -.6)},
        43: dict(**EYE, shoulders=(0, 12, 0, 4), r_at=(.355, .150, .960), r_to=(.12, -.16, .97), r_face=(1, .10, -.08), r_elbow=(-.2, .8, -.7)),
        50: dict(chest=(2, 4, 0), head=(-4, 9, 0), shoulders=(0, 6, 0, 0), r_at=(.260, .330, .800), r_to=(.85, -.10, .35), r_face=(.35, 0, -.85), r_elbow=(-.6, .8, -.3)),
        60: {}}),
    # Sheet d: struck, an arm flies up, he drops on his knees, leans back, falls on his face with the arms ahead. In WBC2 the hammer flies off; here both stay in his hands and end flat on the ground.
    'Death': dict(loop=False, source='d', settle=27, world=True, keys={
        1: {},
        5: dict(pelvis=(-.03, 0, -.035), hips=(6, -6, 0), chest=(6, -8, 0), head=(4, -12, 4), **hands((.22, .42, .90), (.80, .20, .45), (.45, 0, -.80), (-.4, .9, -.2), (.16, .42, .80), (.90, .25, .10), (.10, 0, -.95), (-.5, .9, 0))),
        9: dict(pelvis=(.02, 0, -.080), hips=(4, -8, 0), chest=(4, -12, 0), head=(2, -20, 0), foot_l=(.015, .180, .110, 4), foot_r=heel(-.055, -.180, 12), shoulders=(0, 0, 8, 18), **hands((.20, .40, 1.28), (.30, .25, .90), (.90, 0, -.30), (.1, 1, 0), (.26, .42, .95), (.70, .30, .60), (.60, 0, -.75), (-.2, 1, -.2))),
        14: dict(pelvis=(.09, 0, -.225), hips=(2, -2, 0), chest=(2, -12, 0), head=(0, -18, 0), foot_l=(-.10, .165, .165, 62), foot_r=(-.14, -.165, .165, 66), shoulders=(0, 0, 8, 20), **hands((.28, .38, 1.17), (.40, .22, .88), (.88, 0, -.40), (.1, 1, 0), (.36, .42, .82), (.80, .30, .45), (.45, 0, -.85), (-.2, 1, -.2))),
        18: dict(pelvis=(.12, 0, -.315), hips=(2, 2, 0), chest=(2, -6, 0), head=(0, -6, 0), foot_l=(-.23, .165, .13, 122), foot_r=(-.24, -.165, .13, 122), shoulders=(0, 0, 6, 16), **hands((.40, .39, .98), (.70, .22, .65), (.65, 0, -.75), (0, 1, 0), (.42, .43, .68), (.88, .30, .25), (.25, 0, -.95), (-.2, 1, -.1))),
        23: dict(pelvis=(.19, 0, -.400), hips=(3, 50, 0), chest=(2, 6, 0), head=(-5, 38, 0), foot_l=(-.30, .168, .115, 138), foot_r=(-.31, -.170, .115, 138), shoulders=(0, 0, 8, 10), **hands((.80, .42, .46), (.62, -.35, .70), (.72, .30, -.55), (-.2, 1, .1), (.72, .46, .38), (.74, -.30, .55), (.60, .35, -.65), (-.2, 1, .1))),
        28: FACE, 30: {**FACE, 'pelvis': (.24, 0, -.485), 'head': (-14, 71, 0)}, 33: FACE, 44: FACE}),
}
W = lambda f, l, u: Vector((l, -f, u))                                           # (forward, left, up) to Blender
SIDES = (('_l', 1), ('_r', -1))
MIDDLE = ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head')


def turn(yaw, pitch, roll=0):
    return Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(pitch), 3, 'X') @ Matrix.Rotation(math.radians(roll), 3, 'Y')


def path(keys, xs, value):
    """Turns along the keys, as four curves without sign jumps."""
    q = [value(keys[x]).to_quaternion() for x in xs]
    for a, b in zip(q, q[1:]):
        if a.dot(b) < 0: b.negate()
    return lambda f: Quaternion([curve(xs, [k[i] for k in q], f) for i in range(4)]).normalized().to_matrix()


def main():
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); grip = json.load(open(os.path.join(src, 'grip.json')))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'dwarven-smith.blend')); rig = bpy.data.objects['Armature']; mesh = bpy.data.objects['DwarvenSmith']; sc = bpy.context.scene; sc.render.fps = FPS
    rig.animation_data_clear()
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    rest = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}; H = {b.name: b.head_local.copy() for b in rig.data.bones}; par = {b['name']: b['parent'] for b in BONES}
    names = {g.index: g.name for g in mesh.vertex_groups}; part = np.array([d.value for d in mesh.data.attributes['part'].data])      # 0 body, 1 cap, 2 tongs, 3 right and 4 left hammer
    share = lambda v, *k: sum(g.weight for g in v.groups if names[g.group].startswith(k))
    apron = np.array([d.value for d in mesh.data.attributes['cloth'].data]) == 3                                                # it folds under him: may sink when he lies on it
    trunk = np.array([part[v.index] < 2 and not apron[v.index] and share(v, 'clavicle', 'upperarm', 'lowerarm', 'hand', 'calf', 'foot', 'ball') < .4 for v in mesh.data.vertices])
    knees = np.array([part[v.index] == 0 and not apron[v.index] and share(v, 'thigh', 'calf') > .5 for v in mesh.data.vertices])
    sole = {s: np.array([share(v, 'foot' + s, 'ball' + s) > .5 for v in mesh.data.vertices]) for s, _ in SIDES}; tool = {'_r': part == 3, '_l': part == 4}; info = {}
    for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'

    def body():
        m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); return co.reshape(-1, 3)

    def legs(R, P, s, ank, pole):
        """Two-bone IK from the hip to the ankle, the knee towards pole."""
        a = P['thigh' + s]; la, lb = ((H[y + s] - H[x + s]).length for x, y in (('thigh', 'calf'), ('calf', 'foot')))
        v = ank - a; n = min(v.length, (la + lb) * .9985); v.normalize(); q = (pole - v * pole.dot(v)).normalized()
        c = (la * la + n * n - lb * lb) / (2 * la * n); k = a + v * la * c + q * la * math.sqrt(max(1 - c * c, 0)); e = a + v * n; hinge = q.cross(v)
        for b, ch, d in (('thigh', 'calf', k - a), ('calf', 'foot', e - k)):
            r = (H[ch + s] - H[b + s]).normalized(); R[b + s] = basis(d, hinge) @ basis(r, W(1, 0, 0).cross(r)).transposed()

    def arm(R, P, s, o, hand, hold, pole):
        """Two-bone IK from the shoulder to the wrist of a hand that holds the haft at hold. Gives what it cannot reach (m) and the bend of the wrist."""
        A = P['upperarm' + s]; wrist = hold - hand @ (Vector(grip[s[1]]['at']) - H['hand' + s]); a, b = H['lowerarm' + s] - H['upperarm' + s], H['hand' + s] - H['lowerarm' + s]
        d = wrist - A; n = min(max(d.length, .12), (a.length + b.length) * .995); miss = d.length - n; d.normalize(); q = (pole - d * pole.dot(d)).normalized()
        x = (a.length_squared - b.length_squared + n * n) / (2 * n); k = d * x + q * math.sqrt(max(a.length_squared - x * x, 0)); f = d * n - k; hinge = k.cross(f).normalized(); s0 = Vector((0, 0, -o))
        up = basis(k, hinge) @ basis(a, s0).inverted(); fore = basis(f, hinge) @ basis(b, s0).inverted()
        diff = (hand @ fore.inverted()).to_quaternion(); axis = f.normalized(); tw = 2 * math.atan2(Vector((diff.x, diff.y, diff.z)).dot(axis), diff.w); tw = (tw + math.pi) % (2 * math.pi) - math.pi
        R['lowerarm' + s] = Matrix.Rotation(tw * .6, 3, axis) @ fore; R['upperarm' + s] = Matrix.Rotation(tw * .15, 3, k.normalized()) @ up; R['hand' + s] = hand
        return abs(miss), math.degrees((hand @ b).angle(f)), abs(math.degrees(tw))

    for name, clip in CLIPS.items():
        keys = {k: {**REST, **v} for k, v in clip['keys'].items()}; xs = sorted(keys); last = xs[-1]; source, soles, lifts, raised, prev, worst = clip.get('mocap'), {}, {}, {}, {}, {}
        act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act
        side = lambda v, o: Vector((v[1] * o, -v[0], v[2]))                      # (forward, outward, up) to Blender
        aimed = {s: path(keys, xs, lambda k, s=s, o=o: basis(side(k[s[1] + '_to'], o), side(k[s[1] + '_face'], o))) for s, o in SIDES}
        held = {s: basis(grip[s[1]]['along'], grip[s[1]]['away']).inverted() for s, _ in SIDES}

        def wrist(m, s):                                                         # captured wrist, seen from the shoulder
            return m['upperarm' + s] @ (H['lowerarm' + s] - H['upperarm' + s]) + m['lowerarm' + s] @ (H['hand' + s] - H['lowerarm' + s])
        middle = {s: sum((wrist(source(f)[0], s) for f in range(1, last)), Vector()) / (last - 1) for s, _ in SIDES} if source else None

        def solve(f, lift=0, up={}):
            k = {c: [curve(xs, [keys[x][c][i] for x in xs], f) for i in range(len(REST[c]))] for c in REST}; m, move = source(f) if source else ({}, {})
            R, P = {'root': Matrix.Identity(3)}, {}; put = lambda b: P.__setitem__(b, P[par[b]] + R[par[b]] @ (H[b] - H[par[b]]))
            P['pelvis'] = H['pelvis'] + (move['pelvis'] if m else W(*k['pelvis'])) + Vector((0, 0, lift)); R['pelvis'] = turn(*k['hips'])
            for i, b in enumerate(MIDDLE[1:4]): R[b] = turn(*(h + c * (i + 1) / 3 for h, c in zip(k['hips'], k['chest'])))
            R['head'] = turn(*k['head']); R['neck_01'] = R['spine_03'].to_quaternion().slerp(R['head'].to_quaternion(), .5).to_matrix()
            if m: R.update({b: m[b].to_matrix() for b in MIDDLE})
            for b in MIDDLE[1:]: put(b)
            y = R['spine_03'] @ W(1, 0, 0); yaw = math.atan2(y.x, -y.y); chest = P['spine_03'] - H['spine_03']
            if clip.get('world'): t = min((f - 1) / 7, 1); chest = chest * (1 - t * t * (3 - 2 * t))
            for (s, o), ahead, high in zip(SIDES, k['shoulders'][:2], k['shoulders'][2:]):
                R['clavicle' + s] = m['clavicle' + s].to_matrix() if m else R['spine_03'] @ Matrix.Rotation(math.radians(-o * ahead), 3, 'Z') @ Matrix.Rotation(math.radians(-o * high), 3, 'Y')
                put('clavicle' + s); put('upperarm' + s); put('thigh' + s); w = math.radians(FOOT_OUT * o); fa, fl, fu, fp = k['foot' + s]
                if m:
                    legs(R, P, s, H['foot' + s] + move['foot' + s] + Vector((0, 0, soles.get((f, s), 0))), m['thigh' + s] @ W(1, 0, 0))
                    for b in ('foot' + s, 'ball' + s): R[b] = m[b].to_matrix()
                else:
                    bend = max(min(fp, 60), 0) * min(max((132 - fp) / 34, 0), 1) * min(max((.28 - fu) / .04, 0), 1)       # toes stay flat while the heel is up
                    if fp > 45: a, t = math.radians(fp), math.radians(fp - bend); fu = max(fu, BALL * math.sin(a) + DROP * math.cos(a) + .075 * math.sin(t) + .032 * max(math.cos(t), 0))        # never in the ground
                    pole = Matrix.Rotation(math.radians(k['hips'][0] * .5), 3, 'Z') @ W(math.cos(w), math.sin(w), 0)
                    legs(R, P, s, W(fa, fl, fu), pole.lerp(W(.25, .1 * o, -1), min(max((fp - 85) / 25, 0), 1)))          # knees point down once he kneels
                    for b, a in (('foot', fp), ('ball', fp - bend)): R[b + s] = Matrix.Rotation(w, 3, 'Z') @ Matrix.Rotation(math.radians(a), 3, 'X')
                # the hammer first, then the arm that holds it there
                at, elbow, piece = side(k[s[1] + '_at'], o), side(k[s[1] + '_elbow'], o), aimed[s](f)
                if m:
                    ride = Matrix.Rotation(.6 * yaw, 3, 'Z'); go = (wrist(m, s) - middle[s]) * clip['swing']; go.x *= .3
                    at = H['spine_03'] + ride @ (at - H['spine_03']) + go; elbow = ride @ elbow
                    piece = Matrix.Rotation(.35 * yaw, 3, 'Z') @ Matrix.Rotation(go.y / .40 * .9, 3, 'X') @ piece                      # its head comes up as the arm swings ahead
                at = at + chest + Vector((0, 0, up.get(s, 0))); got = arm(R, P, s, o, piece @ held[s], at, elbow)
                for n, v in zip(('miss', 'wrist', 'twist'), got): worst[n + s] = max(worst.get(n + s, (0, 0)), (round(v, 3), f))
            for b in BONES:
                n, pa = b['name'], b['parent']; p = rig.pose.bones[n]
                q = (rest[n].inverted() @ (R[pa].inverted() if pa else Matrix.Identity(3)) @ R[n] @ rest[n]).to_quaternion()
                if n in prev and q.dot(prev[n]) < 0: q.negate()
                prev[n] = q; p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=f)
            p = rig.pose.bones['pelvis']; p.location = rest['pelvis'].inverted() @ (P['pelvis'] - H['pelvis']); p.keyframe_insert('location', frame=f)

        if source:                                                               # soles on the ground: down when that foot carries him, never below
            low, feet = {}, {}
            for f in range(1, last + 1):
                solve(f); sc.frame_set(f); co = body()
                for s, _ in SIDES: feet[f, s] = co[sole[s]]; low[f, s] = co[sole[s], 2].min()
            soles.update(plant(low, feet, last, True, source.stride, clip.get('grip', .35)))
        for f in range(1, last + 1):
            solve(f)
            if 'settle' not in clip: continue
            for _ in range(3):                                                   # body and hammers come to rest on the ground, never in it
                w = min(max((f - clip['settle'] + 3) / 3, 0), 1); co = body(); low = co[trunk, 2].min(); low = min(low, co[knees, 2].min()) if min(low, co[knees, 2].min()) < 0 else low
                if w or low < 0: lifts[f] = lifts.get(f, 0) - low * (w if low > 0 else 1)
                for s, _ in SIDES:
                    b = co[tool[s], 2].min()
                    if w or b < .004: raised[f, s] = raised.get((f, s), 0) + (.004 - b) * (w if b > .004 else 1)
                solve(f, lifts.get(f, 0), {s: raised.get((f, s), 0) for s, _ in SIDES})
        print('CLIP', name, last, worst)
        n = {'w': 16, 'f': 16, 'a': 16, 'd': 16, '': 1, 'own': 0}[clip['source']]
        info[name] = dict(frames=[1, last], fps=FPS, loop=clip['loop'], wbc2=clip['source'] or 'stand', wbc2Frames=[1 + round(i * (last - 1) / (n if clip['loop'] else n - 1)) for i in range(n)])
        if source: info[name].update(motion=[d['credit'] for d in source.d], strideMetres=round(source.stride, 3))
        if 'hit' in clip: info[name]['events'] = {'hit': clip['hit']}
    rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_start, sc.frame_end = 1, info['Idle']['frames'][1] - 1; sc.frame_set(1)
    json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'dwarven-smith-clips.blend'), compress=True)


main()
