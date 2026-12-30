"""Key the clips of a beast that flies (T703; method of the Eagle, T355, and the Dragon, T510).

blender -b --factory-startup --python-exit-code 1 -P fly_clips.py -- <unit> <dir of fly.py> <out dir>
In place, 24 fps; it never stands, so the height is in the clips. LOOPS and KEYS come from ../<unit>/animation/keys.py. Loops are two wing beats written as waves, the second one softer (`flight`);
the others are a few keys for each part on its own frames, with smooth curves that do not stop at a key. Parts, degrees and metres:
  at                    pelvis: left, back, up; 0 up = claws on the floor at rest
  body, back, chest     pelvis, spine_01, spine_02: front down (+), roll, turn; neck: shared by its bones; head
  tail                  up (+), to the left (+), shared by its bones, the last ones later in a loop; open as a fan (+)
  leg_l, leg_r          one number a bone; + goes back
  wing_l, wing_r        for each bone: raise, nose up, sweep back; `wing`, `leg`: both alike
A clip with `land` ends on the ground: from there on the lowest point lies on it.
"""
import json, math, os, runpy, sys
import bpy
import numpy as np
from mathutils import Euler, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../pipeline/tools')]
from captured import curve
FPS = 24; tau = 2 * math.pi; sin, cos = math.sin, math.cos
unit, src, out = sys.argv[sys.argv.index('--') + 1:][:3]; A = os.path.join(os.environ.get('KIT_UNITS', os.path.join(HERE, '..')), unit); D = runpy.run_path(A + '/rig/unit.py')['FLY']; O = runpy.run_path(A + '/animation/keys.py')
NECK = [k for k, _ in D['line'] if k.startswith('neck')]; TAIL = [k for k, _ in D['line'] if k.startswith('tail')][::-1]; LEG = [k for k, _ in D['leg']]; WINGS = len(D['wing']['joints']) + 1; TUCK, REST = O['TUCK'], O.get('REST', {})
SOFT = dict(chest=.6, neck=.8, head=1.4, tail=2, leg_l=1, leg_r=1.5); LATE = [i * .8 for i in range(WINGS) for _ in range(3)]      # keyed clips: frames later than keyed


def spline(xs, ys, x):
    """Natural cubic, at rest at both ends: nothing stops at a key between them."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float); x = min(max(x, xs[0]), xs[-1]); n = len(xs); h = np.diff(xs); M = np.eye(n); b = np.zeros(n); M[0, :2], M[-1, -2:] = (2, 1), (1, 2)
    b[0], b[-1] = 6 * (ys[1] - ys[0]) / h[0] ** 2, -6 * (ys[-1] - ys[-2]) / h[-1] ** 2
    for i in range(1, n - 1): M[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; b[i] = 6 * ((ys[i + 1] - ys[i]) / h[i] - (ys[i] - ys[i - 1]) / h[i - 1])
    m = np.linalg.solve(M, b); i = int(np.clip(np.searchsorted(xs, x) - 1, 0, n - 2)); a, c = xs[i + 1] - x, x - xs[i]
    return float((m[i] * a ** 3 + m[i + 1] * c ** 3) / (6 * h[i]) + (ys[i] / h[i] - m[i] * h[i] / 6) * a + (ys[i + 1] / h[i] - m[i + 1] * h[i] / 6) * c)


def flight(frames, speed, lean, reach, mid, bend, curl, droop, fold, bob, bank, look, soft, wave=6, fan=0):
    """A loop of two beats. lean: body, neck, head; reach, mid: of the shoulder; bend: how far the air bends the wing; curl: how far the tips go on past the arm at both ends; droop: how far they
    hang at the bottom; fold: outer wing swept back on the way up; soft: how much weaker the second beat is; wave: swing of the tail."""
    def at(w):
        t = tau * 2 * w; a = t - .28 * cos(t) + .28; s = tau * w; big = 1 - soft * (1 - cos(s)) / 2; roll = bank * sin(s)      # a: 0 top, pi bottom; faster down than up
        shut = lambda late: fold * ((1 - sin(a - late)) / 2) ** 1.6; air = lambda late: bend * big * sin(a - late); tip = lambda late: curl * big * cos(a - late) - droop * big * ((1 - cos(a - late)) / 2) ** 3
        def side(o):
            v = [mid + reach * big * cos(a) - o * roll * .5, -7 * big * sin(a - .2) * reach / 34, -.25 * shut(-.3)]
            for i in range(1, WINGS): q = i / (WINGS - 1); v += [(-4 * (1 - q) + (.6 + .5 * q) * air(.45 * i) + tip(.45 * i)) * 2 / (WINGS - 1), 0, shut(.2 * i) * 2 / (WINGS - 1)]
            return v
        legs = lambda late: [x + y * bob * sin(a - late - .5 * i) for i, (x, y) in enumerate(zip(TUCK, (25, 40, 45, 30)))]; b = REST.get('tail', 0)
        return dict(at=[.02 * bank * sin(s), .25 * bob * sin(a), O['HEIGHT'] - bob * big * sin(a - .25)], body=[lean[0] + 26 * bob * sin(a - .7), roll, 0], back=[-6 * bob * sin(a - .3), 0, 0], chest=[-12 * bob * sin(a - .2), 0, 0],
                    neck=[lean[1] - 14 * bob * sin(a - .7), -roll * .3, look * .6 * sin(s - .7)], head=[lean[2] - 10 * bob * sin(a - 1.1), -roll * .5, look * .4 * sin(s - 1)],
                    tail=[b - 110 * bob * cos(a - 1.1), wave * 3 * sin(s - .9), fan + 20 * bob * sin(a - .4)], swing=[bob * cos(a), wave * cos(s - .9)], leg_l=legs(1.3), leg_r=legs(1.6), wing_l=side(1), wing_r=side(-1))
    return dict(frames=frames, beat=at, speed=speed)


LOOPS = {k: flight(**v) for k, v in O['LOOPS'].items()}; IDLE = LOOPS['Idle']['beat'](0)


def table(clip):
    """Values of each part on every frame, from keys on its own frames."""
    last = clip['last']; own = dict(clip['both']); land = clip.get('land', 1e9); down = lambda f: min(max((f - land + 4) / 6, 0), 1); res = {}      # on the ground nothing swings past its key
    for k in ('wing', 'leg'):
        if k in own: v = own.pop(k); own.update({k + '_l': v, k + '_r': v})
    own = {c: {1: IDLE[c], **k, **({} if 'land' in clip else {last: IDLE[c]})} for c, k in {**{c: {} for c in IDLE}, **own}.items()}; own = {c: k if len(k) > 1 else {**k, last: IDLE[c]} for c, k in own.items()}
    path = lambda xs, ys, f: spline(xs, ys, f) * (1 - down(f)) + (curve(xs, ys, f) * down(f) if down(f) else 0)
    for f in range(1, last + 1):
        late = max(min((f - 1) / 6, (last - f) / 6, 1), 0); res[f] = {c: [path(list(t), [v[i] for v in t.values()], f - (LATE[i] if c[:4] == 'wing' else SOFT.get(c, 0)) * late) for i in range(len(IDLE[c]))] for c, t in own.items()}
    return res


def turns(k):
    """Turns of each bone about its own axes."""
    r = {'pelvis': k['body'], 'spine_01': k['back'], 'spine_02': k['chest'], 'head': k['head'], **{b: [v / len(NECK) for v in k['neck']] for b in NECK}}; n = len(TAIL); m = max(n - 1, 1)
    for i, b in enumerate(TAIL): r[b] = (k['tail'][0] / n + 45 * k['swing'][0] * i / m, 0, -(k['tail'][1] / n - k['swing'][1] * i / m))
    if 'fan' in D: r['tail_l'], r['tail_r'] = (0, 0, -k['tail'][2]), (0, 0, k['tail'][2])
    for s, o in (('l', 1), ('r', -1)):
        r.update({f'{b}_{s}': (a, 0, 0) for b, a in zip(LEG, k['leg_' + s])})
        for i in range(WINGS): x, y, z = k['wing_' + s][3 * i:3 * i + 3]; r[f'wing_{s}_0{i + 1}'] = (x, -y * o, z * o)
    return r


def main():
    os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=os.path.join(src, unit + '.blend')); rig, mesh, sc = bpy.data.objects['Armature'], bpy.data.objects[D['name']], bpy.context.scene; sc.render.fps = FPS; rig.animation_data_create(); info = {}
    for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'
    def key(f, k, prev):
        t = turns(k)
        for b in rig.pose.bones:
            q = Euler([math.radians(a) for a in t.get(b.name, (0, 0, 0))]).to_quaternion()
            if b.name in prev and q.dot(prev[b.name]) < 0: q.negate()
            prev[b.name] = q; b.rotation_quaternion = q; b.keyframe_insert('rotation_quaternion', frame=f)
        p = rig.pose.bones['pelvis']; p.location = Vector(k['at']); p.keyframe_insert('location', frame=f)
    def lowest(f): sc.frame_set(f); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); return co[2::3].min()
    for name, clip in {**LOOPS, **O['KEYS']}.items():
        act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data.action = act; loop = name in LOOPS; last = clip['frames'] + 1 if loop else clip['last']; states = {f: clip['beat']((f - 1) / (last - 1)) for f in range(1, last + 1)} if loop else table(clip); prev = {}
        for f, k in states.items(): key(f, k, prev)
        if 'land' in clip:                                                       # after one small bounce it lies on the ground; the frames before take a growing part of that
            land = clip['land']; off = {f: -.005 - lowest(f) + .06 * max(0, sin(math.pi * (f - land) / 7)) * (f < land + 7) for f in states if f >= land}; off.update({f: max(off[land] * max(0, (f - land + 10) / 10) ** 2, -.005 - lowest(f)) for f in states if f < land}); prev = {}
            for f, k in states.items(): k['at'][2] += off[f]; key(f, k, prev)
        info[name] = dict(frames=[1, last], fps=FPS, loop=loop, wbc2='own', wbc2Frames=[], **({'flySpeed': clip['speed']} if clip.get('speed') else {}), **({'events': clip['events']} if 'events' in clip else {}))
    rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_start, sc.frame_end = 1, info['Idle']['frames'][1] - 1; sc.frame_set(1); json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, unit + '-clips.blend'), compress=True); print('CLIPS', {k: v['frames'][1] for k, v in info.items()})


main()
