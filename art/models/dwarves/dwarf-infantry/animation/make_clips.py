"""Key the clips of the Dwarf Infantry after the WBC2 unit ADIX (T179).

blender -b -P make_clips.py -- <dwarf-infantry-t1.blend from light/> <out dir>
Each clip is a table of key poses, numbered like the frames of the WBC2 sheet
it copies. Everything between is interpolated; the legs are solved with IK.

Space: (forward, left, up) in metres, unit in place at the origin. Degrees:
  pelvis  offset from rest; hips, chest: (yaw, pitch, roll); yaw + turns to the
          left (right shoulder forward), pitch + leans forward; chest adds to hips
  head    (yaw, pitch) in the world
  foot_*  ankle position and pitch (+ = toes down); its outward turn is constant
Arms are directions in the world, because the gear is fixed to them:
  lu, lf  left upper arm and forearm; lt = where the top of the shield points
  ru, rf  right upper arm and forearm; rw = the hand, the way the edge looks;
          rh = where the head of the axe points
"""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../../../pipeline/tools'))
from humanoid_rig import BONES

FPS, FOOT_OUT, ANKLE = 24, 7, .095
REST = dict(pelvis=(0, 0, -.012), hips=(0, 0, 0), chest=(0, 7, 0), head=(0, 2), foot_l=(.02, .175, ANKLE, 0), foot_r=(-.05, -.175, ANKLE, 0),
            lu=(.18, .52, -.83), lf=(.90, -.42, .10), lt=(.10, 0, 1), ru=(-.02, -.50, -.86), rf=(.62, -.34, -.70), rw=(.62, -.34, -.70), rh=(.80, -.10, .55))


def curve(xs, ys, x):
    """Cubic through the keys without overshoot (Fritsch-Carlson)."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float); h = np.diff(xs); d = np.diff(ys) / h; m = np.zeros(len(xs))
    for i in range(1, len(xs) - 1):
        if d[i - 1] * d[i] > 0: w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    i = int(np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)); t = np.clip((x - xs[i]) / h[i], 0, 1)
    return float((1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h[i] * m[i] + t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])


def heel(forward, left, pitch):
    """Ankle of a planted foot whose heel lifts: the ball of the foot stays where it is."""
    a = math.radians(pitch); return forward + .117 - (.117 * math.cos(a) - .067 * math.sin(a)), left, ANKLE - .067 + .117 * math.sin(a) + .067 * math.cos(a), pitch


STRIDE, LOOP = .80, 20


def walk():
    """Sheet w: 16 frames are one stride. Right foot lands in frame 3 with the shield forward, left foot in 11 with the axe forward."""
    foot = [(-1.5, .215, .150, -10), (0, .240, .118, -13), (1, .190, ANKLE, 0), (3.5, .065, ANKLE, 0), (6, -.06, ANKLE, 0), (7, *heel(-.11, 0, 7)[::2], 7), (8, *heel(-.16, 0, 17)[::2], 17), (9, *heel(-.21, 0, 29)[::2], 29),
            (10, *heel(-.26, 0, 42)[::2], 42), (11.4, -.20, .245, 50), (12.8, -.02, .205, 26), (14.5, .215, .150, -10), (16, .240, .118, -13)]
    c = list(zip(*foot))
    def leg(t):
        t = (t + 1.5) % 16 - 1.5; return [curve(c[0], c[i], t) for i in (1, 2, 3)]
    mix = lambda a, b, k: tuple(x + (y - x) * (k + 1) / 2 for x, y in zip(a, b)); keys = {}
    for i in range(LOOP):
        t = 16 * i / LOOP; k = math.cos(2 * math.pi * (t - 3) / 16)               # +1: right foot in front, -1: left foot in front
        k2 = math.cos(2 * math.pi * (t - 4) / 8); lean = math.sin(2 * math.pi * (t - 3) / 16)   # lowest just after a foot lands; lean over the standing foot
        fr, ur, pr = leg(t - 3); fl, ul, pl = leg(t - 11); late = math.cos(2 * math.pi * (t - 3.8) / 16)
        keys[1 + i] = dict(pelvis=(.01, -.018 * lean, -.040 - .014 * k2), hips=(7 * k, 3, 2.5 * lean), chest=(-13 * k, 6, -3 * lean), head=(0, 3),
                           foot_r=(fr, -.150, ur, pr), foot_l=(fl, .150, ul, pl),
                           lu=mix((-.22, .55, -.80), (.38, .48, -.79), late), lf=mix((.84, -.50, .06), (.92, -.36, .12), late), lt=mix((.02, .04, 1), (.12, 0, 1), late),
                           ru=mix((.30, -.42, -.86), (-.42, -.44, -.80), late), rf=mix((.74, -.12, -.66), (.22, -.36, -.91), late),
                           rw=mix((.70, -.12, -.70), (-.06, -.36, -.93), late), rh=mix((.68, .22, .70), (.90, -.30, -.05), late))
    keys[LOOP + 1] = keys[1]; return keys


GUARD = dict(foot_l=(.225, .165, ANKLE, 0))
CLIPS = {
    'Walk': dict(loop=True, source='w', keys=walk(), wbc2=[1 + round(i * LOOP / 16) for i in range(16)]),
    # Standing: WBC2 holds one frame; ours breathes.
    'Idle': dict(loop=True, source='stand', wbc2=[1], keys={
        1: {}, 29: dict(pelvis=(0, .005, -.018), chest=(0, 9, 0), head=(0, 1), lu=(.17, .55, -.82), lf=(.90, -.42, .07), ru=(-.03, -.54, -.84), rf=(.62, -.36, -.69), rw=(.62, -.36, -.69)), 57: {}}),
    # Sheet f: axe up over the shoulder, step in with the left foot, chop from above, stay bent over it, recover.
    'Attack': dict(loop=False, source='f', step=1.625, hit=8, keys={
        0: {},
        1.3: dict(chest=(-3, 7, 0), ru=(.22, -.50, -.84), rf=(.80, -.22, -.35), rw=(.80, -.22, -.35), rh=(.40, -.05, .90)),
        2.7: dict(pelvis=(-.01, -.01, -.022), hips=(-3, 1, 0), chest=(-9, 4, 0), ru=(.32, -.66, -.55), rf=(.66, -.05, .60), rw=(.80, 0, .50), rh=(-.45, 0, .88)),
        4: dict(pelvis=(-.03, -.025, -.030), hips=(-7, -1, 0), chest=(-16, 0, 0), foot_l=heel(.02, .175, 14), ru=(.22, -.86, -.10), rf=(.24, .05, .95), rw=(.55, .05, .80), rh=(-.84, 0, .54)),
        5.5: dict(pelvis=(-.035, -.045, -.026), hips=(-10, -2, 0), chest=(-20, -3, 0), foot_l=(.075, .170, .215, 8), ru=(.12, -.88, .10), rf=(.12, .10, .98), rw=(.42, .08, .90), rh=(-.90, .02, .42), lu=(.28, .50, -.80), lf=(.92, -.38, .12)),
        6.4: dict(pelvis=(.02, -.03, -.035), hips=(-6, 1, 0), chest=(-12, 1, 0), foot_l=(.19, .167, .175, -8), foot_r=heel(-.05, -.175, 6), ru=(.36, -.78, .32), rf=(.26, .10, .96), rw=(.55, .08, .83), rh=(-.82, .02, .56)),
        7.2: dict(pelvis=(.085, -.005, -.060), hips=(4, 6, 0), chest=(4, 8, 0), foot_r=heel(-.05, -.175, 15), ru=(.74, -.48, .30), rf=(.72, .10, .68), rw=(.92, .06, .36), rh=(-.30, 0, .95), lu=(.02, .60, -.78), lf=(.88, -.45, .08), **GUARD),
        8: dict(pelvis=(.125, .01, -.085), hips=(12, 10, 0), chest=(16, 15, 0), head=(0, 8), foot_r=heel(-.05, -.175, 24), ru=(.84, -.28, -.42), rf=(.86, .06, -.45), rw=(.50, .04, -.86), rh=(.86, 0, .50), lu=(-.22, .76, -.61), lf=(.90, -.24, .04), **GUARD),
        9: dict(pelvis=(.140, .015, -.120), hips=(15, 16, 0), chest=(20, 25, 0), head=(0, 14), foot_r=heel(-.05, -.175, 28), ru=(.56, -.26, -.79), rf=(.62, .08, -.78), rw=(-.22, .05, -.97), rh=(.94, .02, -.34), lu=(-.32, .82, -.48), lf=(.94, -.10, .02), **GUARD),
        11.5: dict(pelvis=(.140, .015, -.125), hips=(15, 17, 0), chest=(20, 26, 0), head=(0, 14), foot_r=heel(-.05, -.175, 28), ru=(.54, -.26, -.80), rf=(.58, .08, -.81), rw=(-.27, .05, -.96), rh=(.92, .02, -.39), lu=(-.33, .82, -.47), lf=(.94, -.09, .02), **GUARD),
        13: dict(pelvis=(.115, .01, -.080), hips=(10, 9, 0), chest=(10, 15, 0), head=(0, 9), foot_r=heel(-.05, -.175, 18), ru=(.48, -.34, -.80), rf=(.72, -.05, -.69), rw=(.36, -.05, -.92), rh=(.93, 0, .36), lu=(-.18, .74, -.65), lf=(.90, -.26, .06), **GUARD),
        14.6: dict(pelvis=(.065, -.01, -.045), hips=(4, 4, 0), chest=(3, 10, 0), head=(0, 5), foot_r=heel(-.05, -.175, 6), foot_l=(.17, .168, .135, 4), ru=(.22, -.44, -.86), rf=(.68, -.22, -.70), rw=(.54, -.24, -.80), rh=(.84, -.05, .54), lu=(.02, .56, -.80)),
        16: {}}),
    # Sheet a: now and then he brings the shield round and knocks the axe against it.
    'IdleShield': dict(loop=False, source='a', step=3.0, keys={
        0: {},
        2: dict(chest=(6, 8, 0), head=(6, 5), lu=(.16, .56, -.81), lf=(.72, -.69, .08), ru=(.16, -.52, -.84), rf=(.66, -.30, -.68), rw=(.66, -.30, -.68), rh=(.78, -.02, .62)),
        4: dict(chest=(4, 9, 0), head=(12, 10), lu=(.12, .60, -.79), lf=(.58, -.81, .06), lt=(.06, .02, 1), ru=(.62, -.62, -.48), rf=(.95, -.12, .0), rw=(.96, -.08, .10), rh=(.02, .25, .96)),
        5.2: dict(chest=(2, 9, 0), head=(12, 11), lu=(.12, .60, -.79), lf=(.58, -.81, .06), lt=(.06, .02, 1), ru=(.76, -.58, -.28), rf=(.98, .02, .16), rw=(.96, .08, .26), rh=(-.10, .55, .83)),
        6: dict(hips=(5, 0, 0), chest=(16, 8, 0), head=(12, 11), lu=(.12, .60, -.79), lf=(.58, -.81, .06), lt=(.02, .02, 1), ru=(.90, -.36, -.25), rf=(.98, .14, .10), rw=(.92, .36, .14), rh=(-.30, .90, .30)),
        6.6: dict(hips=(3, 0, 0), chest=(14, 9, 0), head=(12, 11), lu=(.12, .60, -.79), lf=(.58, -.81, .06), lt=(.05, .02, 1), ru=(.77, -.56, -.30), rf=(.98, .10, .12), rw=(.95, .20, .22), rh=(-.18, .72, .66)),
        7.3: dict(hips=(5, 0, 0), chest=(16, 8, 0), head=(12, 11), lu=(.12, .60, -.79), lf=(.58, -.81, .06), lt=(.02, .02, 1), ru=(.90, -.36, -.25), rf=(.98, .14, .10), rw=(.92, .36, .14), rh=(-.30, .90, .30)),
        9.5: dict(chest=(5, 9, 0), head=(8, 8), lu=(.13, .58, -.80), lf=(.64, -.76, .07), ru=(.36, -.66, -.66), rf=(.86, -.18, -.30), rw=(.86, -.18, -.30), rh=(.34, .10, .93)),
        12: dict(chest=(4, 8, 0), head=(4, 4), lu=(.16, .55, -.82), lf=(.78, -.61, .08), ru=(.12, -.54, -.83), rf=(.68, -.32, -.66), rw=(.68, -.32, -.66), rh=(.74, -.06, .66)),
        15: {}}),
    # Sheet d: arched back with the shield arm thrown up, down on the knees, then on his face. There the gear flies off; ours is one mesh and stays in his hands.
    'Death': dict(loop=False, source='d', step=1.8, settle=9.6, keys={
        0: {},
        1: dict(pelvis=(-.02, 0, -.025), hips=(0, -5, 0), chest=(-6, -6, 0), head=(0, -12), lu=(.55, .55, -.55), lf=(.88, -.10, .45), lt=(-.45, .10, .88), ru=(.10, -.68, -.72), rf=(.74, -.20, -.60), rw=(.74, -.20, -.60), rh=(.60, .15, .75)),
        2.2: dict(pelvis=(-.045, 0, -.035), hips=(-3, -9, 0), chest=(-10, -13, 0), head=(0, -24), foot_l=heel(.02, .175, 8), lu=(.62, .55, .20), lf=(.66, .10, .74), lt=(-.74, .15, .66), ru=(.22, -.84, -.50), rf=(.84, .05, -.45), rw=(.84, .02, -.45), rh=(.40, .25, .85)),
        4: dict(pelvis=(-.055, .0, -.075), hips=(-5, -10, 0), chest=(-12, -16, 0), head=(0, -28), foot_l=heel(-.01, .170, 22), foot_r=heel(-.06, -.170, 24), lu=(.42, .52, .74), lf=(.30, .25, .92), lt=(-.90, .20, .32), ru=(.26, -.86, -.42), rf=(.86, .10, -.38), rw=(.86, .05, -.38), rh=(.32, .22, .88)),
        6: dict(pelvis=(-.02, .0, -.205), hips=(-4, -5, 0), chest=(-10, -14, 0), head=(0, -24), foot_l=(-.17, .165, .185, 68), foot_r=(-.19, -.165, .185, 70), lu=(.40, .52, .75), lf=(.26, .25, .93), lt=(-.92, .20, .28), ru=(.24, -.86, -.44), rf=(.86, .10, -.40), rw=(.86, .05, -.40), rh=(.34, .15, .88)),
        7.2: dict(pelvis=(.03, .0, -.275), hips=(-2, 0, 0), chest=(-6, -8, 0), head=(0, -12), foot_l=(-.23, .16, .170, 80), foot_r=(-.24, -.16, .170, 80), lu=(.55, .52, .65), lf=(.48, .22, .85), lt=(-.80, .30, .50), ru=(.32, -.84, -.42), rf=(.88, .05, -.42), rw=(.88, .02, -.42), rh=(.36, -.30, .85)),
        8.4: dict(pelvis=(.09, .0, -.300), hips=(0, 30, 0), chest=(0, 14, 0), head=(0, 24), foot_l=(-.28, .16, .165, 94), foot_r=(-.29, -.16, .165, 94), lu=(.70, .62, .20), lf=(.80, .45, .20), lt=(-.30, .85, .40), ru=(.42, -.82, -.35), rf=(.86, -.02, -.48), rw=(.86, -.02, -.48), rh=(.38, -.80, .46)),
        9.4: dict(pelvis=(.14, .0, -.385), hips=(0, 66, 0), chest=(0, 12, 0), head=(0, 54), foot_l=(-.34, .16, .165, 114), foot_r=(-.35, -.16, .165, 114), lu=(.62, .76, -.10), lf=(.72, .68, -.08), lt=(-.66, .72, .10), ru=(.40, -.88, -.22), rf=(.96, -.08, -.22), rw=(.96, -.08, -.22), rh=(.08, -.98, .12)),
        10.4: dict(pelvis=(.17, .0, -.440), hips=(0, 92, 0), chest=(0, 3, 0), head=(-14, 74), foot_l=(-.38, .16, .125, 138), foot_r=(-.39, -.16, .125, 138), lu=(.56, .73, -.40), lf=(.68, .73, -.10), lt=(-.75, .66, 0), ru=(.32, -.73, -.62), rf=(.86, -.12, -.60), rw=(.98, -.12, -.14), rh=(-.12, -.99, 0)),
        12: dict(pelvis=(.17, .0, -.440), hips=(0, 101, 0), chest=(0, 1, 0), head=(-20, 80), foot_l=(-.40, .18, .095, 142), foot_r=(-.40, -.17, .095, 142), lu=(.56, .73, -.40), lf=(.68, .73, -.10), lt=(-.75, .66, 0), ru=(.32, -.73, -.62), rf=(.86, -.12, -.60), rw=(.98, -.12, -.14), rh=(-.12, -.99, 0)),
        15: dict(pelvis=(.17, .0, -.440), hips=(0, 101, 0), chest=(0, 1, 0), head=(-20, 80), foot_l=(-.40, .20, .095, 142), foot_r=(-.40, -.18, .095, 142), lu=(.56, .73, -.40), lf=(.68, .73, -.10), lt=(-.75, .66, 0), ru=(.32, -.73, -.62), rf=(.86, -.12, -.60), rw=(.98, -.12, -.14), rh=(-.12, -.99, 0))}),
}
W = lambda f, l, u: Vector((l, -f, u))                                           # (forward, left, up) to Blender


def turn(yaw, pitch, roll=0):
    return Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(pitch), 3, 'X') @ Matrix.Rotation(math.radians(roll), 3, 'Y')


def basis(a, b):
    a = a.normalized(); b = (b - a * b.dot(a)).normalized(); return Matrix((a, b, a.cross(b))).transposed()


def arm_turns(k):
    """World turns of the arm bones of one key pose."""
    L, R, F = W(0, 1, 0), W(0, -1, 0), W(1, 0, 0); lt, rh = W(*k['lt']), W(*k['rh'])
    aim = lambda to, side, rest: basis(W(*to), side) @ basis(rest, F).transposed()
    return {'upperarm_l': aim(k['lu'], lt, L), 'lowerarm_l': aim(k['lf'], lt, L), 'upperarm_r': aim(k['ru'], rh, R), 'lowerarm_r': aim(k['rf'], rh, R), 'hand_r': aim(k['rw'], rh, R)}


def main():
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=src); rig = bpy.data.objects['Armature']; mesh = next(o for o in bpy.data.objects if o.type == 'MESH'); sc = bpy.context.scene; sc.render.fps = FPS
    rig.animation_data_clear()
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    rest = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}; H = {b.name: b.head_local.copy() for b in rig.data.bones}; par = {b['name']: b['parent'] for b in BONES}
    len_ = lambda a, b: (H[b] - H[a]).length
    names = {g.index: g.name for g in mesh.vertex_groups}; part = np.array([d.value for d in mesh.data.attributes['part'].data])
    trunk = np.array([part[v.index] == 0 and sum(g.weight for g in v.groups if names[g.group].startswith(('clavicle', 'upperarm', 'lowerarm', 'hand', 'calf', 'foot', 'ball'))) < .4 for v in mesh.data.vertices])
    acts, info = {}, {}
    for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'
    for name, clip in CLIPS.items():
        step = clip.get('step'); at = (lambda k: 1 + k * step) if step else (lambda k: k)
        keys = {at(k): {**REST, **v} for k, v in clip['keys'].items()}
        for k, v in clip['keys'].items():
            if 'rf' in v and 'rw' not in v: keys[at(k)]['rw'] = v['rf']
        xs = sorted(keys); last = round(xs[-1]); keys[last] = keys.pop(xs[-1]); xs = sorted(keys)
        arms = {x: {b: m.to_quaternion() for b, m in arm_turns(keys[x]).items()} for x in xs}
        for a, b in zip(xs, xs[1:]):
            for n in arms[b]:
                if arms[a][n].dot(arms[b][n]) < 0: arms[b][n].negate()
        act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act; acts[name] = act; prev = {}; lifts = {}

        def solve(f, lift=0):
            g = {c: [curve(xs, [keys[x][c][i] for x in xs], f) for i in range(len(REST[c]))] for c in ('pelvis', 'hips', 'chest', 'head', 'foot_l', 'foot_r')}
            R, P = {'root': Matrix.Identity(3)}, {}
            R['pelvis'] = turn(*g['hips']); P['pelvis'] = H['pelvis'] + W(*g['pelvis']) + Vector((0, 0, lift))
            for i, b in enumerate(('spine_01', 'spine_02', 'spine_03')): R[b] = turn(*(h + c * (i + 1) / 3 for h, c in zip(g['hips'], g['chest'])))
            put = lambda b: P.__setitem__(b, P[par[b]] + R[par[b]] @ (H[b] - H[par[b]]))
            for b in ('spine_01', 'spine_02', 'spine_03'): put(b)
            R['head'] = turn(*g['head']); R['neck_01'] = R['spine_03'].to_quaternion().slerp(R['head'].to_quaternion(), .5).to_matrix()
            for n in arms[xs[0]]: R[n] = Quaternion([curve(xs, [arms[x][n][i] for x in xs], f) for i in range(4)]).normalized().to_matrix()
            R['hand_l'] = R['lowerarm_l']
            for s, o in (('_l', 1), ('_r', -1)):
                up = (R['upperarm' + s] @ W(0, o, 0)).z                          # the shoulder follows a raised arm
                R['clavicle' + s] = R['spine_03'] @ Matrix.Rotation(math.radians(-o * (24 * max(up + .1, 0) - 8 * max(-up - .5, 0))), 3, 'Y')
                put('thigh' + s); fa, fl, fu, fp = g['foot' + s]; a, e = P['thigh' + s], W(fa, fl, fu); w = math.radians(FOOT_OUT * o)
                pole = Matrix.Rotation(math.radians(g['hips'][0] * .5), 3, 'Z') @ W(math.cos(w), math.sin(w), 0)
                pole = pole.lerp(W(.25, .1 * o, -1), min(max((fp - 85) / 25, 0), 1))  # knees point down once he kneels
                la, lb = len_('thigh' + s, 'calf' + s), len_('calf' + s, 'foot' + s); v = e - a; n = min(v.length, (la + lb) * .9985); v.normalize(); q = (pole - v * pole.dot(v)).normalized()
                c = (la * la + n * n - lb * lb) / (2 * la * n); k = a + v * la * c + q * la * math.sqrt(max(1 - c * c, 0)); e = a + v * n; hinge = q.cross(v)
                for b, ch, d in (('thigh', 'calf', k - a), ('calf', 'foot', e - k)):
                    r = (H[ch + s] - H[b + s]).normalized(); R[b + s] = basis(d, hinge) @ basis(r, W(1, 0, 0).cross(r)).transposed()
                P['calf' + s], P['foot' + s] = k, e
                R['foot' + s] = Matrix.Rotation(w, 3, 'Z') @ Matrix.Rotation(math.radians(fp), 3, 'X')
                bend = max(min(fp, 60), 0) * min(max((132 - fp) / 34, 0), 1) * min(max((.27 - fu) / .04, 0), 1)     # toes stay flat while the heel is up
                R['ball' + s] = Matrix.Rotation(w, 3, 'Z') @ Matrix.Rotation(math.radians(fp - bend), 3, 'X')
            for b in BONES:
                n, pa = b['name'], b['parent']; p = rig.pose.bones[n]
                q = (rest[n].inverted() @ (R[pa].inverted() if pa else Matrix.Identity(3)) @ R[n] @ rest[n]).to_quaternion()
                if n in prev and q.dot(prev[n]) < 0: q.negate()
                prev[n] = q; p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=f)
            p = rig.pose.bones['pelvis']; p.location = rest['pelvis'].inverted() @ (P['pelvis'] - H['pelvis']); p.keyframe_insert('location', frame=f)

        for f in range(1, last + 1):
            solve(f)
            if 'settle' not in clip: continue
            for _ in range(2):                                                   # he comes to rest on the ground, never in it
                w = min(max((f - at(clip['settle']) + 3) / 3, 0), 1); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
                co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); low = co[2::3][trunk].min()
                if w or low < -.012: lifts[f] = lifts.get(f, 0) - low * (w if low > 0 else 1); solve(f, lifts[f])
        n = {'w': 16, 'f': 17, 'd': 16, 'a': 16, 'stand': 1}[clip['source']]
        info[name] = dict(frames=[1, last], fps=FPS, loop=clip['loop'], wbc2=clip['source'], wbc2Frames=clip.get('wbc2') or [min(last, round(at(k))) for k in range(n)])
        if 'hit' in clip: info[name]['events'] = {'hit': round(at(clip['hit']))}
        if name == 'Walk': info[name]['strideMetres'] = STRIDE
    rig.animation_data.action = acts['Idle']; sc.frame_start, sc.frame_end = 1, info['Idle']['frames'][1] - 1; sc.frame_set(1)
    json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'dwarf-infantry-clips.blend'), compress=True); print('CLIPS', {k: v['frames'][1] for k, v in info.items()})


main()
