"""Key the clips of the Dwarf Crossbow after the WBC2 unit ADMX (T215).

blender -b --python-exit-code 1 -P make_clips.py -- <dir with dwarf-crossbow.blend and grip.json of rig/body> <out dir>
Walk and Jog take body, legs and left arm from motion capture; the other clips are
tables of key poses, numbered in frames. Everything between is interpolated and the
limbs are solved with IK on every frame.

Space: (forward, left, up) in metres, unit in place at the origin. Degrees:
  pelvis    offset from rest; hips, chest: (yaw, pitch, roll); yaw + turns to the
            left (right shoulder forward), pitch + leans forward; chest adds to hips
  head      (yaw, pitch, roll) in the world
  foot_*    ankle position and pitch (+ = toes down)
  hold      the right hand on the stock, for a body standing at rest; it follows the
            chest, except in a clip with `world`; front, top: how the crossbow points
  er, el    where the elbows point
  left      0 = left arm free along lu (upper arm) and lf (forearm), its thumb towards lt, 1 = hand under the stock
  slide     how far ahead on the stock the left hand is
  shoulders left forward, right forward, left up, right up
"""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../../../../pipeline/tools'), os.path.join(HERE, '../rig')]
from captured import Mocap, curve, plant
from humanoid_rig import BONES
from poses import arm, basis

FPS, FOOT_OUT, ANKLE, LEG = 24, 7, .095, .532                                     # LEG: hip to ankle, straight
REST = dict(pelvis=(0, 0, -.012), hips=(0, 0, 0), chest=(0, 4, 0), head=(0, 1, 0), foot_l=(.02, .165, ANKLE, 0), foot_r=(-.05, -.165, ANKLE, 0),
            hold=(.05, -.375, .675), front=(.72, -.16, -.66), top=(.66, .22, .72), er=(-.7, -.7, -.2), el=(0, .8, -.6), left=(0,), slide=(-.12,),
            lu=(-.06, .36, -.93), lf=(.22, .20, -.95), lt=(1, 0, 0), shoulders=(0, 0, 0, 0))


def heel(forward, left, pitch):
    """Ankle of a planted foot whose heel lifts: the ball of the foot stays where it is."""
    a = math.radians(pitch); return forward + .117 - (.117 * math.cos(a) - .067 * math.sin(a)), left, ANKLE - .067 + .117 * math.sin(a) + .067 * math.cos(a), pitch


# The motion of the Dwarf Infantry, who has the same build and the same balance speed, with the head level (T196)
WALK = Mocap(LEG, 'heavyset-walk', 'swing-shoulders-walk', mix=.4, frames=24, reach=1.12, sway=1.5, lift=1.7, head=4, open=12)
JOG = Mocap(LEG, 'angry-run', 'swing-shoulders-run', mix=.5, frames=15, reach=1.085, sway=1.3, lift=1.1, head=6, open=19)
# The Sprint of the Dwarf Runner with a stride for his own speed in the match (T324)
SPRINT = Mocap(LEG, 'long-run', frames=20, reach=.83, roll=1.18, bob=.7, start=3, head=6, open=14, upright=18, calm=.6)
# Sheet w: the crossbow at the hip in one hand, pointing ahead and a little up, the left arm swings
HIP = dict(hold=(.165, -.385, .755), front=(.95, .15, .22), top=(-.22, .12, .97), er=(-.8, -.6, -.2))
AIM = dict(pelvis=(.075, 0, -.040), hips=(-6, 1, 0), chest=(-24, 4, 0), head=(-3, 6, -6), foot_l=(.19, .165, ANKLE, 0), foot_r=heel(-.05, -.175, 9),
           hold=(.275, -.165, 1.075), front=(1, 0, 0), top=(0, 0, 1), er=(-.3, -1, .25), el=(0, .55, -.9), left=(1,), slide=(-.085,), shoulders=(20, 0, 0, 4))
LOW = dict(hips=(-3, 2, 0), chest=(-19, 6, 0), head=(-5, 14, 0), hold=(.165, -.20, .80), front=(.84, .40, .12), top=(-.1, 0, 1), er=(-.5, -.8, -.3), el=(-.1, .8, -.6), left=(1,), slide=(-.16,), shoulders=(22, 0, 0, 0))
LOOK = dict(chest=(-13, 2, 0), head=(4, 17, 4), hold=(.262, -.125, .87), front=(.46, .30, .84), top=(-.85, .05, .50), er=(-.4, -.9, -.4), el=(0, .8, -.6), left=(1,), slide=(-.10,), shoulders=(22, 4, 0, 0))
FACE = dict(pelvis=(.24, 0, -.500), hips=(4, 90, 0), chest=(2, 5, 0), head=(-16, 74, 0), foot_l=(-.46, .16, .095, 134), foot_r=(-.45, -.17, .095, 134),
            hold=(.86, -.36, .06), front=(.95, -.24, 0), top=(0, 0, 1), er=(-.2, -1, .2), lu=(.60, .76, -.22), lf=(.93, -.34, -.04), lt=(0, -1, .1), shoulders=(0, 0, 10, 10))
CLIPS = {
    'Walk': dict(loop=True, source='w', mocap=WALK, swing=.30, keys={1: HIP, WALK.frames + 1: HIP}),
    # The second way to move, at his balance speed (T189)
    'Jog': dict(loop=True, source='own', mocap=JOG, swing=.22, grip=.25, keys={1: HIP, JOG.frames + 1: HIP}),
    # The faster way to move, at the speed the match gives him (T324)
    'Sprint': dict(loop=True, source='own', mocap=SPRINT, swing=.22, grip=.25, keys={1: HIP, SPRINT.frames + 1: HIP}),
    # Standing: WBC2 holds one frame; ours breathes.
    'Idle': dict(loop=True, source='', keys={
        1: {}, 29: dict(pelvis=(0, .006, -.018), chest=(0, 6, 0), head=(0, 0, 0), hold=(.052, -.381, .670), lu=(-.05, .39, -.92), lf=(.24, .22, -.94), shoulders=(0, 0, 1.5, 1.5)), 57: {}}),
    # Sheet f: swings the crossbow up, holds, shoots, lowers it. Ours aims with both hands and draws the hand back over the stock as if loading.
    'Attack': dict(loop=False, source='f', release=17, keys={
        1: {},
        5: dict(pelvis=(.02, 0, -.030), hips=(-2, 1, 0), chest=(-12, 5, 0), head=(-2, 5, 0), foot_l=(.08, .165, .125, -5), hold=(.15, -.28, .79), front=(.93, .06, -.25), top=(.25, 0, .97), er=(-.6, -.9, -.1), el=(0, .7, -.7), left=(.45,), slide=(-.10,), lu=(.28, .52, -.81), lf=(.75, -.35, -.30), lt=(.5, 0, 1), shoulders=(12, 0, 0, 0)),
        10: {**AIM, 'hold': (.270, -.168, 1.055), 'front': (1, 0, .03)},
        13: AIM, 17: AIM,
        18: {**AIM, 'pelvis': (.055, 0, -.040), 'chest': (-28, -1, 0), 'head': (-4, 2, -5), 'hold': (.235, -.172, 1.085), 'front': (.985, 0, .17), 'top': (-.17, 0, .985)},
        20: {**AIM, 'pelvis': (.060, 0, -.040), 'chest': (-26, 1, 0), 'head': (-3, 4, -5), 'hold': (.250, -.170, 1.080), 'front': (.995, 0, .09), 'top': (-.09, 0, .995)},
        22.5: {**AIM, 'hold': (.268, -.166, 1.065)},
        27: {**LOW, 'pelvis': (.055, 0, -.035), 'foot_l': (.19, .165, ANKLE, 0), 'foot_r': heel(-.05, -.172, 4), 'slide': (-.11,)},
        30: {**LOW, 'pelvis': (.050, 0, -.040), 'foot_l': (.19, .165, ANKLE, 0), 'slide': (-.185,), 'chest': (-20, 9, 0), 'hold': (.185, -.18, .80)},
        33: {**LOW, 'pelvis': (.045, 0, -.030), 'foot_l': (.17, .165, .100, -1), 'slide': (-.12,)},
        37: dict(pelvis=(.02, 0, -.022), chest=(-9, 5, 0), head=(-2, 6, 0), foot_l=(.09, .165, .120, -3), hold=(.11, -.32, .72), front=(.90, -.02, -.32), top=(.32, .08, .94), er=(-.65, -.8, -.2), left=(.35,), slide=(-.12,), lu=(.16, .52, -.84), lf=(.66, -.10, -.70), lt=(.8, 0, .8), shoulders=(8, 0, 0, 0)),
        42: {}}),
    # Sheet a: now and then he sights along the crossbow into the air, then looks it over close to his face.
    'IdleInspect': dict(loop=False, source='a', keys={
        1: {},
        8: dict(chest=(-10, 4, 0), head=(-2, 2, 0), hold=(.17, -.28, .80), front=(.95, .02, -.10), top=(.1, 0, 1), er=(-.6, -.9, -.1), el=(0, .7, -.7), left=(.5,), slide=(-.10,), lu=(.28, .52, -.81), lf=(.75, -.35, -.30), lt=(.5, 0, 1), shoulders=(12, 0, 0, 0)),
        15: {**AIM, 'pelvis': (0, 0, -.020), 'foot_l': REST['foot_l'], 'foot_r': REST['foot_r'], 'chest': (-26, -3, 0), 'head': (-3, -8, -5), 'hold': (.262, -.168, 1.095), 'front': (.93, 0, .36), 'top': (-.36, 0, .93)},
        25: {**AIM, 'pelvis': (0, .004, -.022), 'foot_l': REST['foot_l'], 'foot_r': REST['foot_r'], 'chest': (-23, -4, 0), 'head': (4, -9, -5), 'hold': (.262, -.150, 1.100), 'front': (.91, .12, .40), 'top': (-.40, 0, .92)},
        34: LOOK,
        42: {**LOOK, 'head': (7, 20, 8), 'top': (-.80, .28, .50), 'slide': (-.05,)},
        50: {**LOOK, 'head': (2, 18, 1), 'top': (-.84, -.16, .50), 'slide': (-.13,), 'hold': (.266, -.130, .865)},
        58: dict(chest=(-8, 5, 0), head=(0, 9, 0), hold=(.14, -.30, .75), front=(.86, .08, .10), top=(-.1, .05, 1), er=(-.6, -.8, -.2), left=(.4,), slide=(-.12,), lu=(.18, .52, -.84), lf=(.66, -.10, -.70), lt=(.8, 0, .8), shoulders=(10, 0, 0, 0)),
        67: {}}),
    # Sheet d: struck, arms fly up, he drops on his knees and falls on his face. In WBC2 the crossbow flies off; here it is part of the mesh and ends flat in his hand.
    'Death': dict(loop=False, source='d', settle=23, world=True, keys={
        1: {},
        5: dict(pelvis=(-.03, 0, -.035), hips=(8, -6, 0), chest=(8, -8, 0), head=(4, -14, 4), hold=(.20, -.42, .84), front=(.80, -.30, .30), top=(-.3, .1, .95), er=(-.5, -.9, -.2), lu=(.35, .72, -.50), lf=(.62, .30, .50), lt=(-.5, 0, 1)),
        9: dict(pelvis=(.02, 0, -.070), hips=(4, -8, 0), chest=(4, -12, 0), head=(2, -20, 0), foot_l=(.02, .165, .100, 4), foot_r=heel(-.05, -.165, 12), hold=(.27, -.46, 1.10), front=(.55, -.35, .76), top=(-.75, .1, .55), er=(-.2, -1, -.4), lu=(.30, .85, .20), lf=(.30, .25, .92), lt=(-1, 0, .2), shoulders=(0, 0, 14, 10)),
        13: dict(pelvis=(.10, 0, -.210), hips=(2, 0, 0), chest=(2, -8, 0), head=(0, -8, 0), foot_l=(-.10, .150, .150, 62), foot_r=(-.14, -.150, .150, 66), hold=(.40, -.48, .95), front=(.76, -.12, .60), top=(-.6, .1, .75), er=(-.2, -1, -.4), lu=(.40, .85, .12), lf=(.55, .20, .80), lt=(-1, 0, .4), shoulders=(0, 0, 12, 8)),
        16: dict(pelvis=(.14, 0, -.315), hips=(2, 14, 0), chest=(2, 6, 0), head=(0, 12, 0), foot_l=(-.23, .150, .12, 122), foot_r=(-.24, -.150, .12, 122), hold=(.52, -.47, .62), front=(.95, -.08, .22), top=(-.25, 0, .97), er=(-.2, -1, -.2), lu=(.60, .72, -.25), lf=(.84, .10, .30), lt=(-.4, -.4, 1), shoulders=(0, 0, 6, 4)),
        20: dict(pelvis=(.20, 0, -.410), hips=(3, 56, 0), chest=(2, 4, 0), head=(-6, 42, 0), foot_l=(-.30, .152, .105, 138), foot_r=(-.31, -.155, .105, 138), hold=(.76, -.42, .20), front=(.97, -.16, 0), top=(0, 0, 1), er=(-.2, -1, .1), lu=(.70, .66, -.40), lf=(.88, -.20, -.20), lt=(0, -.8, .6), shoulders=(0, 0, 8, 6)),
        24: FACE, 26: {**FACE, 'pelvis': (.24, 0, -.485), 'head': (-16, 70, 0)}, 29: FACE, 40: FACE}),
}
W = lambda f, l, u: Vector((l, -f, u))                                           # (forward, left, up) to Blender
SIDES = (('_l', 1), ('_r', -1))
MIDDLE = ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head')


def turn(yaw, pitch, roll=0):
    return Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(pitch), 3, 'X') @ Matrix.Rotation(math.radians(roll), 3, 'Y')


def path(clip_keys, xs, value):
    """Turns along the keys, as four curves without sign jumps."""
    q = [value(clip_keys[x]).to_quaternion() for x in xs]
    for a, b in zip(q, q[1:]):
        if a.dot(b) < 0: b.negate()
    return lambda f: Quaternion([curve(xs, [k[i] for k in q], f) for i in range(4)]).normalized().to_matrix()


def main():
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); grip = json.load(open(os.path.join(src, 'grip.json')))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'dwarf-crossbow.blend')); rig = bpy.data.objects['Armature']; mesh = bpy.data.objects['DwarfCrossbow']; sc = bpy.context.scene; sc.render.fps = FPS
    rig.animation_data_clear()
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    rest = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}; H = {b.name: b.head_local.copy() for b in rig.data.bones}; par = {b['name']: b['parent'] for b in BONES}
    names = {g.index: g.name for g in mesh.vertex_groups}; part = np.array([d.value for d in mesh.data.attributes['part'].data])
    share = lambda v, *k: sum(g.weight for g in v.groups if names[g.group].startswith(k))
    trunk = np.array([part[v.index] == 0 and share(v, 'clavicle', 'upperarm', 'lowerarm', 'hand', 'calf', 'foot', 'ball') < .4 for v in mesh.data.vertices])
    sole = {s: np.array([share(v, 'foot' + s, 'ball' + s) > .5 for v in mesh.data.vertices]) for s, _ in SIDES}; bow = part == 3
    g = grip['crossbow']; bow0 = basis(g['front'], g['top']).inverted(); l = grip['l']; info = {}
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

    for name, clip in CLIPS.items():
        keys = {k: {**REST, **v} for k, v in clip['keys'].items()}; xs = sorted(keys); last = xs[-1]; source, soles, lifts, raised, prev, worst = clip.get('mocap'), {}, {}, {}, {}, {}
        act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act
        aimed = path(keys, xs, lambda k: basis(W(*k['front']), W(*k['top'])))
        free = {b: path(keys, xs, lambda k, c=c: basis(W(*k[c]), W(*k['lt'])) @ basis(W(0, 1, 0), W(1, 0, 0)).transposed()) for b, c in (('upperarm_l', 'lu'), ('lowerarm_l', 'lf'))}

        def trunk_of(f, lift=0):
            """Turns and joints from the pelvis to the head and the shoulders."""
            k = {c: [curve(xs, [keys[x][c][i] for x in xs], f) for i in range(len(REST[c]))] for c in REST}; m, move = source(f) if source else ({}, {})
            R, P = {'root': Matrix.Identity(3)}, {}; put = lambda b: P.__setitem__(b, P[par[b]] + R[par[b]] @ (H[b] - H[par[b]]))
            P['pelvis'] = H['pelvis'] + (move['pelvis'] if m else W(*k['pelvis'])) + Vector((0, 0, lift)); R['pelvis'] = turn(*k['hips'])
            for i, b in enumerate(MIDDLE[1:4]): R[b] = turn(*(h + c * (i + 1) / 3 for h, c in zip(k['hips'], k['chest'])))
            R['head'] = turn(*k['head']); R['neck_01'] = R['spine_03'].to_quaternion().slerp(R['head'].to_quaternion(), .5).to_matrix()
            if m: R.update({b: m[b].to_matrix() for b in MIDDLE})
            for b in MIDDLE[1:]: put(b)
            for (s, o), ahead, up in zip(SIDES, k['shoulders'][:2], k['shoulders'][2:]):
                R['clavicle' + s] = m['clavicle' + s].to_matrix() if m else R['spine_03'] @ Matrix.Rotation(math.radians(-o * ahead), 3, 'Z') @ Matrix.Rotation(math.radians(-o * up), 3, 'Y')
                put('clavicle' + s); put('upperarm' + s); put('thigh' + s)
            return k, m, move, R, P

        def wrist(m, P):                                                         # the captured right wrist, seen from the shoulder
            return m['upperarm_r'] @ (H['lowerarm_r'] - H['upperarm_r']) + m['lowerarm_r'] @ (H['hand_r'] - H['lowerarm_r'])
        middle = sum((wrist(source(f)[0], None) for f in range(1, last)), Vector()) / (last - 1) if source else None

        def solve(f, lift=0, up=0):
            k, m, move, R, P = trunk_of(f, lift)
            for s, o in SIDES:
                fa, fl, fu, fp = k['foot' + s]; w = math.radians(FOOT_OUT * o)
                if m:
                    legs(R, P, s, H['foot' + s] + move['foot' + s] + Vector((0, 0, soles.get((f, s), 0))), m['thigh' + s] @ W(1, 0, 0))
                    for b in ('foot' + s, 'ball' + s): R[b] = m[b].to_matrix()
                    continue
                bend = max(min(fp, 60), 0) * min(max((132 - fp) / 34, 0), 1) * min(max((.27 - fu) / .04, 0), 1)       # toes stay flat while the heel is up
                if fp > 45: a, t = math.radians(fp), math.radians(fp - bend); fu = max(fu, .117 * math.sin(a) + .067 * math.cos(a) + .075 * math.sin(t) + .03 * max(math.cos(t), 0))        # never in the ground
                pole = Matrix.Rotation(math.radians(k['hips'][0] * .5), 3, 'Z') @ W(math.cos(w), math.sin(w), 0)
                legs(R, P, s, W(fa, fl, fu), pole.lerp(W(.25, .1 * o, -1), min(max((fp - 85) / 25, 0), 1)))          # knees point down once he kneels
                for b, a in (('foot', fp), ('ball', fp - bend)): R[b + s] = Matrix.Rotation(w, 3, 'Z') @ Matrix.Rotation(math.radians(a), 3, 'X')
            hold, piece, el, er = W(*k['hold']), aimed(f), W(*k['el']), W(*k['er'])
            if clip.get('world'): t = min((f - 1) / 7, 1); hold += (P['spine_03'] - H['spine_03']) * (1 - t * t * (3 - 2 * t))
            else:
                y = R['spine_03'] @ W(1, 0, 0); ride = Matrix.Rotation(.6 * math.atan2(y.x, -y.y), 3, 'Z') if m else Matrix.Identity(3)
                hold = P['spine_03'] + ride @ (hold - H['spine_03']); er = ride @ er
                if m: piece = Matrix.Rotation(.35 * math.atan2(y.x, -y.y), 3, 'Z') @ piece; hold += (wrist(m, P) - middle) * clip['swing']
            hold.z += up; F, T = piece.col[0].copy(), piece.col[1].copy()
            i = arm(rig, R, 'r', piece @ bow0, (g['at'], hold, er), P['upperarm_r']); left = min(max(k['left'][0], 0), 1)
            if m: R.update({b: m[b].to_matrix() for b in ('upperarm_l', 'lowerarm_l')}); R['hand_l'] = m['lowerarm_l'].slerp(m['hand_l'], .4).to_matrix()
            else: R.update({b: t(f) for b, t in free.items()}); R['hand_l'] = R['lowerarm_l']
            if left:                                                             # palm under the stock, fingers up its far side
                side = F.cross(T).normalized(); top = side.cross(F).normalized(); right = side if side.x < 0 else -side; a = math.radians(30)
                hand = basis(F, top * math.cos(a) + right * math.sin(a)) @ basis(l['along'], (0, 0, -1)).inverted(); held = {}
                j = arm(rig, held, 'l', hand, (l['at'], hold + F * (g['fore'] + k['slide'][0]) - top * g['under'] * .25, el), P['upperarm_l'])
                for b in held: R[b] = R[b].to_quaternion().slerp(held[b].to_quaternion(), left).to_matrix()
                if left == 1: worst['l'] = max(worst.get('l', (0, 0)), (abs(j['reach missing']), f)); worst['wl'] = max(worst.get('wl', (0, 0)), (j['wrist'], f))
            worst['r'] = max(worst.get('r', (0, 0)), (abs(i['reach missing']), f)); worst['wr'] = max(worst.get('wr', (0, 0)), (i['wrist'], f))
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
            for _ in range(3):                                                   # body and crossbow come to rest on the ground, never in it
                w = min(max((f - clip['settle'] + 3) / 3, 0), 1); co = body(); low, b = co[trunk, 2].min(), co[bow, 2].min()
                if w or low < 0: lifts[f] = lifts.get(f, 0) - low * (w if low > 0 else 1)
                if w or b < .004: raised[f] = raised.get(f, 0) + (.004 - b) * (w if b > .004 else 1)
                solve(f, lifts.get(f, 0), raised.get(f, 0))
        print('CLIP', name, last, {k: (round(v[0], 3), v[1]) for k, v in worst.items()})
        n = {'w': 16, 'f': 24, 'a': 23, 'd': 16, '': 1, 'own': 0}[clip['source']]
        info[name] = dict(frames=[1, last], fps=FPS, loop=clip['loop'], wbc2=clip['source'] or 'stand', wbc2Frames=[1 + round(i * (last - 1) / (n if clip['loop'] else n - 1)) for i in range(n)])
        if source: info[name].update(motion=[d['credit'] for d in source.d], strideMetres=round(source.stride, 3))
        if 'release' in clip: info[name]['events'] = {'release': clip['release']}
    rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_start, sc.frame_end = 1, info['Idle']['frames'][1] - 1; sc.frame_set(1)
    json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'dwarf-crossbow-clips.blend'), compress=True)


main()
