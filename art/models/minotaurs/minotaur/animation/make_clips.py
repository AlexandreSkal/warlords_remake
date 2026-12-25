"""Key the clips of the Minotaur after the WBC2 unit AMIX (T312).

blender -b --python-exit-code 1 -P make_clips.py -- <dir with minotaur.blend and grip.json of rig/body> <out dir>
Walk and Run take body and legs from motion capture; the other clips are tables
of key poses, numbered in frames. Everything between is interpolated and arms and legs are
solved with IK on every frame. The solver is that of the Human Peasant (T307). The chain and the
ball of the flail have no keys here: chain.py lets them swing from the grip.

Space: (forward, left, up) in metres, unit in place at the origin. Degrees:
  pelvis    offset from rest; hips, chest: (yaw, pitch, roll); yaw + turns to the
            left (right shoulder forward), pitch + leans forward; chest adds to hips
  head      (yaw, pitch, roll) in the world
  foot_*    ankle position and pitch (+ = toes down)
  r_*, l_*  the hands, as (forward, outward, up), so both sides read the same:
            at = the palm for a body standing at rest (it moves with the chest, except in
            a clip with `world`), to = where the thumb side points (right: where the
            chain leaves the grip), face = where the fingers point,
            elbow = where the elbow points
  shoulders left forward, right forward, left up, right up
  drop      lowers the hips of a captured clip, so that the straight leg still reaches the ground
"""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../../../../pipeline/tools'), os.path.join(HERE, '../../../dwarves/dwarf-infantry/light')]
from captured import Mocap, curve, plant
from humanoid_rig import BONES
from poses import basis
sys.path.insert(0, HERE)
import chain

FPS, FOOT_OUT, ANKLE, LEG = 24, 7, .120, .786                                     # LEG: hip to ankle, straight
BALL, DROP = .100, .085                                                          # from the ankle to the ball of the foot: ahead, down


def hands(*v):
    """Both hands of a key: right, then left."""
    return {s + k: x for s, h in (('r_', v[:4]), ('l_', v[4:])) for k, x in zip(('at', 'to', 'face', 'elbow'), h)}


def heel(forward, left, pitch):
    """Ankle of a planted foot whose heel lifts: the ball of the foot stays where it is."""
    a = math.radians(pitch); return forward + BALL - (BALL * math.cos(a) - DROP * math.sin(a)), left, ANKLE - DROP + BALL * math.sin(a) + DROP * math.cos(a), pitch


HANG = ((.120, .640, 1.080), (.97, .12, .02), (.05, -.05, -1), (-.8, .6, 0))
FREE = ((.110, .545, .985), (1, -.15, .10), (.10, -.10, -1), (-.8, .6, 0))
FL, FR = (.050, .265), (-.070, -.265)                                            # where the feet stand: forward, left
REST = dict(pelvis=(0, 0, -.020), hips=(0, 0, 0), chest=(0, 5, 0), head=(0, 3, 0), foot_l=(*FL, ANKLE, 0), foot_r=(*FR, ANKLE, 0), shoulders=(0, 0, 0, 0), **hands(*HANG, *FREE))

# The captured walks of the Dwarf Infantry and the run of the Dwarf Runner, scaled to his legs.
WALK = Mocap(LEG, 'heavyset-walk', 'swing-shoulders-walk', mix=.6, frames=26, reach=1.25, lift=1.15, head=4, open=9)
RUN = Mocap(LEG, 'long-run', frames=21, reach=.712, roll=1.210, bob=.7, start=3, head=7, open=9)
CARRY = hands((.140, .680, 1.120), (.97, .15, .10), (.12, -.05, -.99), (-.8, .6, 0), *FREE)
CHARGE = hands((.200, .680, 1.200), (.88, .20, .42), (.45, .02, -.89), (-.8, .7, -.1), (.240, .520, 1.080), (.55, -.15, .80), (.80, -.10, -.55), (-.8, .6, -.1))

LOW = dict(pelvis=(.230, 0, -.200), hips=(16, 18, 0), chest=(24, 22, 0), head=(4, 12, 0), shoulders=(-8, 22, 0, 0), foot_r=(.440, -.265, ANKLE, 0), foot_l=heel(*FL, 42))
AWAY = ((-.300, .760, 1.250), (.35, .75, -.50), (-.60, .75, -.10), (-.3, .5, .8))
OUT = ((.260, .800, 1.180), (.80, -.50, .10), (.45, .80, -.35), (-.6, .7, -.3))
KNEEL = dict(foot_l=(-.330, .245, .185, 112), foot_r=(-.340, -.245, .185, 112))
FOURS = dict(pelvis=(.060, 0, -.400), hips=(0, 62, 0), chest=(0, 16, 0), head=(0, 66, 0), **KNEEL, shoulders=(6, 6, 0, 0),
             **hands((.720, .360, .070), (.25, -.96, 0), (.96, .25, 0), (-.5, .9, .3), (.720, .380, .070), (.25, -.96, 0), (.96, .25, 0), (-.5, .9, .3)))
FLAT = dict(pelvis=(.300, 0, -.800), hips=(3, 91, 0), chest=(2, 2, 0), head=(16, 40, 6), foot_l=(-.483, .25, .250, 130), foot_r=(-.485, -.23, .250, 130), shoulders=(14, 14, 16, 16),
            **hands((1.480, .460, .06), (.20, -.98, 0), (.98, .20, 0), (-.2, 1, .05), (1.300, .660, .06), (-.20, -.98, 0), (.98, -.20, 0), (-.3, 1, .05)))
SPIN = (10, 18, 25, 32, 43)                                                      # IdleSwing: frames at which the ball is low, high, low, high, low


def angle(f):
    return curve(SPIN, [math.pi * (i - .5) for i in range(5)], f)


def whirl(f, by=0, reach=.10):
    """IdleSwing: the hand draws a small circle at his side, ahead of the ball that flies round it."""
    a = angle(f) + by; x, z = -math.cos(a), math.sin(a)                                      # back, up, ahead, down
    return dict(hips=(-4, 0, 0), chest=(-8, 2, 0), head=(-14, 2, 0), shoulders=(4, 0, 2, 6), r_at=(.180 + reach * x, .800, 1.420 + reach * z), r_to=(.38 * x + .15, .90, .38 * z), r_face=(.95, -.15, -.15 - .2 * z), r_elbow=(-.6, .5, -.7), **{k: v for k, v in hands(*HANG, *OUT).items() if k[0] == 'l'})


CLIPS = {
    # Sheet w: heavy steps, the body rocks from side to side, the left arm swings far ahead, the ball swings by the leg.
    'Walk': dict(loop=True, source='w', mocap=WALK, calm=1.2, drop=.030, swing=.55, grip=.35, keys={1: CARRY, WALK.frames + 1: CARRY}),
    # The second way to move, at his balance speed (T189)
    'Run': dict(loop=True, source='own', mocap=RUN, both=True, calm=9, swing=.30, grip=.25, keys={1: CHARGE, RUN.frames + 1: CHARGE}),
    # Standing: WBC2 holds one frame; ours breathes.
    'Idle': dict(loop=True, source='', keys={
        1: {}, 33: dict(pelvis=(0, .006, -.028), chest=(0, 8, 0), head=(0, 1, 0), shoulders=(0, 0, 2, 2), r_at=(.126, .648, 1.076), l_at=(.116, .555, .980)), 65: {}}),
    # Sheet f: throws the flail back and up, draws it over the right shoulder with the left arm ahead, then a long step with the right foot and the ball comes over and down in front, low; stays bent for a moment.
    'Attack': dict(loop=False, source='f', hit=20, keys={
        1: {},
        5: dict(pelvis=(-.020, 0, -.050), hips=(-10, 2, 0), chest=(-18, 2, 0), head=(4, 2, 0), shoulders=(6, -8, 0, 2), **hands((-.120, .860, 1.200), (-.15, .95, .10), (.45, .30, -.85), (-.7, .4, -.6), *OUT)),
        9: dict(pelvis=(-.040, 0, -.060), hips=(-14, -4, 0), chest=(-20, -4, 0), head=(0, 0, 0), shoulders=(8, -10, 0, 10), **hands((-.140, .760, 1.800), (-.45, .50, .75), (.60, .45, .65), (-.3, .9, -.4), (.440, .660, 1.300), (.60, -.60, .40), (.75, .55, -.20), (-.4, .8, -.5))),
        13: dict(pelvis=(-.020, 0, -.070), hips=(-14, -4, 0), chest=(-20, -6, 0), head=(0, 0, 0), foot_r=(.020, -.265, .200, -4), shoulders=(8, -8, 0, 16), **hands((-.100, .560, 2.020), (-.72, .20, .60), (.60, .25, .75), (-.2, .9, -.3), (.480, .620, 1.320), (.60, -.60, .40), (.75, .55, -.20), (-.4, .8, -.5))),
        16: dict(pelvis=(.110, 0, -.130), hips=(2, 6, 0), chest=(0, 4, 0), head=(4, 6, 0), foot_r=(.440, -.265, .130, -4), foot_l=heel(*FL, 18), shoulders=(2, 6, 0, 14), **hands((.300, .520, 1.900), (-.10, .10, .99), (.98, 0, .20), (-.3, .9, .1), (.120, .800, 1.200), (.60, .10, .40), (.20, .75, -.60), (-.5, .8, -.4))),
        18: {**LOW, 'pelvis': (.200, 0, -.175), 'chest': (16, 15, 0), **hands((.560, .380, 1.500), (.82, .02, .55), (.60, -.10, -.80), (-.4, .9, .1), *AWAY)},
        20: {**LOW, **hands((.540, .320, 1.200), (.97, -.05, -.10), (-.05, -.10, -.99), (-.6, .8, .1), *AWAY)},
        22: {**LOW, 'pelvis': (.240, 0, -.225), **hands((.480, .340, 1.020), (.93, -.05, -.30), (-.25, -.10, -.96), (-.7, .7, .1), *AWAY)},
        27: {**LOW, 'pelvis': (.235, 0, -.215), 'chest': (22, 20, 0), **hands((.470, .350, 1.030), (.95, -.03, -.20), (-.18, -.10, -.98), (-.7, .7, .1), *AWAY)},
        32: dict(pelvis=(.140, 0, -.130), hips=(6, 10, 0), chest=(8, 14, 0), head=(2, 8, 0), foot_r=(.440, -.265, ANKLE, 0), foot_l=heel(*FL, 20), shoulders=(0, 6, 0, 0), **hands((.420, .480, 1.040), (.97, .05, -.05), (0, -.05, -1), (-.8, .6, 0), (-.080, .660, 1.000), (.80, .20, .10), (.05, .30, -.95), (-.6, .8, 0))),
        37: dict(pelvis=(.040, 0, -.050), hips=(0, 4, 0), chest=(0, 8, 0), head=(0, 5, 0), foot_r=(.130, -.265, .185, -3), foot_l=heel(*FL, 4), **hands((.200, .620, 1.075), *HANG[1:], (.090, .560, .990), *FREE[1:])),
        44: {}}),
    # Sheet a: now and then he swings the flail twice round at his right side, the left arm out.
    'IdleSwing': dict(loop=False, source='a', guide=True, keys={
        1: {}, 6: dict(chest=(-4, 4, 0), r_at=(.020, .720, 1.150), r_to=(.70, .60, .10), r_face=(.30, -.10, -.95)),
        **{f: whirl(f, .8, .02 if f < 12 else .10) for f in range(SPIN[0], 40, 2)},
        50: dict(chest=(-2, 5, 0), head=(-4, 3, 0), shoulders=(0, 4, 0, 0), r_at=(.260, .740, 1.200), r_to=(.90, .40, -.05), r_face=(.10, -.10, -.98), l_at=(.180, .700, 1.050), l_to=(.90, -.35, .10), l_face=(.30, .45, -.80)),
        58: dict(r_at=(.150, .660, 1.090)), 72: {}}),
    # Sheet d: the knees give way, the flail slips out of his hand and lies beside him; he falls on his hands, stays there with his head down, then reaches ahead and drops on his face.
    'Death': dict(loop=False, source='d', settle=47, world=True, drop_at=9, keys={
        1: {},
        5: dict(pelvis=(-.020, 0, -.110), hips=(0, -2, 0), chest=(4, 12, 0), head=(2, 20, 4), foot_l=heel(*FL, 6), foot_r=heel(*FR, 10), **hands((.140, .640, 1.030), *HANG[1:], (.180, .520, .900), *FREE[1:])),
        10: dict(pelvis=(.040, 0, -.290), hips=(0, -10, 0), chest=(2, -4, 0), head=(2, -4, 4), foot_l=(-.120, .260, .22, 66), foot_r=(-.200, -.260, .22, 72), **hands((.080, .640, .860), (.90, .20, -.30), (-.15, -.05, -.98), (-.8, .6, 0), (.100, .600, .740), *FREE[1:])),
        14: dict(pelvis=(.010, 0, -.420), hips=(0, -8, 0), chest=(0, -6, 0), head=(0, -14, 0), **KNEEL, **hands((.060, .620, .560), (1, 0, 0), (.10, .10, -1), (-.8, .6, 0), (.060, .620, .560), (1, 0, 0), (.10, .10, -1), (-.8, .6, 0))),
        18: dict(pelvis=(.020, 0, -.410), hips=(0, 12, 0), chest=(0, 8, 0), head=(0, 14, 0), **KNEEL, **hands((.420, .540, .600), (.60, -.60, .40), (.70, .20, -.65), (-.5, .9, 0), (.400, .560, .580), (.60, -.60, .40), (.70, .20, -.65), (-.5, .9, 0))),
        22: {**FOURS, 'hips': (0, 48, 0), 'head': (0, 44, 0), **hands((.700, .380, .120), (.25, -.96, .10), (.95, .25, -.20), (-.5, .9, .3), (.700, .400, .120), (.25, -.96, .10), (.95, .25, -.20), (-.5, .9, .3))},
        25: {**FOURS, 'pelvis': (.070, 0, -.420), 'hips': (0, 66, 0), 'head': (0, 80, 0)}, 31: FOURS, 36: {**FOURS, 'hips': (0, 64, 0), 'head': (2, 76, 0)},
        40: {**FOURS, 'pelvis': (.120, 0, -.450), 'hips': (6, 68, 0), 'head': (4, 60, 0), 'shoulders': (6, 14, 0, 8), 'r_at': (1.020, .400, .150), 'r_face': (.95, .25, -.15)},
        44: dict(FLAT, pelvis=(.240, 0, -.660), hips=(4, 78, 0), head=(12, 48, 4), foot_l=(-.420, .25, .20, 124), foot_r=(-.430, -.24, .20, 124), r_at=(1.360, .440, .09), l_at=(1.080, .600, .09)),
        48: FLAT, 60: FLAT}),
}
DROPPED = dict(at=(-.360, .860, .045), to=(.98, .10, 0), face=(.02, .30, -.95), lands=16)   # where the grip of the flail comes to lie in Death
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
    bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'minotaur.blend')); rig = bpy.data.objects['Armature']; mesh = bpy.data.objects['Minotaur']; sc = bpy.context.scene; sc.render.fps = FPS
    rig.animation_data_clear()
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    rest = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}; H = {b.name: b.head_local.copy() for b in rig.data.bones}; par = {b['name']: b['parent'] for b in BONES}
    names = {g.index: g.name for g in mesh.vertex_groups}; part = np.array([d.value for d in mesh.data.attributes['link'].data])      # 0 body, 1 grip, 2 to 6 links, 7 ball
    share = lambda v, *k: sum(g.weight for g in v.groups if names[g.group].startswith(k))
    skirt = np.array([d.value for d in mesh.data.attributes['cloth'].data]) == 3                                                # it folds under him: may sink when he lies on it
    trunk = np.array([part[v.index] == 0 and not skirt[v.index] and share(v, 'clavicle', 'upperarm', 'lowerarm', 'hand', 'calf', 'foot', 'ball') < .4 for v in mesh.data.vertices])
    knees = np.array([part[v.index] == 0 and not skirt[v.index] and share(v, 'thigh', 'calf') > .5 for v in mesh.data.vertices])
    sole = {s: np.array([share(v, 'foot' + s, 'ball' + s) > .5 for v in mesh.data.vertices]) for s, _ in SIDES}; hand = np.array([share(v, 'hand_l') > .5 for v in mesh.data.vertices]); tool = {'_r': np.array([share(v, 'hand_r') > .5 for v in mesh.data.vertices]), '_l': hand}; info = {}; start = None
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
        """Two-bone IK from the shoulder to the wrist of a hand whose palm is at hold. Gives what it cannot reach (m) and the bend of the wrist."""
        A = P['upperarm' + s]; wrist = hold - hand @ (Vector(grip[s[1]]['at']) - H['hand' + s]); a, b = H['lowerarm' + s] - H['upperarm' + s], H['hand' + s] - H['lowerarm' + s]
        d = wrist - A; n = min(max(d.length, .12), (a.length + b.length) * .995); miss = d.length - n; d.normalize(); q = (pole - d * pole.dot(d)).normalized()
        x = (a.length_squared - b.length_squared + n * n) / (2 * n); k = d * x + q * math.sqrt(max(a.length_squared - x * x, 0)); f = d * n - k; hinge = k.cross(f).normalized(); s0 = Vector((0, 0, -o))
        up = basis(k, hinge) @ basis(a, s0).inverted(); fore = basis(f, hinge) @ basis(b, s0).inverted()
        diff = (hand @ fore.inverted()).to_quaternion(); axis = f.normalized(); tw = 2 * math.atan2(Vector((diff.x, diff.y, diff.z)).dot(axis), diff.w); tw = (tw + math.pi) % (2 * math.pi) - math.pi
        R['lowerarm' + s] = Matrix.Rotation(tw * .6, 3, axis) @ fore; R['upperarm' + s] = Matrix.Rotation(tw * .15, 3, k.normalized()) @ up; R['hand' + s] = hand
        return abs(miss), math.degrees((hand @ b).angle(f)), abs(math.degrees(tw))

    for name, clip in sorted(CLIPS.items(), key=lambda c: c[0] != 'Idle'):                   # Idle first: the others start with its chain
        keys = {k: {**REST, **v} for k, v in clip['keys'].items()}; xs = sorted(keys); last = xs[-1]; source, soles, lifts, raised, prev, worst = clip.get('mocap'), {}, {}, {}, {}, {}
        act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act
        side = lambda v, o: Vector((v[1] * o, -v[0], v[2]))                      # (forward, outward, up) to Blender
        aimed = {s: path(keys, xs, lambda k, s=s, o=o: basis(side(k[s[1] + '_to'], o), side(k[s[1] + '_face'], o))) for s, o in SIDES}
        held = {s: basis(grip[s[1]]['along'], grip[s[1]]['away']).inverted() for s, _ in SIDES}

        def wrist(m, s):                                                         # captured wrist, seen from the shoulder
            return m['upperarm' + s] @ (H['lowerarm' + s] - H['upperarm' + s]) + m['lowerarm' + s] @ (H['hand' + s] - H['lowerarm' + s])
        middle = {s: sum((wrist(source(f)[0], s) for f in range(1, last)), Vector()) / (last - 1) for s, _ in SIDES} if source else None

        def weapon(f, R, P):
            """The grip: in the hand, or in Death on its way to the ground beside him."""
            r, p = R['hand_r'], P['hand_r'] + R['hand_r'] @ (H['weapon_r'] - H['hand_r']); a = clip.get('drop_at')
            if a is None or f <= a: free.update(r=r, p=p); return r, p
            t = min((f - a) / (DROPPED['lands'] - a), 1); g = grip['r']; to = basis(side(DROPPED['to'], -1), side(DROPPED['face'], -1)) @ basis(g['along'], g['away']).inverted()
            q = free['p'].lerp(side(DROPPED['at'], -1), t); q.z = free['p'].z + (DROPPED['at'][2] - free['p'].z) * t * t
            return free['r'].to_quaternion().slerp(to.to_quaternion(), t).to_matrix(), q
        free, poses_ = {}, {}

        def solve(f, lift=0, up={}):
            k = {c: [curve(xs, [keys[x][c][i] for x in xs], f) for i in range(len(REST[c]))] for c in REST}; m, move = source(f) if source else ({}, {})
            R, P = {'root': Matrix.Identity(3)}, {}; put = lambda b: P.__setitem__(b, P[par[b]] + R[par[b]] @ (H[b] - H[par[b]]))
            P['pelvis'] = H['pelvis'] + (move['pelvis'] if m else W(*k['pelvis'])) + Vector((0, 0, lift - clip.get('drop', 0))); R['pelvis'] = turn(*k['hips'])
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
                if m and s == '_l' and not clip.get('both'):                                             # the free arm swings as captured
                    for b in ('upperarm', 'lowerarm', 'hand'): R[b + s] = m[b + s].to_matrix()
                    continue
                # the hand first, then the arm that puts it there
                at, elbow, piece = side(k[s[1] + '_at'], o), side(k[s[1] + '_elbow'], o), aimed[s](f)
                if m:
                    ride = Matrix.Rotation(.6 * yaw, 3, 'Z'); go = (wrist(m, s) - middle[s]) * clip['swing']; go.x *= .3
                    at = H['spine_03'] + ride @ (at - H['spine_03']) + go; elbow = ride @ elbow
                    piece = Matrix.Rotation(.35 * yaw, 3, 'Z') @ Matrix.Rotation(go.y / .40 * .9, 3, 'X') @ piece                      # its head comes up as the arm swings ahead
                at = at + chest + Vector((0, 0, up.get(s, 0))); got = arm(R, P, s, o, piece @ held[s], at, elbow)
                for n, v in zip(('miss', 'wrist', 'twist'), got): worst[n + s] = max(worst.get(n + s, (0, 0)), (round(v, 3), f))
            put('lowerarm_r'); put('hand_r'); R['weapon_r'], P['weapon_r'] = weapon(f, R, P)
            for b in ('lowerarm_l', 'hand_l', 'calf_l', 'calf_r', 'foot_l', 'foot_r'): put(b)
            poses_[f] = R, P
            for b in (*BONES, dict(name='weapon_r', parent='hand_r')):
                n, pa = b['name'], b['parent']; p = rig.pose.bones[n]
                q = (rest[n].inverted() @ (R[pa].inverted() if pa else Matrix.Identity(3)) @ R[n] @ rest[n]).to_quaternion()
                if n in prev and q.dot(prev[n]) < 0: q.negate()
                prev[n] = q; p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=f)
            p = rig.pose.bones['pelvis']; p.location = rest['pelvis'].inverted() @ (P['pelvis'] - H['pelvis']); p.keyframe_insert('location', frame=f)
            p = rig.pose.bones['weapon_r']; p.location = rest['weapon_r'].inverted() @ (R['hand_r'].inverted() @ (P['weapon_r'] - P['hand_r']) - (H['weapon_r'] - H['hand_r'])); p.keyframe_insert('location', frame=f)

        if source:                                                               # soles on the ground: down when that foot carries him, never below
            low, feet = {}, {}
            for f in range(1, last + 1):
                solve(f); sc.frame_set(f); co = body()
                for s, _ in SIDES: feet[f, s] = co[sole[s]]; low[f, s] = co[sole[s], 2].min()
            soles.update(plant(low, feet, last, True, source.stride, clip.get('grip', .35)))
        for f in range(1, last + 1):
            solve(f)
            if 'settle' not in clip: continue
            for _ in range(3):                                                   # body and hands come to rest on the ground, never in it
                w = min(max((f - clip['settle'] + 3) / 3, 0), 1); co = body(); low = co[trunk, 2].min(); low = min(low, co[knees, 2].min() + .020)                 # his fur and breeches give way a little
                if w or low < 0: lifts[f] = lifts.get(f, 0) - low * (w if low > 0 else 1)
                for s, _ in SIDES:
                    b = co[tool[s], 2].min()
                    if w or b < .004: raised[f, s] = raised.get((f, s), 0) + (.004 - b) * (w if b > .004 else 1)
                solve(f, lifts.get(f, 0), {s: raised.get((f, s), 0) for s, _ in SIDES})
        # the chain and the ball swing from the grip; a clip that is no loop starts and ends as Idle frame 1
        guide = {f: side((.180 - .60 * math.cos(a), 1.05, 1.420 + .60 * math.sin(a)), -1) for f in range(SPIN[0], SPIN[-1] + 1) for a in [angle(f)]} if clip.get('guide') else {}
        turns, balls = chain.swing(poses_, last, clip['loop'], [Vector(j) for j in grip['flail']['joints']] + [Vector(grip['flail']['ball'])], H, start, guide, back=name != 'Death', calm=clip.get('calm', 1.2)); prev = {}
        if name == 'Idle': start = turns[1]
        for f in range(1, last + 1):
            pa = 'weapon_r'; up_ = poses_[f][0]['weapon_r']
            for n, r in zip(chain.NAMES, turns[f]):
                q = (rest[n].inverted() @ up_.inverted() @ r @ rest[n]).to_quaternion()
                if n in prev and q.dot(prev[n]) < 0: q.negate()
                prev[n] = q; p = rig.pose.bones[n]; p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=f); up_ = r
        print('BALL', name, ' '.join(f'{f}:{-b.y:.2f},{-b.x:.2f},{b.z:.2f}' for f, b in balls.items()))
        print('CLIP', name, last, worst)
        n = {'w': 20, 'f': 19, 'a': 19, 'd': 19, '': 1, 'own': 0}[clip['source']]
        info[name] = dict(frames=[1, last], fps=FPS, loop=clip['loop'], wbc2=clip['source'] or 'stand', wbc2Frames=[1 + round(i * (last - 1) / (n if clip['loop'] else n - 1)) for i in range(n)])
        if source: info[name].update(motion=[d['credit'] for d in source.d], strideMetres=round(source.stride, 3))
        if 'hit' in clip: info[name]['events'] = {'hit': clip['hit']}
    rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_start, sc.frame_end = 1, info['Idle']['frames'][1] - 1; sc.frame_set(1)
    json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'minotaur-clips.blend'), compress=True)


main()
