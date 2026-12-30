"""Key the five clips of the Griffon (T509). Why it moves like this: README.md. Method from the Eagle (../../aaeg/animation).

blender -b --factory-startup --python-exit-code 1 -P make_clips.py -- <dir of rig/body: griffon.blend> <out dir>
Writes griffon-clips.blend and clips.json. In place, 24 fps; it never stands, so the height is in the clips.
The Pegasus imports this file with its own LOOPS and KEYS (../../../humans/pegasus/animation, T607).

Idle, Walk and Run are wing beats written as waves, two beats in a loop, the second one softer. Attack and Death are a few
keys for each part on its own frames, with smooth curves that do not stop at a key. Parts, degrees and metres:
  at                    pelvis: left, back, up; 0 up = paws on the floor at rest
  body, waist, chest, neck, head   front down (+), then roll and turn, on the bone's own axes
  jaw                   opens the beak (+)
  tail                  three joints, + lifts it back and up from hanging, then swing to its left (+) of all three
  arm_l, arm_r          front leg: upper, lower, paw, + goes back; then out to its own side (+)
  leg_l, leg_r          hind leg: thigh, calf, foot, paw; + goes back
  wing_l, wing_r        for shoulder, elbow, wrist and tip feathers: raise, nose up, sweep back
"""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Euler, Vector
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools')]
from captured import curve

FPS = 24; tau = 2 * math.pi; sin, cos = math.sin, math.cos; HEIGHT = 2.0
FLYING = (-58, 26, 16, 3), (34, 20, 14, 34)                                       # front legs ahead, a little bent; hind legs trailing
HANGING = (-50, 34, 20, 3), (10, 30, 0, 24)                                      # looser, under the body
SOFT = {'at': 0, 'body': 0, 'waist': .5, 'chest': .8, 'neck': 1, 'head': 1.4, 'jaw': 0, 'tail': 2, 'arm_l': 0, 'arm_r': 0, 'leg_l': 1.2, 'leg_r': 1.6, 'wing_l': 0, 'wing_r': 0}      # Attack, Death: frames later than keyed
LATE = [0] * 3 + [.6] * 3 + [1.3] * 3 + [2.2] * 3                                # the wing follows from the shoulder to the tip


def spline(xs, ys, x):
    """Natural cubic, at rest at both ends: nothing stops at a key between them."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float); x = min(max(x, xs[0]), xs[-1]); n = len(xs); h = np.diff(xs); A = np.eye(n); b = np.zeros(n); A[0, :2], A[-1, -2:] = (2, 1), (1, 2)
    b[0], b[-1] = 6 * (ys[1] - ys[0]) / h[0] ** 2, -6 * (ys[-1] - ys[-2]) / h[-1] ** 2
    for i in range(1, n - 1): A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; b[i] = 6 * ((ys[i + 1] - ys[i]) / h[i] - (ys[i] - ys[i - 1]) / h[i - 1])
    m = np.linalg.solve(A, b); i = int(np.clip(np.searchsorted(xs, x) - 1, 0, n - 2)); a, c = xs[i + 1] - x, x - xs[i]
    return float((m[i] * a ** 3 + m[i + 1] * c ** 3) / (6 * h[i]) + (ys[i] / h[i] - m[i] * h[i] / 6) * a + (ys[i + 1] / h[i] - m[i + 1] * h[i] / 6) * c)


def flight(frames, speed, legs, lean, reach, mid, bend, fold, bob, stream, swing, paddle, bank, look, soft):
    """A loop of two beats. legs: front, hind; lean: body and head; reach, mid: of the shoulder; bend: how far the air bends the wing; fold: 0 to 1, on the way up;
    stream: the three joints of the tail; swing: of the tail, side to side; paddle: of the legs; soft: how much weaker the second beat is."""
    def at(w):
        t = tau * 2 * w; a = t - .28 * cos(t) + .28; s = tau * w; big = 1 - soft * (1 - cos(s)) / 2      # a: 0 top, pi bottom; faster down than up
        shut = lambda late: fold * ((1 - sin(a - late)) / 2) ** 1.6; roll = bank * sin(s)
        def wing(side):
            air = lambda late: bend * big * sin(a - late)
            return [mid + reach * big * cos(a) - side * roll * .5, -7 * big * sin(a - .2) * reach / 34 + 3, 5 * shut(-.3) - 2,
                    -3 + .8 * air(.4) + .16 * reach * big * cos(a - .5), 0, -12 * shut(-.2),
                    -4 + 1.1 * air(.8) + .16 * reach * big * cos(a - .8), 0, 26 * shut(.1),
                    4 + 1.4 * air(1.2) + .14 * reach * big * cos(a - 1.1), 0, 10 * shut(.5)]
        up = bob * big * sin(a - .25)
        def arm(o): return [legs[0][0] + 60 * bob * sin(a - 1.1) + o * paddle * sin(s), legs[0][1] + 90 * bob * sin(a - 1.6) - o * paddle * .8 * sin(s - .7), legs[0][2] + 70 * bob * sin(a - 2.1) - o * paddle * .6 * sin(s - 1.2), legs[0][3]]
        def leg(o): return [x + y * bob * sin(a - z) - o * p * paddle * sin(s - q) for x, y, z, p, q in zip(legs[1], (50, 70, 60, 50), (1.3, 1.8, 2.3, 2.6), (.8, 1, .7, .5), (.4, 1, 1.5, 1.9))]
        return dict(at=[.012 * bank * sin(s), .24 * bob * sin(a), HEIGHT - up], body=[lean[0] + 30 * bob * sin(a - .7), roll, 0], waist=[14 * bob * sin(a - 1), 0, 0], chest=[-26 * bob * sin(a - .2), 0, 0],
                    neck=[-lean[0] * .4 - 10 * bob * sin(a - .7), -roll * .3, look * .4 * sin(s - .7)], head=[lean[1] - lean[0] * .4 - 14 * bob * sin(a - .8), -roll * .5, look * .6 * sin(s - .9)], jaw=[0],
                    tail=[stream[0] + 60 * bob * sin(a - 1.4), stream[1] + 80 * bob * sin(a - 2.2), stream[2] + 90 * bob * sin(a - 3), swing * sin(s - .6), swing * sin(s - 1.4), swing * sin(s - 2.2)],
                    arm_l=arm(1), arm_r=arm(-1), leg_l=leg(1), leg_r=leg(-1), wing_l=wing(1), wing_r=wing(-1))
    return dict(frames=frames, beat=at, speed=speed)


LOOPS = {
    'Idle': flight(84, None, HANGING, (-4, 4), 13, 5, 5, .15, .045, (38, 20, 16), 7, 5, 3, 13, .3),       # hangs in the air on shallow beats, tail hanging and swinging, looks round
    'Walk': flight(66, 380, FLYING, (1, 3), 22, 6, 8, .35, .06, (48, 20, 6), 4, 5, 2, 5, .22),          # easy flight
    'Run': flight(44, 570, FLYING, (6, 2), 32, 6, 11, .6, .08, (56, 20, 4), 3, 8, 1, 0, .10),           # deep beats, tail straight behind, at its balance speed
}
IDLE = LOOPS['Idle']['beat'](0)
def wings(*w): return [x for part in w for x in part]
BRAKE = wings((16, 8, -3), (6, 3, 0), (0, 0, 2), (0, 0, 0)); DOWN = wings((-10, -5, -3), (-6, 0, 0), (-5, 0, 0), (4, 0, 0)); LOW = wings((-22, -6, -4), (-9, 0, 0), (-7, 0, 0), (4, 0, 0))
FALLEN = wings((-38, -6, 4), (-3.7, 0, -4), (-4, 0, 14), (3, 0, 4)); LAID = wings((-12, -6, 9), (-2, 0, -9), (-4, 0, 24), (3, 0, 8))
KEYS = {
    # Drops on the enemy and strikes with the left paw, then harder with the right one, beak open, a wing beat under each; climbs back.
    'Attack': dict(last=32, events={'swipe': 10, 'hit': 17}, both={
        'at': {5: (0, .10, 1.86), 10: (0, -.22, .98), 13: (0, -.24, .86), 17: (0, -.44, .60), 20: (0, -.40, .64), 26: (0, -.10, 1.46)},
        'body': {5: (-14, -3, 0), 10: (-5, 5, 0), 13: (-15, 1, 0), 17: (-4, -7, 0), 21: (-7, -3, 0), 27: (-11, 0, 0)}, 'waist': {5: (-3, 0, 0), 10: (3, 0, -3), 13: (-4, 0, 0), 17: (4, 0, 4), 24: (2, 0, 0)},
        'chest': {5: (-6, 0, 7), 10: (6, 0, -10), 13: (-6, 0, -7), 17: (8, 0, 12), 21: (5, 0, 5), 27: (0, 0, 0)}, 'neck': {5: (0, 0, -3), 10: (6, 0, 5), 13: (-4, 0, 3), 17: (12, 0, -5), 21: (9, 0, -2), 27: (3, 0, 0)},
        'head': {5: (3, 0, -3), 10: (8, 0, 4), 13: (4, 0, 3), 17: (10, 0, -5), 21: (6, 0, -2), 27: (4, 0, 0)}, 'jaw': {4: (4,), 9: (16,), 12: (12,), 16: (27,), 20: (22,), 26: (3,)},
        'tail': {5: (24, 12, 10, -4, -4, -4), 11: (48, 18, 8, 6, 8, 8), 17: (54, 24, 12, -6, -8, -9), 24: (38, 20, 14, 2, 4, 6)},
        'arm_l': {5: (-86, 26, 22, 42), 8: (-84, 8, -8, 26), 10: (-62, 0, 4, 2), 13: (-28, 24, 30, 0), 18: (-22, 46, 30, 2), 26: (-44, 38, 22, 3)},
        'arm_r': {5: (-46, 42, 26, 6), 9: (-60, 46, 30, 22), 13: (-88, 28, 24, 46), 15: (-88, 8, -8, 30), 17: (-64, -4, 4, 2), 20: (-32, 20, 30, 0), 27: (-44, 36, 22, 3)},
        'leg_l': {5: (8, 34, 0, 18), 11: (0, 38, -6, 10), 17: (-4, 42, -10, 8), 25: (14, 30, 4, 26)}, 'leg_r': {5: (14, 28, 4, 22), 11: (6, 32, -2, 12), 17: (4, 34, -6, 10), 25: (18, 26, 6, 28)},
        'wing': {4: wings((23, 5, 0), (4, 0, -3), (0, 0, 4), (-2, 0, 2)), 11: DOWN, 15: BRAKE, 19: LOW, 24: wings((34, 6, 0), (6, 0, -8), (-4, 0, 16), (-6, 0, 6)), 29: wings((0, -3, -2), (-4, 0, 0), (-3, 0, 0), (6, 0, 0))}}),
    # Struck: thrown back and over to its left, one wing loses the air first, it drops nose down, the chest hits, one small bounce, the wings come down last.
    'Death': dict(last=58, events={'land': 25}, land=25, both={
        'at': {4: (.02, .12, 2.10), 8: (.05, .20, 2.06), 14: (.09, .24, 1.50), 20: (.12, .24, .56), 25: (.12, .21, -.40), 28: (.12, .19, -.40), 32: (.12, .18, -.51), 58: (.12, .18, -.51)},
        'body': {4: (-20, 5, 0), 9: (-8, 17, 6), 15: (17, 22, 12), 20: (17, 13, 15), 25: (7, 8, 16), 29: (-2, 9, 16), 34: (0, 12, 16), 58: (0, 12, 16)}, 'waist': {4: (-5, 0, 0), 12: (5, 0, 3), 25: (-4, 0, 2), 31: (0, 0, 0), 58: (0, 0, 0)},
        'chest': {4: (-9, 0, 0), 10: (5, 0, 0), 20: (4, 0, 0), 26: (-3, 0, 0), 33: (0, 0, 0), 58: (0, 0, 0)}, 'neck': {4: (-14, 0, 0), 9: (4, 5, 5), 18: (-4, 5, 8), 25: (-10, 0, 9), 29: (24, 0, 10), 35: (20, 0, 14), 58: (20, 0, 14)},
        'head': {4: (-14, 0, 0), 9: (6, 5, 6), 18: (-4, 6, 10), 25: (-8, 5, 12), 30: (22, 8, 14), 36: (11, 14, 22), 58: (11, 14, 22)}, 'jaw': {3: (24,), 9: (14,), 18: (10,), 25: (20,), 31: (10,), 38: (8,), 58: (8,)},
        'tail': {4: (10, 4, 4, 0, 0, 0), 12: (40, 20, 14, 8, 10, 10), 20: (74, 24, 14, 6, 8, 8), 26: (52, 14, 12, 8, 9, 9), 34: (40, 12, 14, 10, 10, 10), 58: (40, 12, 14, 10, 10, 10)},
        'arm_l': {4: (-66, 34, 24, 10), 12: (-54, 44, 30, 8), 18: (-62, 22, 14, 4), 25: (-76, 4, 20, 4), 32: (-70, 0, 56, 5), 58: (-70, 0, 56, 5)}, 'arm_r': {4: (-64, 44, 24, 12), 10: (-38, 56, 30, 8), 18: (-70, 30, 10, 4), 25: (-74, 2, 16, 5), 32: (-65, 0, 50, 14), 58: (-65, 0, 50, 14)},
        'leg_l': {5: (4, 34, 0, 10), 11: (30, 30, 16, 30), 18: (6, 50, -4, 26), 25: (-46, 104, -44, -2), 31: (-58, 122, -58, -6), 58: (-58, 122, -58, -6)}, 'leg_r': {5: (12, 26, 4, 14), 11: (38, 22, 20, 34), 18: (12, 44, 0, 28), 25: (-44, 102, -44, -2), 31: (-58, 122, -58, -6), 58: (-58, 122, -58, -6)},
        'wing_l': {4: wings((28, 6, -4), (8, 0, 0), (6, 0, 0), (8, 0, 0)), 10: wings((16, 2, 6), (8, 0, -12), (8, 0, 26), (10, 0, 10)), 18: wings((36, -4, 6), (12, 0, -12), (10, 0, 28), (10, 0, 12)), 25: wings((34, -8, 6), (10, 0, -10), (8, 0, 26), (8, 0, 10)), 34: wings((0, -6, 9), (2, 0, -9), (0, 0, 24), (6, 0, 8)), 39: LAID, 58: LAID},
        'wing_r': {4: wings((32, 6, 0), (10, 0, -2), (8, 0, 4), (10, 0, 0)), 10: wings((34, 2, 4), (10, 0, -8), (8, 0, 18), (10, 0, 8)), 18: wings((42, -4, 4), (12, 0, -8), (10, 0, 20), (10, 0, 10)), 25: wings((32, -8, 4), (8, 0, -6), (6, 0, 16), (8, 0, 6)), 33: wings((-32, -6, 4), (0, 0, -4), (-2, 0, 14), (5, 0, 4)), 37: FALLEN, 58: FALLEN}}),
}


def table(clip):
    """Values of each part on every frame, from keys on its own frames."""
    last = clip['last']; own = dict(clip['both']); w = own.pop('wing', None); own.update({'wing_l': w, 'wing_r': w} if w else {}); res = {}
    own = {c: {1: IDLE[c], **k, **({} if 'land' in clip else {last: IDLE[c]})} for c, k in own.items()}
    land = clip.get('land', 1e9); down = lambda f: min(max((f - land + 4) / 6, 0), 1)                       # on the ground nothing swings past its key
    path = lambda xs, ys, f: spline(xs, ys, f) * (1 - down(f)) + (curve(xs, ys, f) * down(f) if down(f) else 0)
    for f in range(1, last + 1):
        ramp = max(min((f - 1) / 6, (last - f) / 6, 1), 0)
        res[f] = {c: [path(list(t), [v[i] for v in t.values()], f - (SOFT[c] + (LATE[i] if c[:4] == 'wing' else 0)) * ramp) for i in range(len(IDLE[c]))] for c, t in own.items()}
    return res


def turns(k):
    """Turns of each bone about its own axes."""
    t = k['tail']; r = {'pelvis': k['body'], 'spine_01': k['waist'], 'spine_02': k['chest'], 'neck_01': k['neck'], 'head': k['head'], 'jaw': (k['jaw'][0], 0, 0), **{f'tail_0{i + 1}': (t[i], 0, t[i + 3]) for i in range(3)}}
    for s, o in (('l', 1), ('r', -1)):
        r.update({f'{b}_{s}': (a, 0, 0) for b, a in zip(('thigh', 'calf', 'foot', 'ball'), k['leg_' + s])}); a = k['arm_' + s]
        r.update({f'upperarm_{s}': (a[0], -a[3] * o, 0), f'lowerarm_{s}': (a[1], 0, 0), f'hand_{s}': (a[2], 0, 0)})
        for i in range(4): x, y, z = k['wing_' + s][3 * i:3 * i + 3]; r[f'wing_{s}_0{i + 1}'] = (x, -y * o, z * o)
    return r


def main(name_, title):
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=os.path.join(src, name_ + '.blend'))
    rig, mesh, sc = bpy.data.objects['Armature'], bpy.data.objects[title], bpy.context.scene; sc.render.fps = FPS; rig.animation_data_create(); info = {}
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
    for name in (*LOOPS, *KEYS):
        act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data.action = act; loop = name in LOOPS; clip = LOOPS[name] if loop else KEYS[name]
        last = clip['frames'] + 1 if loop else clip['last']; states = {f: clip['beat']((f - 1) / (last - 1)) for f in range(1, last + 1)} if loop else table(clip); prev = {}
        for f, k in states.items(): key(f, k, prev)
        if 'land' in clip:                                                       # from the impact on it lies on the ground, after one small bounce; the frames before take a growing part of that
            land = clip['land']; off = {f: -.005 - lowest(f) + .05 * max(0, sin(math.pi * (f - land) / 6)) * (f < land + 6) for f in states if f >= land}
            off.update({f: max(off[land] * max(0, (f - land + 10) / 10) ** 2, -.005 - lowest(f)) for f in states if f < land}); print('MOVED', {f: round(float(u) * 100, 1) for f, u in off.items() if f > land - 10})
            for f, k in states.items(): k['at'][2] += off[f]
            prev = {}; [key(f, k, prev) for f, k in states.items()]
        info[name] = dict(frames=[1, last], fps=FPS, loop=loop, **({'flySpeed': clip['speed']} if clip.get('speed') else {}), **({'events': clip['events']} if 'events' in clip else {}))
    rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_start, sc.frame_end = info['Idle']['frames'][0], info['Idle']['frames'][1] - 1; sc.frame_set(1)
    json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, name_ + '-clips.blend'), compress=True); print('CLIPS', info)


if __name__ == '__main__': main('griffon', 'Griffon')
