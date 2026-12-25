"""Key the five clips of the Eagle (T355). Why it moves like this: README.md.

blender -b --factory-startup --python-exit-code 1 -P make_clips.py -- <dir of rig/body: eagle.blend> <out dir>
Writes eagle-clips.blend and clips.json. In place, 24 fps; it never stands, so the height is in the clips.

Idle, Walk and Run are wing beats written as waves, two beats in a loop, the second one softer. Attack and Death are a few
keys for each part on its own frames, with smooth curves that do not stop at a key. Parts, degrees and metres:
  at                    pelvis: left, back, up; 0 up = toes on the floor at rest
  body, chest, neck, head   front down (+), then roll and turn, on the bone's own axes
  tail                  down (-) or up (+), tilt, open as a fan (+)
  leg_l, leg_r          thigh, calf, foot, toes; + goes back
  wing_l, wing_r        for shoulder, elbow, wrist and tip feathers: raise, nose up, sweep back
"""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Euler, Vector
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools')]
from captured import curve

FPS = 24; tau = 2 * math.pi; sin, cos = math.sin, math.cos; HEIGHT = 2.0
TUCK = (52, 22, 30, 25)                                                          # legs back under the tail
SOFT = {'at': 0, 'body': 0, 'chest': .8, 'neck': .8, 'head': 1.2, 'tail': 2, 'leg_l': 1, 'leg_r': 1.4, 'wing_l': 0, 'wing_r': 0}      # Attack, Death: frames later than keyed
LATE = [0] * 3 + [.6] * 3 + [1.3] * 3 + [2.2] * 3                                # the wing follows from the shoulder to the tip


def spline(xs, ys, x):
    """Natural cubic, at rest at both ends: nothing stops at a key between them."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float); x = min(max(x, xs[0]), xs[-1]); n = len(xs); h = np.diff(xs); A = np.eye(n); b = np.zeros(n); A[0, :2], A[-1, -2:] = (2, 1), (1, 2)
    b[0], b[-1] = 6 * (ys[1] - ys[0]) / h[0] ** 2, -6 * (ys[-1] - ys[-2]) / h[-1] ** 2
    for i in range(1, n - 1): A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; b[i] = 6 * ((ys[i + 1] - ys[i]) / h[i] - (ys[i] - ys[i - 1]) / h[i - 1])
    m = np.linalg.solve(A, b); i = int(np.clip(np.searchsorted(xs, x) - 1, 0, n - 2)); a, c = xs[i + 1] - x, x - xs[i]
    return float((m[i] * a ** 3 + m[i + 1] * c ** 3) / (6 * h[i]) + (ys[i] / h[i] - m[i] * h[i] / 6) * a + (ys[i + 1] / h[i] - m[i + 1] * h[i] / 6) * c)


def flight(frames, speed, lean, reach, mid, bend, fold, bob, fan, bank, look, soft):
    """A loop of two beats. lean: body and head; reach, mid: of the shoulder; bend: how far the air bends the wing; fold: 0 to 1, on the way up; soft: how much weaker the second beat is."""
    def at(w):
        t = tau * 2 * w; a = t - .28 * cos(t) + .28; s = tau * w; big = 1 - soft * (1 - cos(s)) / 2      # a: 0 top, pi bottom; faster down than up
        shut = lambda late: fold * ((1 - sin(a - late)) / 2) ** 1.6; roll = bank * sin(s)
        def wing(side):
            air = lambda late: bend * big * sin(a - late)
            return [mid + reach * big * cos(a) - side * roll * .5, -7 * big * sin(a - .2) * reach / 34 + 3, 5 * shut(-.3) - 2,
                    -3 + .8 * air(.4) + .16 * reach * big * cos(a - .5), 0, -15 * shut(-.2),
                    -5 + 1.1 * air(.8) + .16 * reach * big * cos(a - .8), 0, 36 * shut(.1),
                    5 + 1.4 * air(1.2) + .14 * reach * big * cos(a - 1.1), 0, 13 * shut(.5)]
        up = bob * big * sin(a - .25)
        return dict(at=[.012 * bank * sin(s), 12 * bob * .02 * sin(a), HEIGHT - up], body=[lean[0] + 30 * bob * sin(a - .7), roll, 0], chest=[-20 * bob * sin(a - .2), 0, 0],
                    neck=[-lean[0] * .45 - 8 * bob * sin(a - .7), -roll * .3, look * .4 * sin(s - .7)], head=[lean[1] - lean[0] * .45 - 12 * bob * sin(a - .8), -roll * .5, look * .6 * sin(s - .9)],
                    tail=[-3 + 50 * bob * sin(a - 1.3), roll * 1.2, fan + 25 * bob * sin(a - .4)],
                    leg_l=[x + y * bob * sin(a - z) for x, y, z in zip(TUCK, (25, 40, 50, 30), (1.3, 1.8, 2.3, 2.6))], leg_r=[x + y * bob * sin(a - z) for x, y, z in zip(TUCK, (25, 40, 50, 30), (1.5, 2.1, 2.6, 2.9))],
                    wing_l=wing(1), wing_r=wing(-1))
    return dict(frames=frames, beat=at, speed=speed)


LOOPS = {
    'Idle': flight(76, None, (-7, 6), 15, 6, 6, .25, .045, 5, 5, 16, .35),       # rides the air with shallow beats, looks round
    'Walk': flight(60, 340, (0, 4), 23, 6, 8, .45, .055, 1, 3, 6, .25),          # easy flight
    'Run': flight(38, 520, (6, 3), 35, 7, 11, .75, .075, -4, 1.5, 0, .10),       # deep beats, at its balance speed
}
IDLE = LOOPS['Idle']['beat'](0)
def wings(*w): return [x for part in w for x in part]
HIGH = wings((44, 6, 0), (12, 0, -4), (4, 0, 8), (-4, 0, 2)); BRAKE = wings((36, 12, -4), (12, 4, 0), (2, 0, 0), (6, 0, 0)); LOW = wings((-24, -8, -5), (-10, 0, 0), (-8, 0, 0), (2, 0, 0))
KEYS = {
    # Rears up over the enemy, drops on it with wings high and claws ahead, rakes, and climbs back with two beats.
    'Attack': dict(last=34, events={'hit': 14}, both={
        'at': {5: (0, .13, 2.06), 9: (0, .00, 1.60), 14: (0, -.46, .70), 17: (0, -.42, .66), 23: (0, -.10, 1.36), 28: (0, .02, 1.86)},
        'body': {5: (-24, 0, 0), 9: (-34, 0, 0), 14: (-54, 0, 0), 18: (-40, 0, 0), 24: (-20, 0, 0), 29: (-10, 0, 0)}, 'chest': {6: (-4, 0, 0), 14: (6, 0, 0), 18: (12, 0, 0), 25: (0, 0, 0)},
        'neck': {5: (12, 0, 0), 9: (20, 0, 0), 14: (24, 0, 0), 18: (26, 0, 0), 25: (10, 0, 0)}, 'head': {5: (14, 0, 0), 9: (22, 0, 0), 14: (26, 0, 0), 18: (26, 0, 0), 25: (12, 0, 0)},
        'tail': {5: (-8, 0, 8), 10: (-18, 0, 9), 14: (-24, 0, 9), 19: (-12, 0, 8), 26: (-4, 0, 6)},
        'leg_l': {5: (40, 14, 20, 4), 9: (4, 0, -6, -24), 13: (-24, -20, -16, -22), 16: (-14, 4, 6, 26), 21: (24, 20, 20, 26), 28: (48, 22, 28, 25)}, 'leg_r': {5: (42, 16, 22, 4), 9: (8, 2, -4, -24), 13: (-20, -18, -14, -22), 16: (-10, 6, 8, 26), 21: (26, 20, 20, 26), 28: (48, 22, 28, 25)},
        'wing': {5: HIGH, 9: wings((30, 4, 2), (4, 0, -8), (-4, 0, 18), (0, 0, 6)), 13: BRAKE, 18: LOW, 23: wings((38, 6, 0), (6, 0, -8), (-6, 0, 18), (-6, 0, 6)), 28: wings((-10, -5, -3), (-4, 0, 0), (-2, 0, 0), (8, 0, 0))}}),
    # Struck: thrown up and over to one side, the wings lose the air and stream up as it drops, the chest hits, the wings come down last.
    'Death': dict(last=54, events={'land': 24}, land=24, both={
        'at': {4: (.02, .10, 2.10), 8: (.05, .17, 2.05), 14: (.08, .20, 1.48), 20: (.10, .20, .42), 24: (.10, .18, -.13), 27: (.10, .16, -.09), 31: (.10, .15, -.165), 54: (.10, .15, -.165)},
        'body': {4: (-26, 6, 0), 9: (-10, 22, 8), 15: (30, 30, 16), 20: (34, 18, 18), 24: (12, 6, 18), 28: (-3, 0, 18), 32: (0, 0, 18), 54: (0, 0, 18)}, 'chest': {4: (-12, 0, 0), 10: (6, 0, 0), 20: (6, 0, 0), 26: (0, 0, 0), 54: (0, 0, 0)},
        'neck': {4: (-16, 0, 0), 9: (4, 6, 8), 18: (4, 6, 14), 24: (-4, 0, 14), 28: (14, 0, 14), 34: (10, 0, 14), 54: (10, 0, 14)}, 'head': {4: (-18, 0, 0), 9: (6, 8, 10), 18: (4, 10, 18), 24: (-6, 6, 20), 29: (12, 12, 22), 35: (8, 12, 22), 54: (8, 12, 22)},
        'tail': {4: (-14, 0, 8), 12: (10, 8, -3), 20: (20, 6, -4), 26: (4, 0, 6), 32: (-4, 0, 0), 54: (-4, 0, 0)},
        'leg_l': {5: (14, 8, 12, 4), 10: (20, 24, 20, 10), 18: (50, 20, 25, 20), 25: (80, 6, 25, 15), 54: (80, 6, 25, 15)}, 'leg_r': {5: (8, 12, 16, 4), 10: (34, 14, 20, 10), 18: (58, 14, 25, 20), 25: (80, 6, 25, 15), 54: (80, 6, 25, 15)},
        'wing_l': {4: wings((30, 6, -4), (10, 0, 0), (8, 0, 0), (10, 0, 0)), 10: wings((34, 2, 4), (12, 0, -10), (10, 0, 24), (10, 0, 10)), 18: wings((46, -4, 4), (14, 0, -10), (10, 0, 26), (10, 0, 12)), 24: wings((40, -10, 4), (10, 0, -6), (8, 0, 20), (8, 0, 8)), 32: wings((2, -16, 4), (-1, -3, -4), (0, 0, 12), (4, 0, 4)),
                   36: wings((-7, -17, 4), (-3, -3, -4), (-4, 0, 12), (3, 0, 4)), 54: wings((-7, -17, 4), (-3, -3, -4), (-4, 0, 12), (3, 0, 4))},
        'wing_r': {4: wings((24, 6, 0), (6, 0, -4), (8, 0, 8), (10, 0, 0)), 10: wings((18, 2, 8), (8, 0, -14), (8, 0, 36), (12, 0, 12)), 18: wings((40, -4, 8), (14, 0, -14), (12, 0, 36), (12, 0, 14)), 24: wings((44, -10, 8), (12, 0, -12), (10, 0, 32), (10, 0, 12)), 33: wings((6, -16, 8), (0, -3, -10), (0, 0, 26), (6, 0, 8)),
                   38: wings((-7, -17, 8), (-2, -3, -10), (-4, 0, 26), (3, 0, 8)), 54: wings((-7, -17, 8), (-2, -3, -10), (-4, 0, 26), (3, 0, 8))}}),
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
    r = {'pelvis': k['body'], 'spine_01': k['chest'], 'neck_01': k['neck'], 'head': k['head'], 'tail': (*k['tail'][:2], 0), 'tail_l': (0, 0, -k['tail'][2]), 'tail_r': (0, 0, k['tail'][2])}
    for s, o in (('l', 1), ('r', -1)):
        r.update({f'{b}_{s}': (a, 0, 0) for b, a in zip(('thigh', 'calf', 'foot', 'ball'), k['leg_' + s])})
        for i in range(4): x, y, z = k['wing_' + s][3 * i:3 * i + 3]; r[f'wing_{s}_0{i + 1}'] = (x, -y * o, z * o)
    return r


def main():
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'eagle.blend'))
    rig, mesh, sc = bpy.data.objects['Armature'], bpy.data.objects['Eagle'], bpy.context.scene; sc.render.fps = FPS; rig.animation_data_create(); info = {}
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
        if 'land' in clip:                                                       # from the impact on it lies on the ground, after one small bounce; the frames before take a growing part of that
            land = clip['land']; off = {f: -.005 - lowest(f) + .05 * max(0, sin(math.pi * (f - land) / 6)) * (f < land + 6) for f in states if f >= land}
            off.update({f: max(off[land] * max(0, (f - land + 10) / 10) ** 2, -.005 - lowest(f)) for f in states if f < land}); print('MOVED', {f: round(float(u) * 100, 1) for f, u in off.items() if f > land - 10})
            for f, k in states.items(): k['at'][2] += off[f]
            prev = {}; [key(f, k, prev) for f, k in states.items()]
        info[name] = dict(frames=[1, last], fps=FPS, loop=loop, **({'flySpeed': clip['speed']} if clip.get('speed') else {}), **({'events': clip['events']} if 'events' in clip else {}))
    rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_start, sc.frame_end = info['Idle']['frames'][0], info['Idle']['frames'][1] - 1; sc.frame_set(1)
    json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'eagle-clips.blend'), compress=True); print('CLIPS', info)


main()
