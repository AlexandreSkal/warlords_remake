"""Key the clips of the Dwarf Berserker after the WBC2 unit ADJX (T242).

blender -b --python-exit-code 1 -P make_clips.py -- <dir with dwarf-berserker.blend of rig/body> <out dir>
Walk and Jog take body and legs from motion capture, bent forward and turned further by the
keys; everything else is a table of key poses, numbered in frames. Legs are solved with IK.

Space: (forward, left, up) in metres, unit in place at the origin. Degrees:
  pelvis    offset from rest; hips, chest: (yaw, pitch, roll); yaw + turns to the left (right
            shoulder forward), pitch + leans forward; chest adds to hips (to the capture in Walk and Jog)
  head      (yaw, pitch, roll) in the world
  foot_*    ankle position and pitch (+ = toes down)
  l*, r*    arms by direction, as (forward, outward, up), so both sides read the same: u = upper arm,
            f = forearm with fist and blade, t = where the spikes look. The wrist never bends: the
            blade is fixed to the forearm and runs beside the fist.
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

FPS, FOOT_OUT, ANKLE, LEG = 24, 9, .100, .527                                     # LEG: hip to ankle, straight
BALL, DROP = .117, .070                                                          # from the ankle to the ball of the foot: ahead, down


def arm(s, u, f, t):
    return {s + 'u': u, s + 'f': f, s + 't': t}


def heel(forward, left, pitch):
    """Ankle of a planted foot whose heel lifts: the ball of the foot stays where it is."""
    a = math.radians(pitch); return forward + BALL - (BALL * math.cos(a) - DROP * math.sin(a)), left, ANKLE - DROP + BALL * math.sin(a) + DROP * math.cos(a), pitch


# As WBC2 stands: hunched, right foot ahead, both blades low in front, the left one further out
REST = dict(pelvis=(-.030, 0, -.062), hips=(-3, 11, 0), chest=(-10, 27, 0), head=(-2, 14, 0), foot_l=(-.115, .230, ANKLE, 0), foot_r=(.105, -.225, ANKLE, 0), shoulders=(6, 6, 0, 0),
            **arm('l', (.50, .55, -.67), (.84, .06, -.54), (.10, 1, .10)), **arm('r', (.22, .55, -.80), (.66, .08, -.75), (.10, 1, .10)))
HANG = {**arm('l', (.10, .52, -.85), (.36, .16, -.92), (.05, 1, .10)), **arm('r', (.10, .52, -.85), (.36, .16, -.92), (.05, 1, .10))}


def strides(ahead, mid, back, turn, lean, last, head):
    """Arms and chest over one captured loop that begins with the right foot ahead: left blade ahead, then the right one."""
    half = lambda a, b, yaw: dict(chest=(yaw, lean, 0), head=(0, head, 0), **arm('l', *a), **arm('r', *b)); q = last / 4
    return {1: half(ahead, back, -turn), 1 + q: half(mid, mid, 0), 1 + 2 * q: half(back, ahead, turn), 1 + 3 * q: half(mid, mid, 0), 1 + last: half(ahead, back, -turn)}


# The captured walk and run of the Dwarf Infantry and the Dwarven Smith (same skeleton); the walk with longer steps, at his balance speed
WALK = Mocap(LEG, 'heavyset-walk', 'swing-shoulders-walk', mix=.4, frames=21, reach=1.28, sway=1.5, lift=1.7, head=9)
JOG = Mocap(LEG, 'angry-run', 'swing-shoulders-run', mix=.5, frames=15, reach=1.095, sway=1.3, lift=1.1, head=8.5)
for m in (WALK, JOG): m.start = min(range(m.n), key=lambda i, d=m.d[0]: d['foot_r'][i][1] - d['foot_l'][i][1])          # right foot farthest ahead

ACROSS_L = arm('l', (.80, .02, -.18), (.10, -1, .06), (1, .10, 0))
OUT_L = arm('l', (.30, .93, -.14), (.30, .93, -.18), (-.95, .30, .05))
LOW_L = arm('l', (.05, .72, -.69), (.60, .42, -.68), (-.30, .95, .10))
ACROSS_R = arm('r', (.66, .04, -.72), (.62, -.74, -.24), (.75, .64, 0))
HIT = dict(pelvis=(.060, -.010, -.090), hips=(4, 14, 0), chest=(8, 24, 0), head=(2, 14, 0), foot_l=heel(-.115, .230, 22), shoulders=(-4, 24, 0, 4), **LOW_L, **arm('r', (.88, .24, -.30), (.99, .06, -.02), (-.05, 1, -.10)))
BACK = dict(pelvis=(-.030, -.020, -.035), hips=(-14, 0, 0), chest=(-30, 4, 0), head=(-4, 6, 0), shoulders=(10, -16, 0, 12), **LOW_L, **arm('r', (-.12, .96, .20), (-.12, .80, .58), (-.98, -.10, -.05)))
UP = dict(pelvis=(-.010, 0, -.018), hips=(-2, 0, 0), chest=(-4, 0, 0), head=(0, 2, 0))
FLAT = dict(pelvis=(-.46, 0, -.50), hips=(0, -88, 0), chest=(0, -2, 0), head=(0, -84, 0), foot_l=(.075, .20, .11, -72), foot_r=(.06, -.19, .11, -76), shoulders=(0, 0, 14, 14),
            **arm('l', (-.68, .68, -.26), (-.95, .26, -.16), (.26, .96, 0)), **arm('r', (-.60, .75, -.26), (-.97, .16, -.16), (.16, .98, 0)))
CLIPS = {
    # Sheet w: bent low, long steps, the shoulders swing far and one blade after the other comes ahead.
    'Walk': dict(loop=True, source='w', mocap=WALK, grip=.42, keys=strides(((.76, .42, -.50), (.90, .10, -.42), (.05, 1, .10)), ((.12, .62, -.78), (.46, .22, -.86), (.05, 1, .12)), ((-.52, .56, -.65), (-.10, .34, -.93), (-.15, 1, .20)), 16, 24, 21, 12)),
    # The charge, ours: WBC2 has only the walk (T189).
    'Jog': dict(loop=True, source='own', mocap=JOG, grip=.25, keys=strides(((.70, .50, -.50), (.93, -.02, .20), (.05, 1, 0)), ((.05, .70, -.71), (.72, .16, -.60), (.05, 1, .10)), ((-.66, .58, -.48), (.30, .34, -.89), (-.10, 1, .20)), 12, 14, 15, 10)),
    # Standing: WBC2 holds one frame; ours breathes, the blades rise and sink a little.
    'Idle': dict(loop=True, source='stand', keys={
        1: {}, 27: dict(pelvis=(-.030, 0, -.072), hips=(-3, 12, 0), chest=(-10, 30, 0), head=(-2, 14, 0), shoulders=(6, 6, 2, 2), **arm('l', (.50, .58, -.64), (.85, .07, -.50), (.10, 1, .10)), **arm('r', (.22, .58, -.77), (.68, .09, -.71), (.10, 1, .10))), 53: {}}),
    # Sheet f, both feet stay: backhand with the left blade, backhand with the right one (the hit of WBC2, 14 of 25), and the right one comes back across.
    'Attack': dict(loop=False, source='f', hit=22, keys={
        1: {},
        5: dict(pelvis=(-.020, 0, -.050), hips=(-6, 6, 0), chest=(-20, 14, 0), head=(-2, 8, 0), shoulders=(18, 0, 0, 0), **arm('l', (.72, .30, -.45), (.66, -.70, -.10), (.72, .68, .05)), **arm('r', (.02, .58, -.80), (.58, .14, -.78), (.05, 1, .10))),
        9: dict(pelvis=(-.030, -.010, -.045), hips=(-10, 3, 0), chest=(-28, 10, 0), head=(0, 6, 0), shoulders=(28, -6, 0, 0), **ACROSS_L, **arm('r', (-.18, .60, -.78), (.48, .18, -.85), (0, 1, .10))),
        12: dict(pelvis=(.015, 0, -.060), hips=(-2, 9, 0), chest=(-4, 18, 0), head=(0, 10, 0), shoulders=(20, 4, 0, 0), **arm('l', (.88, .40, -.18), (.97, .22, -.05), (-.20, 1, 0)), **arm('r', (.10, .52, -.84), (.68, -.08, -.72), (.15, 1, .05))),
        14.5: dict(pelvis=(.020, 0, -.072), hips=(6, 12, 0), chest=(16, 24, 0), head=(2, 13, 0), shoulders=(-4, 14, 0, 0), **OUT_L, **arm('r', (.42, .28, -.86), (.74, -.46, -.48), (.50, .86, 0))),
        18: dict(pelvis=(.005, .010, -.085), hips=(8, 14, 0), chest=(24, 28, 0), head=(2, 15, 0), shoulders=(-8, 24, 0, 0), **arm('l', (.10, .86, -.50), (.45, .72, -.53), (-.60, .80, .10)), **ACROSS_R),
        20: dict(pelvis=(.015, .010, -.090), hips=(8, 15, 0), chest=(22, 28, 0), head=(2, 15, 0), foot_l=heel(-.115, .230, 10), shoulders=(-8, 26, 0, 0), **LOW_L, **arm('r', (.74, .06, -.62), (.76, -.62, -.18), (.62, .78, 0))),
        22: HIT,
        24.5: dict(pelvis=(.040, -.010, -.070), hips=(-4, 8, 0), chest=(-12, 14, 0), head=(0, 10, 0), foot_l=heel(-.115, .230, 14), shoulders=(4, 4, 0, 6), **LOW_L, **arm('r', (.52, .84, -.08), (.55, .82, .14), (-.82, .56, -.05))),
        28: BACK, 30: {**BACK, 'pelvis': (-.034, -.020, -.037), 'chest': (-32, 2, 0)},
        33: dict(pelvis=(.020, -.005, -.060), hips=(-2, 9, 0), chest=(-4, 18, 0), head=(0, 11, 0), foot_l=heel(-.115, .230, 10), shoulders=(2, 10, 0, 6), **LOW_L, **arm('r', (.72, .68, .02), (.93, .30, .20), (-.30, .95, 0))),
        36: dict(pelvis=(.025, .005, -.080), hips=(6, 14, 0), chest=(20, 26, 0), head=(2, 14, 0), foot_l=heel(-.115, .230, 12), shoulders=(0, 24, 0, 0), **arm('l', (.10, .72, -.69), (.62, .40, -.68), (-.20, .97, .10)), **arm('r', (.82, .02, -.40), (.70, -.70, -.12), (.70, .70, 0))),
        39.5: dict(pelvis=(.005, 0, -.066), hips=(1, 11, 0), chest=(5, 24, 0), head=(0, 12, 0), foot_l=heel(-.115, .230, 4), shoulders=(4, 14, 0, 0), **arm('l', (.36, .62, -.70), (.77, .18, -.61), (0, 1, .10)), **arm('r', (.50, .28, -.80), (.78, -.26, -.56), (.32, .94, .05))),
        44: {}}),
    # Sheet a: rises to his full height with the blades apart, strikes them together in front of his belly, looks round and sinks back.
    'IdleClash': dict(loop=False, source='a', keys={
        1: {}, 11: dict(**UP, **HANG), 22: dict(**{**UP, 'head': (6, 1, 0), 'pelvis': (-.012, 0, -.012)}, **HANG),
        27: dict(pelvis=(-.010, 0, -.030), hips=(-1, 2, 0), chest=(-2, 2, 0), head=(0, 4, 0), shoulders=(0, 0, 0, 0), **arm('l', (.22, .74, -.62), (.70, .40, -.58), (-.30, .95, .10)), **arm('r', (.22, .74, -.62), (.70, .40, -.58), (-.30, .95, .10))),
        30: dict(pelvis=(-.005, 0, -.045), hips=(0, 5, 0), chest=(0, 11, 0), head=(0, 12, 0), shoulders=(14, 14, 0, 0), **arm('l', (.60, .42, -.66), (.62, -.78, .02), (.78, .62, .05)), **arm('r', (.60, .42, -.66), (.62, -.78, -.12), (.78, .62, -.05))),
        32: dict(pelvis=(-.005, 0, -.042), hips=(0, 4, 0), chest=(0, 9, 0), head=(0, 11, 0), shoulders=(12, 12, 0, 0), **arm('l', (.56, .50, -.66), (.70, -.70, .06), (.70, .70, .05)), **arm('r', (.56, .50, -.66), (.70, -.70, -.18), (.70, .70, -.05))),
        38: dict(**{**UP, 'chest': (-2, -4, 0)}, **arm('l', (.10, .72, -.67), (.56, .42, -.70), (-.30, .95, .10)), **arm('r', (.10, .72, -.67), (.56, .42, -.70), (-.30, .95, .10))),
        46: dict(**{**UP, 'head': (-24, 2, 0)}, **HANG), 54: dict(**{**UP, 'head': (18, 3, 0)}, **HANG), 66: {}}),
    # Sheet d: thrown back off his feet, the arms fly up and over his head, he lands on his back, the knees come up once more and he lies still.
    'Death': dict(loop=False, source='d', settle=18, limp=True, keys={
        1: {},
        4: dict(pelvis=(-.060, 0, -.060), hips=(0, -8, 0), chest=(-2, -6, 0), head=(0, -10, 0), shoulders=(10, 10, 6, 6), **arm('l', (.74, .62, -.05), (.95, .25, .10), (-.20, 1, 0)), **arm('r', (.66, .62, -.35), (.95, .25, -.10), (-.20, 1, 0))),
        8: dict(pelvis=(-.200, 0, -.130), hips=(0, -30, 0), chest=(0, -14, 0), head=(0, -34, 0), foot_l=(-.115, .195, .105, -6), foot_r=(.110, -.190, .110, -20), shoulders=(0, 0, 12, 12), **arm('l', (.42, .68, .60), (.62, .20, .75), (-.15, 1, 0)), **arm('r', (.55, .74, .35), (.72, .20, .66), (-.15, 1, 0))),
        12: dict(pelvis=(-.350, 0, -.290), hips=(0, -58, 0), chest=(0, -8, 0), head=(0, -44, 0), foot_l=(-.08, .195, .14, -30), foot_r=(.120, -.190, .20, -46), shoulders=(0, 0, 16, 16), **arm('l', (.05, .70, .72), (-.05, .22, .97), (0, 1, 0)), **arm('r', (.15, .74, .66), (.10, .20, .97), (0, 1, 0))),
        16: dict(pelvis=(-.440, 0, -.460), hips=(0, -82, 0), chest=(0, 2, 0), head=(0, -64, 0), foot_l=(-.02, .200, .20, -62), foot_r=(.060, -.190, .30, -70), shoulders=(0, 0, 16, 16), **arm('l', (-.48, .72, .50), (-.62, .24, .74), (0, 1, 0)), **arm('r', (-.38, .78, .50), (-.54, .20, .82), (0, 1, 0))),
        20: {**FLAT, 'foot_l': (.02, .20, .12, -70), 'foot_r': (.03, -.19, .16, -76)},
        25: {**FLAT, 'head': (0, -76, 0), 'foot_l': (-.07, .20, .28, -84), 'foot_r': (-.09, -.19, .37, -92), **arm('l', (-.70, .68, .12), (-.90, .24, .34), (.26, .96, 0)), **arm('r', (-.62, .76, .10), (-.94, .16, .28), (.16, .98, 0))},
        30: FLAT, 32: {**FLAT, 'foot_l': (.065, .20, .125, -74)}, 34: FLAT, 44: FLAT}),
}
W = lambda f, l, u: Vector((l, -f, u))                                           # (forward, left, up) to Blender
SIDES = (('_l', 1), ('_r', -1))
MIDDLE = ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head')
smooth = lambda t: (lambda t: t * t * (3 - 2 * t))(min(max(t, 0), 1))


def turn(yaw, pitch, roll=0):
    return Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(pitch), 3, 'X') @ Matrix.Rotation(math.radians(roll), 3, 'Y')


def path(keys, xs, value):
    """Turns along the keys, as four curves without sign jumps."""
    q = [value(keys[x]).to_quaternion() for x in xs]
    for a, b in zip(q, q[1:]):
        if a.dot(b) < 0: b.negate()
    return lambda f: Quaternion([curve(xs, [k[i] for k in q], f) for i in range(4)]).normalized().to_matrix()


def main():
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'dwarf-berserker.blend')); rig = bpy.data.objects['Armature']; mesh = bpy.data.objects['DwarfBerserker']; sc = bpy.context.scene; sc.render.fps = FPS
    rig.animation_data_clear()
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    rest = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}; H = {b.name: b.head_local.copy() for b in rig.data.bones}; par = {b['name']: b['parent'] for b in BONES}
    names = {g.index: g.name for g in mesh.vertex_groups}; num = lambda k: np.array([d.value for d in mesh.data.attributes[k].data]); part, cloth = num('part'), num('cloth')      # 0 body, 1 helmet, 2 left and 3 right blade
    share = lambda v, *k: sum(g.weight for g in v.groups if names[g.group].startswith(k))
    trunk = np.array([part[v.index] < 2 and cloth[v.index] not in (1, 3) and share(v, 'clavicle', 'upperarm', 'lowerarm', 'hand', 'calf', 'foot', 'ball') < .4 for v in mesh.data.vertices])
    sole = {s: np.array([share(v, 'foot' + s, 'ball' + s) > .5 for v in mesh.data.vertices]) for s, _ in SIDES}; blade = {'_l': part == 2, '_r': part == 3}; info = {}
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
        keys = {k: {**REST, **v} for k, v in clip['keys'].items()}; xs = sorted(keys); last = xs[-1]; source, soles, lifts, raised, prev, rolls = clip.get('mocap'), {}, {}, {}, {}, {}
        act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act
        side = lambda v, o: Vector((v[1] * o, -v[0], v[2]))                      # (forward, outward, up) to Blender
        fore = {s: path(keys, xs, lambda k, s=s, o=o: basis(side(k[s[1] + 'f'], o), side(k[s[1] + 't'], o)) @ basis((o, 0, 0), (0, 0, 1)).transposed()) for s, o in SIDES}      # at rest the arm points outward, its spikes up

        def solve(f, lift=0, up={}):
            k = {c: [curve(xs, [keys[x][c][i] for x in xs], f) for i in range(len(REST[c]))] for c in REST}; m, move = source(f) if source else ({}, {})
            R, P = {'root': Matrix.Identity(3)}, {}; put = lambda b: P.__setitem__(b, P[par[b]] + R[par[b]] @ (H[b] - H[par[b]]))
            P['pelvis'] = H['pelvis'] + (move['pelvis'] if m else W(*k['pelvis'])) + Vector((0, 0, lift)); R['pelvis'] = m['pelvis'].to_matrix() if m else turn(*k['hips'])
            for i, b in enumerate(MIDDLE[1:4]): R[b] = turn(*(c * (i + 1) / 3 for c in k['chest'])) @ m[b].to_matrix() if m else turn(*(h + c * (i + 1) / 3 for h, c in zip(k['hips'], k['chest'])))
            R['head'] = m['head'].to_matrix() if m else turn(*k['head']); R['neck_01'] = R['spine_03'].to_quaternion().slerp(R['head'].to_quaternion(), .5).to_matrix()
            for b in MIDDLE[1:]: put(b)
            for (s, o), ahead, high in zip(SIDES, k['shoulders'][:2], k['shoulders'][2:]):
                R['clavicle' + s] = R['spine_03'] @ Matrix.Rotation(math.radians(-o * ahead), 3, 'Z') @ Matrix.Rotation(math.radians(-o * high), 3, 'Y')
                put('clavicle' + s); put('upperarm' + s); put('thigh' + s); w = math.radians(FOOT_OUT * o); fa, fl, fu, fp = k['foot' + s]
                if m:
                    legs(R, P, s, H['foot' + s] + move['foot' + s] + Vector((0, 0, soles.get((f, s), 0))), m['thigh' + s] @ W(1, 0, 0))
                    for b in ('foot' + s, 'ball' + s): R[b] = m[b].to_matrix()
                else:
                    pole = Matrix.Rotation(math.radians(k['hips'][0] * .5), 3, 'Z') @ W(math.cos(w), math.sin(w), 0)
                    if clip.get('limp'): pole = pole.lerp(R['pelvis'] @ W(1, .15 * o, 0), smooth(-fp / 30))              # off the ground the knees point where his belly does
                    legs(R, P, s, W(fa, fl, fu), pole)
                    for b, a in (('foot', fp), ('ball', min(fp, 0))): R[b + s] = Matrix.Rotation(w, 3, 'Z') @ Matrix.Rotation(math.radians(a), 3, 'X')      # toes stay flat while the heel is up
                # forearm as keyed; the upper arm points where it is told and takes half of the roll between shoulder and forearm
                low = fore[s](f); out = Vector((o, 0, 0)); u = side(k[s[1] + 'u'], o).normalized(); d = low @ out
                if up.get(s): low = d.rotation_difference((d + Vector((0, 0, up[s]))).normalized()).to_matrix() @ low; d = low @ out
                held = R['clavicle' + s]; swing = (held @ out).rotation_difference(u).to_matrix() @ held
                q = (low @ (u.rotation_difference(d).to_matrix() @ swing).inverted()).to_quaternion(); roll = 2 * math.atan2(Vector((q.x, q.y, q.z)).dot(d), q.w)
                roll -= 2 * math.pi * round((roll - rolls.get(s, 0)) / (2 * math.pi)); rolls[s] = roll; span[s] = min(span[s][0], roll), max(span[s][1], roll)
                R['upperarm' + s] = Matrix.Rotation(roll * .5, 3, u) @ swing; R['lowerarm' + s] = R['hand' + s] = low
            for b in BONES:
                n, pa = b['name'], b['parent']; p = rig.pose.bones[n]
                q = (rest[n].inverted() @ (R[pa].inverted() if pa else Matrix.Identity(3)) @ R[n] @ rest[n]).to_quaternion()
                if n in prev and q.dot(prev[n]) < 0: q.negate()
                prev[n] = q; p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=f)
            p = rig.pose.bones['pelvis']; p.location = rest['pelvis'].inverted() @ (P['pelvis'] - H['pelvis']); p.keyframe_insert('location', frame=f)

        span = {s: (9, -9) for s, _ in SIDES}
        if source:                                                               # soles on the ground: down when that foot carries him, never below
            low, feet = {}, {}
            for f in range(1, last + 1):
                solve(f); sc.frame_set(f); co = body()
                for s, _ in SIDES: feet[f, s] = co[sole[s]]; low[f, s] = co[sole[s], 2].min()
            soles.update(plant(low, feet, last, True, source.stride, clip.get('grip', .35)))
        rolls.clear()
        for f in range(1, last + 1):
            solve(f)
            if 'settle' not in clip: continue
            for _ in range(4):                                                   # body and blades come to rest on the ground, never in it
                w = min(max((f - clip['settle'] + 3) / 3, 0), 1); co = body(); low = co[trunk, 2].min()
                if w or low < 0: lifts[f] = lifts.get(f, 0) - low * (w if low > 0 else 1)
                for s, _ in SIDES:
                    b = co[blade[s], 2].min()
                    if b < .003: raised[f, s] = raised.get((f, s), 0) + (.003 - b) / .45
                solve(f, lifts.get(f, 0), {s: raised.get((f, s), 0) for s, _ in SIDES})
        print('CLIP', name, last, 'roll of the arms', {s: [round(math.degrees(x)) for x in v] for s, v in span.items()})
        n = {'w': 24, 'f': 25, 'a': 24, 'd': 14, 'stand': 1, 'own': 0}[clip['source']]
        info[name] = dict(frames=[1, last], fps=FPS, loop=clip['loop'], wbc2=clip['source'], wbc2Frames=[1 + round(i * (last - 1) / (n if clip['loop'] else n - 1)) for i in range(n)])
        if source: info[name].update(motion=[d['credit'] for d in source.d], strideMetres=round(source.stride, 3))
        if 'hit' in clip: info[name]['events'] = {'hit': clip['hit']}
    info['Death']['wbc2Frames'] = [1, 4, 8, 11, 13, 16, 18, 20, 21, 23, 25, 27, 30, 34]
    rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_start, sc.frame_end = 1, info['Idle']['frames'][1] - 1; sc.frame_set(1)
    json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'dwarf-berserker-clips.blend'), compress=True)


main()
