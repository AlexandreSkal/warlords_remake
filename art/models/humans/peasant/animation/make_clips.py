"""Key the clips of the Human Peasant after the WBC2 unit AHBX (T307).

blender -b --python-exit-code 1 -P make_clips.py -- <dir with peasant.blend and grip.json of rig/body> <out dir>
Walk and Run take body, legs and the left arm from motion capture; the other clips are tables
of key poses, numbered in frames. Everything between is interpolated and arms and legs are
solved with IK on every frame. The solver is that of the Dwarven Smith (T217).

Space: (forward, left, up) in metres, unit in place at the origin. Degrees:
  pelvis    offset from rest; hips, chest: (yaw, pitch, roll); yaw + turns to the
            left (right shoulder forward), pitch + leans forward; chest adds to hips
  head      (yaw, pitch, roll) in the world
  foot_*    ankle position and pitch (+ = toes down)
  r_*, l_*  the hands, as (forward, outward, up), so both sides read the same:
            at = the palm for a body standing at rest (it moves with the chest, except in
            a clip with `world`), to = where the thumb side points (right: the head of the
            hammer), face = where the fingers point (right: the point of the hammer),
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

FPS, FOOT_OUT, ANKLE, LEG = 24, 7, .100, .790                                     # LEG: hip to ankle, straight
BALL, DROP = .120, .070                                                          # from the ankle to the ball of the foot: ahead, down


def hands(*v):
    """Both hands of a key: right, then left."""
    return {s + k: x for s, h in (('r_', v[:4]), ('l_', v[4:])) for k, x in zip(('at', 'to', 'face', 'elbow'), h)}


def heel(forward, left, pitch):
    """Ankle of a planted foot whose heel lifts: the ball of the foot stays where it is."""
    a = math.radians(pitch); return forward + BALL - (BALL * math.cos(a) - DROP * math.sin(a)), left, ANKLE - DROP + BALL * math.sin(a) + DROP * math.cos(a), pitch


HANG = ((.060, .335, .825), (.80, .12, -.55), (.55, .05, -.80), (-.8, .6, 0))
FREE = ((.050, .315, .800), (1, -.10, .10), (.10, -.05, -1), (-.8, .6, 0))
REST = dict(pelvis=(0, 0, -.014), hips=(0, 0, 0), chest=(0, 3, 0), head=(0, 1, 0), foot_l=(.025, .140, ANKLE, 0), foot_r=(-.095, -.140, ANKLE, 0), shoulders=(0, 0, 0, 0), **hands(*HANG, *FREE))

# The captured walk and the run of the Dwarf Runner, scaled to his longer legs; he has the same balance speed as the Runner.
WALK = Mocap(LEG, 'proud-walk', 'swing-shoulders-walk', mix=.4, frames=26, reach=1.06, lift=1.15, head=2, open=6)
RUN = Mocap(LEG, 'long-run', frames=20, reach=.660, roll=1.112, bob=.7, start=3, head=5, open=6)
CARRY = hands((.090, .345, .850), (.93, .05, -.20), (.20, .02, -.95), (-.8, .6, 0), *FREE)
CHARGE = hands((.170, .335, .960), (.80, .02, .58), (.58, .02, -.80), (-.8, .6, -.1), (.190, .310, .990), (.55, -.15, .80), (.80, -.10, -.55), (-.8, .6, -.1))

LUNGE = dict(foot_r=(.480, -.140, ANKLE, 0), foot_l=heel(.025, .140, 48))
HIT = ((.560, .130, 1.330), (.80, -.05, .60), (.60, 0, -.80), (-.4, .8, -.5))
AWAY = ((-.400, .480, 1.120), (.55, .55, -.60), (-.70, .70, .10), (-.2, .5, .8))
STAB = dict(pelvis=(.250, 0, -.215), hips=(20, 16, 0), chest=(26, 16, 0), head=(0, 6, 0), shoulders=(-8, 24, 0, 0), **LUNGE)
BROW = dict(hips=(-2, 0, 1), chest=(-4, 2, 3), shoulders=(0, 0, 14, 0))
BELLY = ((.215, .060, 1.030), (.45, -.10, .88), (.10, -.99, 0), (-.5, .9, -.1))
BACK = ((-.140, .330, 1.020), (.50, .20, .80), (-.30, -.60, -.70), (-.6, .8, .1))
FACE = dict(pelvis=(.32, 0, -.810), hips=(4, 90, 0), chest=(2, 3, 0), head=(28, 80, 0), foot_l=(-.545, .17, .10, 134), foot_r=(-.540, -.15, .10, 134), shoulders=(0, 0, 10, 10),
            **hands((.84, .50, .06), (.85, -.50, -.12), (.50, .85, 0), (-.2, 1, .35), (.62, .44, .05), (.85, .50, 0), (.50, .85, 0), (-.5, 1, .35)))
CLIPS = {
    # Sheet w: long easy steps, the arms swing wide.
    'Walk': dict(loop=True, source='w', mocap=WALK, drop=.020, swing=.85, grip=.35, keys={1: CARRY, WALK.frames + 1: CARRY}),
    # The second way to move, at his balance speed (T189)
    'Run': dict(loop=True, source='own', mocap=RUN, both=True, swing=.55, grip=.25, keys={1: CHARGE, RUN.frames + 1: CHARGE}),
    # Standing: WBC2 holds one frame; ours breathes.
    'Idle': dict(loop=True, source='', keys={
        1: {}, 29: dict(pelvis=(0, .006, -.020), chest=(0, 5, 0), head=(0, 0, 0), shoulders=(0, 0, 1.5, 1.5), **hands((.064, .340, .820), *HANG[1:], (.054, .320, .795), *FREE[1:])), 57: {}}),
    # Sheet f: ducks and hides the arm behind the hip, then a long step with the right foot and the arm comes from below up to the chest of the enemy, the left arm thrown back. WBC2 stabs with a knife; here the point of the hammer bites.
    'Attack': dict(loop=False, source='f', hit=16, keys={
        1: {},
        4: dict(pelvis=(-.010, 0, -.035), hips=(-6, 5, 0), chest=(-8, 12, 0), head=(0, 5, 0), shoulders=(4, -4, 0, 0), **hands((-.100, .350, .860), (.90, .08, -.15), (.15, .02, -.98), (-.9, .5, .1), (.150, .310, .850), (.70, -.10, .60), (.60, -.10, -.75), (-.7, .8, -.1))),
        8: dict(pelvis=(-.020, 0, -.075), hips=(-14, 12, 0), chest=(-20, 20, 0), head=(0, 8, 0), foot_r=(-.090, -.140, .108, 3), shoulders=(14, -14, 0, 4), **hands((-.250, .370, .960), (.86, .05, .45), (.45, .02, -.88), (-.95, .5, .5), (.330, .260, .990), (.25, -.30, .92), (.90, -.25, -.30), (-.4, .9, -.3))),
        10: dict(pelvis=(.020, 0, -.090), hips=(-12, 13, 0), chest=(-17, 21, 0), head=(0, 8, 0), foot_r=(.060, -.140, .185, -4), shoulders=(12, -12, 0, 4), **hands((-.240, .370, .930), (.86, .05, .45), (.45, .02, -.88), (-.95, .5, .4), (.330, .270, 1.000), (.25, -.30, .92), (.90, -.25, -.30), (-.4, .9, -.3))),
        13: dict(pelvis=(.150, 0, -.175), hips=(4, 14, 0), chest=(4, 19, 0), head=(0, 7, 0), foot_r=(.480, -.140, ANKLE, 0), foot_l=heel(.025, .140, 24), shoulders=(2, 6, 0, 0), **hands((.170, .330, .800), (.90, .03, .40), (.40, .02, -.90), (-.9, .6, 0), (.000, .400, .840), (.90, .10, .10), (.05, .25, -.95), (-.6, .9, -.1))),
        16: {**STAB, **hands(*HIT, *AWAY)},
        18: {**STAB, 'pelvis': (.255, 0, -.221), **hands((.565, .130, 1.320), *HIT[1:], *AWAY)},
        20: {**STAB, 'chest': (24, 12, 0), **hands((.550, .140, 1.300), *HIT[1:], *AWAY)},
        24: dict(pelvis=(.170, 0, -.160), hips=(6, 11, 0), chest=(6, 15, 0), head=(0, 6, 0), foot_r=(.480, -.140, ANKLE, 0), foot_l=heel(.025, .140, 24), shoulders=(0, 6, 0, 0), **hands((.260, .330, .850), (.92, .05, .20), (.20, .02, -.95), (-.8, .7, 0), (-.060, .360, .880), (.80, .10, .40), (.20, .30, -.90), (-.6, .8, -.1))),
        29: dict(pelvis=(.050, 0, -.060), hips=(0, 6, 0), chest=(-2, 9, 0), head=(0, 4, 0), foot_r=(.130, -.140, .165, -3), foot_l=heel(.025, .140, 5), **hands((.080, .340, .810), (.88, .10, -.30), (.35, .04, -.90), (-.8, .6, 0), (.050, .310, .790), *FREE[1:])),
        35: {}}),
    # Sheet a: now and then he lifts the left arm and wipes the sweat off his brow, the head bent to it.
    'IdleWipe': dict(loop=False, source='a', keys={
        1: {},
        7: dict(hips=(0, 0, 0), chest=(-2, 3, 1), head=(4, 1, 0), shoulders=(0, 0, 6, 0), l_at=(.160, .480, 1.060), l_to=(.80, -.40, .40), l_face=(.40, .85, -.20), l_elbow=(-.5, 1, -.1)),
        12: dict(**BROW, head=(6, 2, 0), l_at=(.260, .470, 1.420), l_to=(.20, -.70, .30), l_face=(.60, .20, .75), l_elbow=(0, 1, -.1)),
        17: dict(**BROW, head=(6, 10, 4), l_at=(.165, .060, 1.600), l_to=(-.75, -.10, .60), l_face=(.10, -.98, .05), l_elbow=(.15, 1, .1)),
        25: dict(**BROW, head=(-6, 14, 8), l_at=(.155, .020, 1.590), l_to=(-.75, -.10, .60), l_face=(.05, -.98, 0), l_elbow=(.15, 1, .1)),
        33: dict(**BROW, head=(10, 12, 3), l_at=(.160, .110, 1.590), l_to=(-.75, -.10, .60), l_face=(.10, -.98, .05), l_elbow=(.15, 1, .1)),
        38: dict(**BROW, head=(6, 6, 2), l_at=(.260, .400, 1.480), l_to=(.10, -.80, .30), l_face=(.60, .10, .75), l_elbow=(0, 1, -.1)),
        45: dict(hips=(0, 0, 0), chest=(-1, 3, 1), head=(2, 2, 0), shoulders=(0, 0, 5, 0), l_at=(.170, .470, 1.080), l_to=(.80, -.30, .30), l_face=(.30, .75, -.55), l_elbow=(-.5, 1, -.1)),
        52: dict(l_at=(.060, .330, .800), l_to=(1, -.10, .05), l_face=(.15, .10, -1)),
        60: {}}),
    # Sheet d: struck in the belly, the hand goes there and the other to his back; the knees give way while he bends back, he drops on them, comes upright and falls on his face.
    'Death': dict(loop=False, source='d', settle=30, world=True, keys={
        1: {},
        5: dict(pelvis=(-.030, 0, -.050), hips=(4, 4, 0), chest=(4, 14, 0), head=(0, 16, 0), shoulders=(0, 4, 0, 0), **hands(*BELLY, *BACK)),
        10: dict(pelvis=(.060, 0, -.120), hips=(6, -10, 0), chest=(6, -10, 0), head=(2, -14, 4), foot_r=heel(-.095, -.140, 14), **hands((.260, .070, 1.000), *BELLY[1:], (-.100, .340, .960), *BACK[1:])),
        15: dict(pelvis=(.150, 0, -.300), hips=(6, -22, 0), chest=(6, -14, 0), head=(4, -26, 6), foot_l=heel(.025, .140, 38), foot_r=heel(-.095, -.140, 50), **hands((.330, .070, .840), *BELLY[1:], (-.060, .350, .780), *BACK[1:])),
        20: dict(pelvis=(.130, 0, -.440), hips=(4, -12, 0), chest=(4, -6, 0), head=(2, -10, 4), foot_l=(-.230, .150, .15, 104), foot_r=(-.250, -.150, .15, 104), **hands((.330, .080, .650), *BELLY[1:], (.020, .360, .600), *BACK[1:])),
        24: dict(pelvis=(.200, 0, -.500), hips=(4, 26, 0), chest=(3, 8, 0), head=(8, 26, 0), foot_l=(-.250, .155, .13, 120), foot_r=(-.270, -.150, .13, 120), shoulders=(0, 0, 4, 4), **hands((.600, .330, .600), (.80, -.10, .60), (.45, .30, -.80), (-.3, 1, 0), (.520, .400, .560), (.60, -.20, .70), (.70, .20, -.60), (-.3, 1, 0))),
        28: dict(pelvis=(.290, 0, -.680), hips=(4, 66, 0), chest=(2, 6, 0), head=(18, 58, 0), foot_l=(-.420, .165, .12, 130), foot_r=(-.425, -.150, .12, 130), shoulders=(0, 0, 8, 8), **hands((.790, .460, .270), (.84, -.42, .30), (.45, .75, -.30), (-.2, 1, .2), (.640, .450, .260), (.80, .30, .35), (.50, .75, -.30), (-.3, 1, .2))),
        32: FACE, 34: {**FACE, 'pelvis': (.32, 0, -.797), 'head': (28, 76, 0)}, 37: FACE, 48: FACE}),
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
    bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'peasant.blend')); rig = bpy.data.objects['Armature']; mesh = bpy.data.objects['Peasant']; sc = bpy.context.scene; sc.render.fps = FPS
    rig.animation_data_clear()
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    rest = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}; H = {b.name: b.head_local.copy() for b in rig.data.bones}; par = {b['name']: b['parent'] for b in BONES}
    names = {g.index: g.name for g in mesh.vertex_groups}; part = np.array([d.value for d in mesh.data.attributes['part'].data])      # 0 body, 1 hammer
    share = lambda v, *k: sum(g.weight for g in v.groups if names[g.group].startswith(k))
    skirt = np.array([d.value for d in mesh.data.attributes['cloth'].data]) == 3                                                # it folds under him: may sink when he lies on it
    trunk = np.array([part[v.index] == 0 and not skirt[v.index] and share(v, 'clavicle', 'upperarm', 'lowerarm', 'hand', 'calf', 'foot', 'ball') < .4 for v in mesh.data.vertices])
    knees = np.array([part[v.index] == 0 and not skirt[v.index] and share(v, 'thigh', 'calf') > .5 for v in mesh.data.vertices])
    sole = {s: np.array([share(v, 'foot' + s, 'ball' + s) > .5 for v in mesh.data.vertices]) for s, _ in SIDES}; hand = np.array([share(v, 'hand_l') > .5 for v in mesh.data.vertices]); tool = {'_r': (part == 1) | np.array([share(v, 'hand_r') > .5 for v in mesh.data.vertices]), '_l': hand}; info = {}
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
            for _ in range(3):                                                   # body, hands and hammer come to rest on the ground, never in it
                w = min(max((f - clip['settle'] + 3) / 3, 0), 1); co = body(); low = co[trunk, 2].min(); low = min(low, co[knees, 2].min()) if min(low, co[knees, 2].min()) < 0 else low
                if w or low < 0: lifts[f] = lifts.get(f, 0) - low * (w if low > 0 else 1)
                for s, _ in SIDES:
                    b = co[tool[s], 2].min()
                    if w or b < .004: raised[f, s] = raised.get((f, s), 0) + (.004 - b) * (w if b > .004 else 1)
                solve(f, lifts.get(f, 0), {s: raised.get((f, s), 0) for s, _ in SIDES})
        print('CLIP', name, last, worst)
        n = {'w': 16, 'f': 19, 'a': 19, 'd': 13, '': 1, 'own': 0}[clip['source']]
        info[name] = dict(frames=[1, last], fps=FPS, loop=clip['loop'], wbc2=clip['source'] or 'stand', wbc2Frames=[1 + round(i * (last - 1) / (n if clip['loop'] else n - 1)) for i in range(n)])
        if source: info[name].update(motion=[d['credit'] for d in source.d], strideMetres=round(source.stride, 3))
        if 'hit' in clip: info[name]['events'] = {'hit': clip['hit']}
    rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_start, sc.frame_end = 1, info['Idle']['frames'][1] - 1; sc.frame_set(1)
    json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'peasant-clips.blend'), compress=True)


main()
