"""Key the clips of the Firebat (T541; method of the Dragon, T510). Why it moves like this: README.md.

blender -b --factory-startup --python-exit-code 1 -P make_clips.py -- <dir of rig/body: aafb.blend> <out dir>
The Giant Bat has the same bones and flies with these clips too (orcs/giant-bat/animation/make_clips.py calls `main`, T671).
Writes firebat-clips.blend and clips.json. In place, 24 fps; it never stands, so the height is in the clips.

Idle, Walk and Run are wing beats written as waves, two beats in a loop, the second one softer. Attack, Death and Burst are a
few keys for each part on its own frames, with smooth curves that do not stop at a key. Parts, degrees and metres:
  at                      pelvis: left, back, up; 0 up = belly on the floor at rest
  body, chest, neck, head front down (+), then roll and turn, on the bone's own axes
  jaw                     open (+)
  ears                    forward (+), spread
  wing_l, wing_r          for arm, forearm, hand, outer arm and finger: raise, nose up, sweep back
"""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Euler, Vector
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools')]
from captured import curve

FPS = 24; tau = 2 * math.pi; sin, cos = math.sin, math.cos; HEIGHT = 2.0
SOFT = {'chest': .5, 'neck': .5, 'head': 1, 'ears': 1.6}                         # Attack, Death, Burst: frames later than keyed
LATE = [0] * 3 + [.5] * 3 + [1] * 3 + [1.6] * 3 + [1.3] * 3                      # the wing follows from the shoulder to the tip
UNDER = -4.0                                                                     # after the burst nothing is left: the body waits below the ground


def spline(xs, ys, x):
    """Natural cubic, at rest at both ends: nothing stops at a key between them."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float); x = min(max(x, xs[0]), xs[-1]); n = len(xs); h = np.diff(xs); A = np.eye(n); b = np.zeros(n); A[0, :2], A[-1, -2:] = (2, 1), (1, 2)
    b[0], b[-1] = 6 * (ys[1] - ys[0]) / h[0] ** 2, -6 * (ys[-1] - ys[-2]) / h[-1] ** 2
    for i in range(1, n - 1): A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; b[i] = 6 * ((ys[i + 1] - ys[i]) / h[i] - (ys[i] - ys[i - 1]) / h[i - 1])
    m = np.linalg.solve(A, b); i = int(np.clip(np.searchsorted(xs, x) - 1, 0, n - 2)); a, c = xs[i + 1] - x, x - xs[i]
    return float((m[i] * a ** 3 + m[i + 1] * c ** 3) / (6 * h[i]) + (ys[i] / h[i] - m[i] * h[i] / 6) * a + (ys[i + 1] / h[i] - m[i + 1] * h[i] / 6) * c)


def wing(arm, fore, hand, outer, finger=(0, 0, 0)): return [*arm, *fore, *hand, *outer, *finger]


def flight(frames, speed, lean, reach, mid, bend, curl, fold, bob, sway, bank, look, soft):
    """A loop of two beats. lean: body and head; reach, mid: of the shoulder; bend: how far the air bends the wing; curl: how far the
    tips close over the back at the top and under the belly at the bottom; fold: hand swept back on the way up; sway: metres it
    flutters off its line; soft: how much weaker the second beat is."""
    def at(w):
        t = tau * 2 * w; a = t - .28 * cos(t) + .28; s = tau * w; big = 1 - soft * (1 - cos(s)) / 2      # a: 0 top, pi bottom; faster down than up
        shut = lambda late: fold * ((1 - sin(a - late)) / 2) ** 1.6; roll = bank * sin(s); air = lambda late: bend * big * sin(a - late); tip = lambda late: curl * big * cos(a - late)
        def side(o): return wing((mid + reach * big * cos(a) - o * roll * .5, -7 * big * sin(a - .2) * reach / 34, 0), (.5 * air(.3) + .45 * tip(.35), 0, -.5 * shut(-.2)), (.8 * air(.6) + .8 * tip(.6), 0, shut(0)),
                                 (-3 + air(1) + tip(.95), 0, .7 * shut(.4)), (.5 * air(1), 0, 0))
        return dict(at=[sway * sin(s) + .3 * sway * sin(2 * s + 1), .2 * bob * sin(a), HEIGHT - bob * big * sin(a - .25) + .5 * sway * sin(s + 2)], body=[lean[0] + 50 * bob * sin(a - .7), roll, 0], chest=[-30 * bob * sin(a - .2), 0, 0],
                    neck=[-lean[0] * .5 - 24 * bob * sin(a - .7), -roll * .3, look * .4 * sin(s - .7)], head=[lean[1] - lean[0] * .5 - 26 * bob * sin(a - .9), -roll * .5, look * .6 * sin(s - .9)], jaw=[0],
                    ears=[-lean[0] + 60 * bob * sin(a - 1.6), 0], wing_l=side(1), wing_r=side(-1))
    return dict(frames=frames, beat=at, speed=speed)


LOOPS = {
    'Idle': flight(54, None, (-8, 6), 23, 7, 6, 13, 8, .05, .05, 5, 20, .30),    # flutters on the spot, looks round
    'Walk': flight(42, 400, (0, 3), 27, 7, 8, 14, 14, .065, .035, 4, 6, .22),    # easy flight
    'Run': flight(38, 580, (6, 2), 34, 2, 8, 26, 18, .08, .015, 2, 0, .08),      # the deep beats of WBC2, at its balance speed
}
IDLE = LOOPS['Idle']['beat'](0)
HIGH = wing((36, 4, 6), (16, 0, 4), (20, 0, 6), (24, 0, 4)); LOW = wing((-30, -4, -4), (-12, 0, 0), (-18, 0, 0), (-22, 0, 0), (4, 0, 0))
KEYS = {
    # As WBC2: wings high with the tips closing, the head goes down and spits while they are up, then one deep beat lifts it back.
    # The dive is ours: its enemies stand on the ground, beside it.
    'Attack': dict(last=34, events={'fire': 12, 'hit': 15, 'fireEnd': 16}, both={
        'at': {6: (0, .16, 2.10), 12: (0, -.26, 1.50), 16: (0, -.24, 1.36), 23: (0, -.06, 1.82), 29: (0, .02, 2.06)},
        'body': {6: (-14, 0, 0), 12: (20, 0, 0), 16: (18, 0, 0), 23: (-14, 0, 0), 29: (-10, 0, 0)}, 'chest': {6: (-6, 0, 0), 12: (8, 0, 0), 16: (6, 0, 0), 24: (-3, 0, 0)},
        'neck': {6: (-20, 0, 0), 11: (14, 0, 0), 16: (12, 0, 0), 23: (4, 0, 0)}, 'head': {6: (14, 0, 0), 11: (-2, 0, 0), 16: (0, 0, 0), 23: (10, 0, 0)}, 'jaw': {7: (3,), 10: (18,), 12: (32,), 16: (26,), 20: (4,), 23: (0,)},
        'ears': {6: (-6, 0), 12: (-30, 0), 17: (-24, 0), 25: (0, 0)},
        'wing': {5: wing((30, 6, 10), (16, 0, 8), (18, 0, 10), (14, 0, 6)), 10: HIGH, 14: wing((29, -2, 2), (13, 0, 0), (8, 0, 0), (6, 0, 0)), 20: LOW, 23: wing((-22, 0, 0), (-10, 0, 0), (-16, 0, 6), (-20, 0, 6)), 29: wing((14, 3, 0), (2, 0, -2), (-6, 0, 8), (-12, 0, 6))}}),
    # Struck: thrown up and over to its left, the wings lose the air and stream up as it drops, the belly hits, the wings come down last.
    'Death': dict(last=50, events={'land': 21}, land=21, both={
        'at': {4: (.02, .10, 2.12), 8: (.06, .16, 2.08), 14: (.10, .18, 1.35), 18: (.12, .17, .55), 21: (.13, .15, .02), 30: (.14, .13, 0), 50: (.14, .13, 0)},
        'body': {4: (-22, 6, 2), 9: (-6, 26, 10), 15: (26, 30, 20), 19: (22, 16, 24), 22: (6, 8, 25), 27: (0, 5, 25), 50: (0, 5, 25)}, 'chest': {4: (-10, 0, 0), 10: (6, 0, 0), 18: (4, 0, 0), 24: (0, 0, 0), 50: (0, 0, 0)},
        'neck': {4: (-18, 0, 0), 9: (6, 4, 6), 17: (-8, 4, 8), 22: (-4, 0, 10), 27: (14, 0, 10), 38: (12, 0, 10), 50: (12, 0, 10)}, 'head': {4: (-16, 0, 0), 9: (12, 6, 8), 17: (-6, 6, 10), 22: (-6, 0, 12), 28: (12, 0, 14), 39: (10, 0, 14), 50: (10, 0, 14)}, 'jaw': {4: (30,), 10: (14,), 20: (24,), 28: (8,), 38: (10,), 50: (10,)},
        'ears': {4: (20, 0), 12: (-24, 0), 21: (-10, 0), 26: (-36, 0), 32: (-30, 0), 50: (-30, 0)},
        'wing_l': {4: wing((26, 4, 0), (10, 0, 0), (8, 0, 0), (8, 0, 0)), 9: wing((24, 0, 8), (12, 0, 10), (12, 0, 14), (12, 0, 10)), 16: wing((36, 0, 8), (16, 0, 10), (18, 0, 16), (18, 0, 12)), 21: wing((32, -8, 8), (14, 0, 10), (14, 0, 14), (14, 0, 10)), 31: wing((-9, -22, 4), (-4, -3, 6), (7, 4, 8), (2, 1, 6)), 50: wing((-9, -22, 4), (-4, -3, 6), (7, 4, 8), (2, 1, 6))},
        'wing_r': {4: wing((20, 4, 4), (6, 0, 4), (6, 0, 6), (6, 0, 4)), 9: wing((10, 0, 12), (6, 0, 14), (10, 0, 20), (10, 0, 12)), 16: wing((32, 0, 10), (14, 0, 14), (18, 0, 20), (18, 0, 14)), 21: wing((34, -4, 10), (14, -4, 12), (16, 0, 16), (14, 0, 12)), 34: wing((-23, -7, 9), (-2, -10, 8), (15, -1, 5), (3, -1, 5), (4, 0, 0)), 50: wing((-23, -7, 9), (-2, -10, 8), (15, -1, 5), (3, -1, 5), (4, 0, 0))}}),
    # The end of WBC2: struck, it shuts itself in its wings, shakes as the fire grows inside, is thrown open and bursts.
    'Burst': dict(last=27, events={'burst': 20}, burst=20, both={
        'at': {4: (.02, .12, 2.12), 9: (.02, .10, 1.92), 14: (.02, .10, 1.98), 20: (.02, .10, 2.16), 27: (.02, .10, 2.2)},
        'body': {4: (-24, 5, 0), 9: (14, 3, 0), 14: (12, 0, 0), 20: (-26, 0, 0), 27: (-26, 0, 0)}, 'chest': {4: (-10, 0, 0), 9: (10, 0, 0), 14: (10, 0, 0), 20: (-14, 0, 0), 27: (-14, 0, 0)},
        'neck': {4: (-18, 0, 0), 9: (24, 0, 0), 14: (24, 0, 0), 20: (-24, 0, 0), 27: (-24, 0, 0)}, 'head': {4: (-16, 0, 0), 9: (20, 0, 0), 14: (18, 0, 0), 20: (-22, 0, 0), 27: (-22, 0, 0)}, 'jaw': {4: (28,), 9: (6,), 14: (8,), 20: (34,), 27: (34,)},
        'ears': {4: (20, 0), 10: (-34, 0), 14: (-30, 0), 20: (16, 0), 27: (16, 0)},
        'wing': {4: wing((30, 4, 4), (12, 0, 2), (10, 0, 2), (8, 0, 0)), 11: wing((-34, -4, -10), (-22, 0, -8), (-34, 0, -6), (-34, 0, -4), (4, 0, 0)), 13: wing((-32, -4, -10), (-20, 0, -8), (-30, 0, -6), (-32, 0, -4), (4, 0, 0)), 20: wing((22, 6, 4), (12, 0, 0), (12, 0, 0), (10, 0, 0)), 27: wing((30, 6, 4), (12, 0, 0), (12, 0, 0), (10, 0, 0))}}),
}


def table(clip):
    """Values of each part on every frame, from keys on its own frames."""
    last = clip['last']; own = dict(clip['both']); res = {}; ends = 'land' in clip or 'burst' in clip
    if 'wing' in own: v = own.pop('wing'); own.update(wing_l=v, wing_r=v)
    own = {c: {1: IDLE[c], **k, **({} if ends else {last: IDLE[c]})} for c, k in own.items()}
    land = clip.get('land', 1e9); down = lambda f: min(max((f - land + 4) / 6, 0), 1)                       # on the ground nothing swings past its key
    path = lambda xs, ys, f: spline(xs, ys, f) * (1 - down(f)) + (curve(xs, ys, f) * down(f) if down(f) else 0)
    for f in range(1, last + 1):
        ramp = max(min((f - 1) / 6, (last - f) / 6, 1), 0)
        res[f] = {c: [path(list(t), [v[i] for v in t.values()], f - (LATE[i] if c[:4] == 'wing' else SOFT.get(c, 0)) * ramp) for i in range(len(IDLE[c]))] for c, t in own.items()}
        res[f]['jaw'][0] = max(res[f]['jaw'][0], 0)
        if 'burst' in clip:
            grow = min(max((f - 7) / 8, 0), 1) * (f < clip['burst'])                                        # it shakes more and more until it goes
            res[f]['body'][1] += 5 * grow * (-1) ** f; res[f]['at'][0] += .012 * grow * (-1) ** f
            if f > clip['burst']: res[f]['at'][2] = UNDER
    return res


def turns(k):
    """Turns of each bone about its own axes."""
    r = {'pelvis': k['body'], 'spine_01': k['chest'], 'neck_01': k['neck'], 'head': k['head'], 'jaw': (k['jaw'][0], 0, 0)}
    for s, o in (('l', 1), ('r', -1)):
        r[f'ear_{s}'] = (k['ears'][0], 0, k['ears'][1] * o)
        for i in range(5): x, y, z = k['wing_' + s][3 * i:3 * i + 3]; r[f'wing_{s}_0{i + 1}'] = (x, -y * o, z * o)
    return r


def main(blend='aafb.blend', unit='firebat', loops=LOOPS, keys=KEYS):
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=os.path.join(src, blend))
    rig, sc = bpy.data.objects['Armature'], bpy.context.scene; mesh = next(o for o in bpy.data.objects if o.type == 'MESH'); sc.render.fps = FPS; rig.animation_data_create(); info = {}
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
    for name in (*loops, *keys):
        act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data.action = act; loop = name in loops; clip = loops[name] if loop else keys[name]
        last = clip['frames'] + 1 if loop else clip['last']; states = {f: clip['beat']((f - 1) / (last - 1)) for f in range(1, last + 1)} if loop else table(clip); prev = {}
        for f, k in states.items(): key(f, k, prev)
        if 'land' in clip:                                                       # from the impact on it lies on the ground, after one small bounce; the frames before take a growing part of that
            land = clip['land']; off = {f: -.005 - lowest(f) + .05 * max(0, sin(math.pi * (f - land) / 6)) * (f < land + 6) for f in states if f >= land}
            off.update({f: max(off[land] * max(0, (f - land + 8) / 8) ** 2, -.005 - lowest(f)) for f in states if f < land}); print('MOVED', {f: round(float(u) * 100, 1) for f, u in off.items() if f > land - 10})
            for f, k in states.items(): k['at'][2] += off[f]
            prev = {}; [key(f, k, prev) for f, k in states.items()]
        info[name] = dict(frames=[1, last], fps=FPS, loop=loop, **({'flySpeed': clip['speed']} if clip.get('speed') else {}), **({'events': clip['events']} if 'events' in clip else {}))
    rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_start, sc.frame_end = info['Idle']['frames'][0], info['Idle']['frames'][1] - 1; sc.frame_set(1)
    json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f'{unit}-clips.blend'), compress=True); print('CLIPS', info)


if __name__ == '__main__': main()
