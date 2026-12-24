"""Key the clips of the Dwarf Infantry after the WBC2 unit ADIX (T179).

Walk and Death take body and legs from motion capture instead (T182).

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


class Mocap:
    """Captured motion (art/pipeline/tools/mocap.py) on this body: turns as they are, travel scaled by the leg."""
    def __init__(self, *files, mix=0, frames=None, reach=1, sway=1, lift=1):
        self.d = [json.load(open(os.path.join(HERE, '../../../../pipeline/mocap', f + '.json'))) for f in files]; d = self.d[0]; self.mix, self.reach, self.sway, self.lift = mix, reach, sway, lift
        self.loop, self.n = d['loop'], len(d['turns']); self.frames = frames or self.n; self.stride = d.get('stride', 0) * LEG * reach

    def __call__(self, f):
        """Turns by bone name, and travel (metres) of pelvis, foot_l and foot_r at frame f of the clip."""
        x = (f - 1) / self.frames * self.n; i = int(x); w = x - i; i, j = (i % self.n, (i + 1) % self.n) if self.loop else (min(i, self.n - 1), min(i + 1, self.n - 1)); turns, move = {}, {}
        for k, b in enumerate(self.d[0]['bones']):
            q = [Quaternion(d['turns'][i][k * 4:k * 4 + 4]).slerp(Quaternion(d['turns'][j][k * 4:k * 4 + 4]), w) for d in self.d]
            turns[b] = q[0].slerp(q[1], self.mix) if len(q) > 1 and not b.startswith(('pelvis', 'thigh', 'calf', 'foot', 'ball')) else q[0]
        for k in ('pelvis', 'foot_l', 'foot_r'):
            v = Vector(self.d[0][k][i]).lerp(Vector(self.d[0][k][j]), w) * LEG; v.y *= self.reach; v.x *= self.sway if k == 'pelvis' else 1; v.z *= 1 if k == 'pelvis' else self.lift; move[k] = v
        return turns, move


LEG = .532                                                                       # hip to ankle of this body, straight
WALK = Mocap('heavyset-walk', 'swing-shoulders-walk', mix=.4, frames=24, reach=1.12, sway=1.5, lift=1.7)
FALL = Mocap('fall-back')


GUARD = dict(foot_l=(.225, .165, ANKLE, 0))
CLIPS = {
    # A strong, heavy man's walk with swinging shoulders, captured. The shield arm keeps its guard and turns with the chest.
    'Walk': dict(loop=True, source='w', mocap=WALK, arms='r', keys={k: dict(lu=(.10, .56, -.82), lf=(.88, -.44, .08), lt=(.08, .02, 1)) for k in (1, WALK.frames + 1)}, wbc2=[1 + round(i * WALK.frames / 16) for i in range(16)]),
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
    # Not the WBC2 fall, where the gear flies off: hit, sinks, sits down and falls on his back, captured. The arms are keyed so that axe and shield stay in his hands and end flat on the ground.
    'Death': dict(loop=False, source='d', settle=25, mocap=FALL, ease=7, wbc2=[1 + round(i * 41 / 15) for i in range(16)], keys={
        1: {},
        5: dict(lu=(.30, .62, -.72), lf=(.72, -.10, .68), lt=(-.55, .15, .80), ru=(.10, -.68, -.72), rf=(.74, -.30, -.60), rh=(.60, .10, .75)),
        12: dict(lu=(.20, .72, -.66), lf=(.80, .30, .10), lt=(-.10, .10, 1), ru=(-.05, -.66, -.75), rf=(.42, -.50, -.76), rh=(.86, -.20, .30)),
        19: dict(lu=(.62, .70, .10), lf=(.62, .52, .58), lt=(-.62, .10, .76), ru=(.45, -.86, .05), rf=(.55, -.62, .55), rh=(-.20, -.50, .84)),
        24: dict(lu=(.15, .95, .25), lf=(.05, .85, .52), lt=(-.95, .02, .20), ru=(.0, -.95, .28), rf=(-.10, -.85, .50), rh=(-.80, -.30, .50)),
        28: dict(lu=(-.22, .94, -.26), lf=(-.26, .96, -.10), lt=(-.96, -.26, 0), ru=(-.32, -.88, -.36), rf=(-.48, -.84, -.24), rh=(-.84, .50, -.10)),
        42: dict(lu=(-.22, .94, -.26), lf=(-.26, .96, -.10), lt=(-.96, -.26, 0), ru=(-.32, -.88, -.36), rf=(-.48, -.84, -.24), rh=(-.84, .50, -.10))}),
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


MIDDLE = ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head')


def main():
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=src); rig = bpy.data.objects['Armature']; mesh = next(o for o in bpy.data.objects if o.type == 'MESH'); sc = bpy.context.scene; sc.render.fps = FPS
    rig.animation_data_clear()
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    rest = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}; H = {b.name: b.head_local.copy() for b in rig.data.bones}; par = {b['name']: b['parent'] for b in BONES}
    len_ = lambda a, b: (H[b] - H[a]).length
    names = {g.index: g.name for g in mesh.vertex_groups}; part = np.array([d.value for d in mesh.data.attributes['part'].data])
    trunk = np.array([part[v.index] == 0 and sum(g.weight for g in v.groups if names[g.group].startswith(('clavicle', 'upperarm', 'lowerarm', 'hand', 'calf', 'foot', 'ball'))) < .4 for v in mesh.data.vertices])
    sole = {s: np.array([any(names[g.group] in ('foot' + s, 'ball' + s) and g.weight > .5 for g in v.groups) for v in mesh.data.vertices]) for s in ('_l', '_r')}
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

        source, soles = clip.get('mocap'), {}

        def solve(f, lift=0):
            m, move = source(f) if source else ({}, {}); have = 0 if not m else min((f - 1) / clip['ease'], 1) if 'ease' in clip else 1; have = have * have * (3 - 2 * have)
            to = lambda b, r: r.to_quaternion().slerp(m[b], have).to_matrix() if m else r
            g = {c: [curve(xs, [keys[x][c][i] for x in xs], f) for i in range(len(REST[c]))] for c in ('pelvis', 'hips', 'chest', 'head', 'foot_l', 'foot_r')}
            R, P = {'root': Matrix.Identity(3)}, {}
            R['pelvis'] = turn(*g['hips']); P['pelvis'] = H['pelvis'] + W(*g['pelvis']).lerp(move.get('pelvis', Vector()), have) + Vector((0, 0, lift))
            for i, b in enumerate(('spine_01', 'spine_02', 'spine_03')): R[b] = turn(*(h + c * (i + 1) / 3 for h, c in zip(g['hips'], g['chest'])))
            for b in MIDDLE[:4]: R[b] = to(b, R[b])
            put = lambda b: P.__setitem__(b, P[par[b]] + R[par[b]] @ (H[b] - H[par[b]]))
            for b in ('spine_01', 'spine_02', 'spine_03'): put(b)
            R['head'] = turn(*g['head']); R['neck_01'] = R['spine_03'].to_quaternion().slerp(R['head'].to_quaternion(), .5).to_matrix()
            for b in MIDDLE[4:]: R[b] = to(b, R[b])
            for n in arms[xs[0]]: R[n] = Quaternion([curve(xs, [arms[x][n][i] for x in xs], f) for i in range(4)]).normalized().to_matrix()
            if 'arms' in clip:                                                   # the axe arm swings as captured, the shield arm rides on the chest
                y = R['spine_03'] @ W(1, 0, 0); ride = Matrix.Rotation(.85 * math.atan2(y.x, -y.y), 3, 'Z')
                for n in ('upperarm_l', 'lowerarm_l'): R[n] = ride @ R[n]
                out, aside = Matrix.Rotation(math.radians(16), 3, 'Y'), Matrix.Rotation(math.radians(-30), 3, 'Z')          # clear of the wide coat
                R['upperarm_r'] = out @ m['upperarm_r'].to_matrix(); R['lowerarm_r'] = aside @ out @ m['lowerarm_r'].to_matrix(); R['hand_r'] = aside @ out @ m['lowerarm_r'].slerp(m['hand_r'], .4).to_matrix()
            R['hand_l'] = R['lowerarm_l']
            for s, o in (('_l', 1), ('_r', -1)):
                up = (R['upperarm' + s] @ W(0, o, 0)).z                          # the shoulder follows a raised arm
                R['clavicle' + s] = R['spine_03'] @ Matrix.Rotation(math.radians(-o * (24 * max(up + .1, 0) - 8 * max(-up - .5, 0))), 3, 'Y')
                if m: R['clavicle' + s] = to('clavicle' + s, R['clavicle' + s])
                put('thigh' + s); fa, fl, fu, fp = g['foot' + s]; a, e = P['thigh' + s], W(fa, fl, fu); w = math.radians(FOOT_OUT * o)
                pole = Matrix.Rotation(math.radians(g['hips'][0] * .5), 3, 'Z') @ W(math.cos(w), math.sin(w), 0)
                pole = pole.lerp(W(.25, .1 * o, -1), min(max((fp - 85) / 25, 0), 1))  # knees point down once he kneels
                if m:
                    e = e.lerp(H['foot' + s] + move['foot' + s], have) + Vector((0, 0, soles.get((f, s), 0) * have)); knee = m['thigh' + s] @ W(1, 0, 0); pole = pole.lerp(knee, have)
                la, lb = len_('thigh' + s, 'calf' + s), len_('calf' + s, 'foot' + s); v = e - a; n = min(v.length, (la + lb) * .9985); v.normalize(); q = (pole - v * pole.dot(v)).normalized()
                c = (la * la + n * n - lb * lb) / (2 * la * n); k = a + v * la * c + q * la * math.sqrt(max(1 - c * c, 0)); e = a + v * n; hinge = q.cross(v)
                for b, ch, d in (('thigh', 'calf', k - a), ('calf', 'foot', e - k)):
                    r = (H[ch + s] - H[b + s]).normalized(); R[b + s] = basis(d, hinge) @ basis(r, W(1, 0, 0).cross(r)).transposed()
                P['calf' + s], P['foot' + s] = k, e
                R['foot' + s] = Matrix.Rotation(w, 3, 'Z') @ Matrix.Rotation(math.radians(fp), 3, 'X')
                bend = max(min(fp, 60), 0) * min(max((132 - fp) / 34, 0), 1) * min(max((.27 - fu) / .04, 0), 1)     # toes stay flat while the heel is up
                R['ball' + s] = Matrix.Rotation(w, 3, 'Z') @ Matrix.Rotation(math.radians(fp - bend), 3, 'X')
                for b in ('foot' + s, 'ball' + s): R[b] = to(b, R[b])
            for b in BONES:
                n, pa = b['name'], b['parent']; p = rig.pose.bones[n]
                q = (rest[n].inverted() @ (R[pa].inverted() if pa else Matrix.Identity(3)) @ R[n] @ rest[n]).to_quaternion()
                if n in prev and q.dot(prev[n]) < 0: q.negate()
                prev[n] = q; p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=f)
            p = rig.pose.bones['pelvis']; p.location = rest['pelvis'].inverted() @ (P['pelvis'] - H['pelvis']); p.keyframe_insert('location', frame=f)

        def body():
            m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); return co.reshape(-1, 3)

        if source:                                                               # soles on the ground: down when that foot carries him, never below
            low, feet, planted = {}, {}, set()
            for f in range(1, last + 1):
                solve(f); bpy.context.scene.frame_set(f); co = body()
                for s in ('_l', '_r'): feet[f, s] = co[sole[s]]; low[f, s] = co[sole[s], 2].min()
            for (f, s), z in low.items():
                i, j = (f, f + 1) if f < last else (1, 2); v = feet[f, s][:, 2].argmin(); step = feet[j, s][v, 1] - feet[i, s][v, 1]          # of the point that touches
                down = clip['loop'] and abs(step - source.stride / (last - 1)) < .35 * source.stride / (last - 1)
                if down: planted.add((f, s))
                soles[f, s] = -z if down else max((.008 if clip['loop'] else 0) - z, 0)
            if clip['loop']:
                for s in ('_l', '_r'):
                    v = [soles[f, s] for f in range(1, last)]
                    for i in range(last - 1): soles[i + 1, s] = v[i] if (i + 1, s) in planted else max(v[i] if v[i] > 0 else -low[i + 1, s], .25 * v[i - 1] + .5 * v[i] + .25 * v[(i + 1) % (last - 1)])
                    soles[last, s] = soles[1, s]
        for f in range(1, last + 1):
            solve(f)
            if 'settle' not in clip: continue
            for _ in range(2):                                                   # he comes to rest on the ground, never in it
                w = min(max((f - at(clip['settle']) + 3) / 3, 0), 1); low = body()[trunk, 2].min()
                if w or low < -.012: lifts[f] = lifts.get(f, 0) - low * (w if low > 0 else 1); solve(f, lifts[f])
        n = {'w': 16, 'f': 17, 'd': 16, 'a': 16, 'stand': 1}[clip['source']]
        info[name] = dict(frames=[1, last], fps=FPS, loop=clip['loop'], wbc2=clip['source'], wbc2Frames=clip.get('wbc2') or [min(last, round(at(k))) for k in range(n)])
        if source: info[name]['motion'] = [d['credit'] for d in source.d]
        if 'hit' in clip: info[name]['events'] = {'hit': round(at(clip['hit']))}
        if name == 'Walk': info[name]['strideMetres'] = round(source.stride, 3)
    rig.animation_data.action = acts['Idle']; sc.frame_start, sc.frame_end = 1, info['Idle']['frames'][1] - 1; sc.frame_set(1)
    json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'dwarf-infantry-clips.blend'), compress=True); print('CLIPS', {k: v['frames'][1] for k, v in info.items()})


main()
