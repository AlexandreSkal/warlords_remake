"""Key the five clips of the Dragon (T510; method of the Eagle, T355). Why it moves like this: README.md.

blender -b --factory-startup --python-exit-code 1 -P make_clips.py -- <dir of rig/body: aadr.blend> <out dir>
Writes dragon-clips.blend and clips.json. In place, 24 fps; it never stands, so the height is in the clips.

Idle, Walk and Run are wing beats written as waves, two beats in a loop, the second one softer. Attack and Death are a few
keys for each part on its own frames, with smooth curves that do not stop at a key. Parts, degrees and metres:
  at                         pelvis: left, back, up; 0 up = claws of the hind feet on the floor at rest
  body, chest, neck, nape, head   front down (+), then roll and turn, on the bone's own axes; nape is neck_02
  jaw                        open (+)
  tail                       the three bones up (+) or down (-), then to the left (+), shared by the three
  fore_l.., hind_l..         three bones each; + goes back
  wing_l, wing_r             for arm, hand, outer front finger and the three fingers that cross the skin: raise, nose up, sweep back
"""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools')]
from captured import curve

FPS = 24; tau = 2 * math.pi; sin, cos = math.sin, math.cos; HEIGHT = 2.0
FORE, HIND = (22, 34, 22), (28, 14, 30)                                          # legs back under the belly, as in WBC2
SOFT = {'chest': .8, 'neck': .6, 'nape': 1.2, 'head': 1.6, 'tail': 2, 'fore_l': 1, 'fore_r': 1.5, 'hind_l': 1.5, 'hind_r': 2}      # Attack, Death: frames later than keyed
LATE = [0] * 3 + [.8] * 3 + [1.8] * 3 + [1.4] * 3 + [1.2] * 3 + [1] * 3          # the wing follows from the shoulder to the tip


def spline(xs, ys, x):
    """Natural cubic, at rest at both ends: nothing stops at a key between them."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float); x = min(max(x, xs[0]), xs[-1]); n = len(xs); h = np.diff(xs); A = np.eye(n); b = np.zeros(n); A[0, :2], A[-1, -2:] = (2, 1), (1, 2)
    b[0], b[-1] = 6 * (ys[1] - ys[0]) / h[0] ** 2, -6 * (ys[-1] - ys[-2]) / h[-1] ** 2
    for i in range(1, n - 1): A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; b[i] = 6 * ((ys[i + 1] - ys[i]) / h[i] - (ys[i] - ys[i - 1]) / h[i - 1])
    m = np.linalg.solve(A, b); i = int(np.clip(np.searchsorted(xs, x) - 1, 0, n - 2)); a, c = xs[i + 1] - x, x - xs[i]
    return float((m[i] * a ** 3 + m[i + 1] * c ** 3) / (6 * h[i]) + (ys[i] / h[i] - m[i] * h[i] / 6) * a + (ys[i + 1] / h[i] - m[i + 1] * h[i] / 6) * c)


def wing(arm, hand, outer, slack=0):
    """One wing: the fingers that cross the skin follow from the hand, the one beside the thigh gives way most. slack: more of it."""
    turn = arm[0] + hand[0]; way = hand[2] + arm[2] * .3
    return [*arm, *hand, *outer, -.10 * turn, 0, -.15 * way, -.08 * turn, 0, -.45 * way, -.20 * turn + slack, 0, -.85 * way]


def flight(frames, speed, lean, reach, mid, bend, curl, droop, fold, bob, bank, look, soft):
    """A loop of two beats. lean: body and head; reach, mid: of the shoulder; bend: how far the air bends the wing; curl: how far
    the tips go on past the arm at both ends; droop: how far they hang at the bottom; fold: hand swept back on the way up; soft: how much weaker the second beat is."""
    def at(w):
        t = tau * 2 * w; a = t - .28 * cos(t) + .28; s = tau * w; big = 1 - soft * (1 - cos(s)) / 2      # a: 0 top, pi bottom; faster down than up
        shut = lambda late: fold * ((1 - sin(a - late)) / 2) ** 1.6; roll = bank * sin(s); air = lambda late: bend * big * sin(a - late); tip = lambda late: curl * big * cos(a - late) - droop * big * ((1 - cos(a - late)) / 2) ** 3
        def side(o): return wing((mid + reach * big * cos(a) - o * roll * .5, -7 * big * sin(a - .2) * reach / 34, 0), (-4 + .6 * air(.4) + tip(.45), 0, shut(-.1)), (-6 + air(.8) + tip(.9), 0, shut(.3)), .5 * droop * ((1 - cos(a - .6)) / 2) ** 2)
        legs = lambda base, late: [x + y * bob * sin(a - late - .5 * i) for i, (x, y) in enumerate(zip(base, (25, 40, 45)))]; wag = lambda late: 5 * sin(s - late)
        return dict(at=[.02 * bank * sin(s), .25 * bob * sin(a), HEIGHT - bob * big * sin(a - .25)], body=[lean[0] + 26 * bob * sin(a - .7), roll, 0], chest=[-18 * bob * sin(a - .2), 0, 0],
                    neck=[-lean[0] * .5 - 22 * bob * sin(a - .6), -roll * .3, look * .3 * sin(s - .6)], nape=[14 * bob * sin(a - 1.1), 0, look * .35 * sin(s - .8)], head=[lean[1] - lean[0] * .5 - 6 * bob * sin(a - 1.2), -roll * .5, look * .35 * sin(s - 1)], jaw=[0],
                    tail=[-1 - 30 * bob * cos(a - .5), -1 - 45 * bob * cos(a - 1.1), -1 - 55 * bob * cos(a - 1.7), wag(.9)],
                    fore_l=legs(FORE, 1.3), fore_r=legs(FORE, 1.6), hind_l=legs(HIND, 1.5), hind_r=legs(HIND, 1.8), wing_l=side(1), wing_r=side(-1))
    return dict(frames=frames, beat=at, speed=speed)


LOOPS = {
    'Idle': flight(96, None, (-3, 3), 14, 5, 6, 3, 0, 2, .06, 4, 22, .35),          # rides the air with slow shallow beats, looks round
    'Walk': flight(72, 400, (0, 2), 25, 7, 8, 8, 6, 5, .10, 3, 8, .22),             # easy flight
    'Run': flight(52, 580, (4, 2), 38, 9, 9, 14, 16, 9, .14, 1.5, 0, .08),           # the deep beats of WBC2, at its balance speed
}
IDLE = LOOPS['Idle']['beat'](0)
KEYS = {
    # Draws breath with the wings back and high, throws them forward, flat to the enemy, and the neck goes down with the fire.
    'Attack': dict(last=44, events={'fire': 18, 'hit': 21, 'fireEnd': 37}, mouth=dict(at=(0, -1.05, 2.66), to=(0, -8, .35), up=23, full=(17, 37), fades=(7, 6)), both={
        'at': {7: (0, .10, 1.96), 13: (0, .26, 2.16), 19: (0, 0, 2.08), 25: (0, .02, 2.02), 32: (0, .04, 2.05), 38: (0, .02, 1.98)},
        'body': {7: (-7, 0, 0), 13: (-15, 0, 0), 19: (-9, 0, 0), 26: (-13, 0, 0), 32: (-12, 0, 0), 39: (-6, 0, 0)}, 'chest': {7: (-3, 0, 0), 13: (-8, 0, 0), 19: (6, 0, 0), 26: (5, 0, 0), 32: (4, 0, 0), 39: (0, 0, 0)},
        'neck': {7: (-14, 0, 0), 13: (-29, 0, 0), 18: (24, 0, 2), 22: (30, 0, 5), 27: (28, 0, -4), 32: (26, 0, 0), 38: (6, 0, 0)}, 'nape': {7: (4, 0, 0), 13: (16, 0, 0), 18: (14, 0, 1), 22: (16, 0, 4), 27: (16, 0, -4), 32: (14, 0, 0), 38: (4, 0, 0)},
        'head': {7: (8, 0, 0), 13: (32, 0, 0), 18: (2, 0, 1), 22: (-2, 0, 5), 27: (0, 0, -6), 32: (0, 0, 0), 38: (4, 0, 0)}, 'jaw': {8: (0,), 13: (7,), 16: (20,), 18: (32,), 25: (31,), 36: (31,), 40: (8,), 43: (0,)},
        'tail': {7: (-4, -5, -5, 2), 13: (-10, -14, -16, 0), 20: (-4, -14, -22, -2), 27: (-8, -12, -16, 2), 34: (-3, -5, -8, 0)},
        'fore': {7: (26, 38, 24), 13: (34, 44, 26), 19: (-8, 12, 10), 26: (-6, 12, 8), 32: (0, 16, 12), 39: (18, 32, 22)}, 'hind': {7: (30, 16, 30), 13: (36, 20, 32), 19: (6, 8, 16), 26: (8, 8, 18), 32: (12, 10, 22), 39: (26, 14, 30)},
        'wing': {6: wing((2, 0, 3), (-7, 0, 3), (-8, 0, 2)), 13: wing((40, 8, 18), (14, 0, 16), (-6, 0, 10)), 17: wing((30, -4, 2), (13, -3, -9), (3, 0, -4)), 21: wing((17, -20, -4), (8, -9, -17), (-6, 0, -6)),
                 26: wing((13, -20, -3), (6, -8, -14), (-3, 0, -5)), 32: wing((14, -14, -2), (4, -5, -9), (-4, 0, -3)), 39: wing((-6, -1, 0), (-9, 0, 0), (-8, 0, 1))}}),
    # Struck: thrown up and over to its right, the wings lose the air and stream up as it drops, the chest hits, the wings come down last.
    'Death': dict(last=66, events={'land': 30}, land=30, both={
        'at': {6: (.02, .14, 2.12), 10: (-.05, .22, 2.10), 17: (-.10, .26, 1.55), 24: (-.13, .22, .62), 30: (-.14, .16, -.40), 66: (-.14, .12, -.44)},
        'body': {6: (-14, -5, -1), 11: (-10, -16, -5), 18: (14, -22, -10), 25: (20, -12, -13), 30: (7, -4, -14), 35: (-1, 0, -14), 39: (0, 0, -14), 66: (0, 0, -14)}, 'chest': {6: (-7, 0, 0), 12: (4, 0, 0), 24: (4, 0, 0), 32: (0, 0, 0), 66: (0, 0, 0)},
        'neck': {7: (-22, 0, 0), 13: (-6, -4, -6), 22: (-14, -4, -8), 30: (-8, 0, -10), 36: (14, 0, -12), 41: (12, 0, -12), 66: (12, 0, -12)}, 'nape': {7: (-10, 0, 0), 13: (6, -4, -6), 22: (-8, -4, -8), 30: (-8, 0, -10), 37: (12, 0, -14), 42: (10, 0, -14), 66: (10, 0, -14)},
        'head': {5: (-6, 0, 0), 12: (16, -6, -6), 22: (4, -8, -8), 30: (4, -8, -10), 38: (-8, -13, -12), 44: (-6, -14, -12), 66: (-6, -14, -12)}, 'jaw': {5: (30,), 12: (16,), 22: (24,), 31: (22,), 39: (6,), 46: (8,), 66: (8,)},
        'tail': {5: (-8, -12, -14, -3), 14: (8, 12, 14, 4), 24: (14, 16, 18, 6), 31: (10, 14, 18, 7), 38: (3, 2, 0, 8), 66: (3, 2, 0, 8)},
        'fore': {5: (4, 14, 10), 12: (28, 30, 20), 22: (46, 20, 14), 29: (76, 8, 10), 34: (78, 6, 10), 66: (78, 6, 10)}, 'hind': {5: (10, 8, 16), 12: (34, 16, 26), 22: (56, 8, 18), 29: (80, 2, 10), 34: (82, 0, 10), 66: (82, 0, 10)},
        'wing_l': {5: wing((30, 4, 0), (8, 0, 0), (4, 0, 4)), 12: wing((30, 2, 6), (10, 0, 8), (6, 0, 12)), 21: wing((44, 0, 8), (14, 0, 10), (8, 0, 16)), 30: wing((38, 0, 8), (12, 0, 8), (8, 0, 14)), 41: wing((3, 0, 6), (-3, 0, 4), (0, 0, 10)), 66: wing((3, 0, 6), (-3, 0, 4), (0, 0, 10))},
        'wing_r': {5: wing((24, 4, 0), (4, 0, 2), (2, 0, 4)), 12: wing((14, 2, 10), (4, 0, 14), (4, 0, 18)), 21: wing((38, 0, 12), (14, 0, 18), (8, 0, 22)), 30: wing((42, 0, 12), (14, 0, 18), (8, 0, 22)), 44: wing((3, 0, 10), (-3, 0, 14), (0, 0, 18)), 66: wing((3, 0, 10), (-3, 0, 14), (0, 0, 18))}}),
}


def table(clip):
    """Values of each part on every frame, from keys on its own frames."""
    last = clip['last']; own = dict(clip['both']); res = {}
    for k in ('wing', 'fore', 'hind'):
        if k in own: v = own.pop(k); own.update({k + '_l': v, k + '_r': v})
    own = {c: {1: IDLE[c], **k, **({} if 'land' in clip else {last: IDLE[c]})} for c, k in own.items()}
    land = clip.get('land', 1e9); down = lambda f: min(max((f - land + 4) / 6, 0), 1)                       # on the ground nothing swings past its key
    path = lambda xs, ys, f: spline(xs, ys, f) * (1 - down(f)) + (curve(xs, ys, f) * down(f) if down(f) else 0)
    for f in range(1, last + 1):
        ramp = max(min((f - 1) / 6, (last - f) / 6, 1), 0)
        res[f] = {c: [path(list(t), [v[i] for v in t.values()], f - (LATE[i] if c[:4] == 'wing' else SOFT.get(c, 0)) * ramp) for i in range(len(IDLE[c]))] for c, t in own.items()}
        res[f]['jaw'][0] = max(res[f]['jaw'][0], 0)
    return res


def turns(k):
    """Turns of each bone about its own axes."""
    r = {'pelvis': k['body'], 'spine_01': k['chest'], 'neck_01': k['neck'], 'neck_02': k['nape'], 'head': k['head'], 'jaw': (k['jaw'][0], 0, 0), **{f'tail_0{i + 1}': (k['tail'][i], 0, -k['tail'][3]) for i in range(3)}}
    for s, o in (('l', 1), ('r', -1)):
        for part, names in (('fore_', ('upperarm', 'lowerarm', 'hand')), ('hind_', ('thigh', 'calf', 'foot'))): r.update({f'{b}_{s}': (a, 0, 0) for b, a in zip(names, k[part + s])})
        for i in range(6): x, y, z = k['wing_' + s][3 * i:3 * i + 3]; r[f'wing_{s}_0{i + 1}'] = (x, -y * o, z * o)
    return r


def hold(rig, m, f):
    """While the fire pours the corner of the mouth stays at one place and the head looks along the jet, whatever the body does, as
    a bird holds its head (T586). `m`: that place, what the fire strikes, how far the skull
    looks over it so that the jet runs midway between the jaws, the frames it holds, and how it comes and goes."""
    (a, b), (early, late) = m['full'], m['fades']; part = min(max(min((f - a + early) / early, (b + late - f) / late), 0), 1); part = part * part * (3 - 2 * part)
    if not part: return
    bones = rig.pose.bones; at, to = Vector(m['at']), Vector(m['to']); names = ('neck_01', 'neck_02', 'head'); was = {n: bones[n].rotation_quaternion.copy() for n in names}
    def turn(n, q):
        o = bones[n]; p = o.matrix.translation.copy(); o.matrix = Matrix.Translation(p) @ q.to_matrix().to_4x4() @ Matrix.Translation(-p) @ o.matrix; bpy.context.view_layer.update()
    bpy.context.view_layer.update()
    for _ in range(30):                                                          # the joint before the head turns least at a time, so the neck bends as one
        for n, share in (('neck_02', .5), ('neck_01', .8)):
            o = bones[n].matrix.translation; turn(n, Quaternion().slerp((bones['jaw'].head - o).rotation_difference(at - o), share))
        head = bones['head'].matrix.to_quaternion(); look = (to - bones['jaw'].head).normalized(); side = look.cross(Vector((0, 0, 1))).normalized(); look = Quaternion(side, math.radians(m['up'])) @ look
        want = Matrix((-side, -look, -look.cross(side))).transposed().to_quaternion(); turn('head', want @ head.inverted())
        if (bones['jaw'].head - at).length < .002: break
    for n in names:
        q = was[n].slerp(bones[n].rotation_quaternion if was[n].dot(bones[n].rotation_quaternion) > 0 else -bones[n].rotation_quaternion, part); o = bones[n]; o.rotation_quaternion = q; o.location = (0, 0, 0); o.scale = (1, 1, 1); o.keyframe_insert('rotation_quaternion', frame=f)


def main():
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'aadr.blend'))
    rig, mesh, sc = bpy.data.objects['Armature'], bpy.data.objects['Dragon'], bpy.context.scene; sc.render.fps = FPS; rig.animation_data_create(); info = {}
    for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'
    def key(f, k, prev):
        t = turns(k)
        for b in rig.pose.bones:
            q = Euler([math.radians(a) for a in t.get(b.name, (0, 0, 0))]).to_quaternion()
            if b.name in prev and q.dot(prev[b.name]) < 0: q.negate()
            prev[b.name] = q; b.rotation_quaternion = q; b.keyframe_insert('rotation_quaternion', frame=f)
        p = rig.pose.bones['pelvis']; p.location = Vector(k['at']); p.keyframe_insert('location', frame=f)
    def lowest(f):
        sc.frame_set(f); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); return co[2::3].min()
    for name in ('Idle', 'Walk', 'Run', 'Attack', 'Death'):
        act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data.action = act; loop = name in LOOPS; clip = LOOPS[name] if loop else KEYS[name]
        last = clip['frames'] + 1 if loop else clip['last']; states = {f: clip['beat']((f - 1) / (last - 1)) for f in range(1, last + 1)} if loop else table(clip); prev = {}
        for f, k in states.items(): key(f, k, prev)
        if 'mouth' in clip:
            for f in states: sc.frame_set(f); hold(rig, clip['mouth'], f)
        if 'land' in clip:                                                       # from the impact on it lies on the ground, after one small bounce; the frames before take a growing part of that
            land = clip['land']; off = {f: -.005 - lowest(f) + .06 * max(0, sin(math.pi * (f - land) / 7)) * (f < land + 7) for f in states if f >= land}
            off.update({f: max(off[land] * max(0, (f - land + 10) / 10) ** 2, -.005 - lowest(f)) for f in states if f < land}); print('MOVED', {f: round(float(u) * 100, 1) for f, u in off.items() if f > land - 10})
            for f, k in states.items(): k['at'][2] += off[f]
            prev = {}; [key(f, k, prev) for f, k in states.items()]
        info[name] = dict(frames=[1, last], fps=FPS, loop=loop, **({'flySpeed': clip['speed']} if clip.get('speed') else {}), **({'events': clip['events']} if 'events' in clip else {}))
    rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_start, sc.frame_end = info['Idle']['frames'][0], info['Idle']['frames'][1] - 1; sc.frame_set(1)
    json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'dragon-clips.blend'), compress=True); print('CLIPS', info)


main()
