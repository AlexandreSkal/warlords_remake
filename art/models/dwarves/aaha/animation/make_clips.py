"""Key the clips of the Harpy (T563; method of the Firebat, T541). Why she moves like this: README.md.

blender -b --factory-startup --python-exit-code 1 -P make_clips.py -- <dir of rig/body: aaha.blend> <out dir>
Writes harpy-clips.blend and clips.json. In place, 24 fps; she never stands, so the height is in the clips.

Idle, Walk and Run are wing beats written as waves, two beats in a loop, the second one softer. Attack and Death are a few
keys for each part on its own frames, with smooth curves that do not stop at a key. Parts, as in ../rig/poses.py:
  at                pelvis from rest, metres: left, back, up
  whole             the whole body: turn to her left, tilt to her left
  trunk, twist      lean of hips, chest, neck, head; how far the chest turns to her left on the hips
  leg_l, leg_r      thigh, calf, shank, toes in the world, from rest, + back
  arm_l, arm_r      directions of upper arm, forearm, thumb side and hand, as for a left arm
  wing_l, wing_r    (beat, fold) for each of the four bones
"""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../rig'), os.path.join(HERE, '../../../../pipeline/tools')]
import poses
from captured import curve
from harpy import WINGS

FPS = 24; tau = 2 * math.pi; sin, cos = math.sin, math.cos; HEIGHT = 1.25; turn = poses.turn
SOFT = {'twist': .5, 'arm_l': 1, 'arm_r': 1}                                     # Attack, Death: frames later than keyed
LATE = {'trunk': (0, .5, 1, 1), 'leg_l': (0, .7, 1.4, 2), 'leg_r': (0, .7, 1.4, 2), 'arm_l': (0,) * 4 + (1,) * 4 + (1.8,) * 4, 'arm_r': (0,) * 4 + (1,) * 4 + (1.8,) * 4, 'wing_l': (0, 0, .6, .6, 1.2, 1.2, 1.8, 1.8), 'wing_r': (0, 0, .6, .6, 1.2, 1.2, 1.8, 1.8)}


def spline(xs, ys, x):
    """Natural cubic, at rest at both ends: nothing stops at a key between them."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float); x = min(max(x, xs[0]), xs[-1]); n = len(xs); h = np.diff(xs); A = np.eye(n); b = np.zeros(n); A[0, :2], A[-1, -2:] = (2, 1), (1, 2)
    b[0], b[-1] = 6 * (ys[1] - ys[0]) / h[0] ** 2, -6 * (ys[-1] - ys[-2]) / h[-1] ** 2
    for i in range(1, n - 1): A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; b[i] = 6 * ((ys[i + 1] - ys[i]) / h[i] - (ys[i] - ys[i - 1]) / h[i - 1])
    m = np.linalg.solve(A, b); i = int(np.clip(np.searchsorted(xs, x) - 1, 0, n - 2)); a, c = xs[i + 1] - x, x - xs[i]
    return float((m[i] * a ** 3 + m[i + 1] * c ** 3) / (6 * h[i]) + (ys[i] / h[i] - m[i] * h[i] / 6) * a + (ys[i + 1] / h[i] - m[i + 1] * h[i] / 6) * c)


def arm(up, fore, thumb, hand): return [*up, *fore, *thumb, *hand]
REST = ((1, 0, 0), (1, 0, 0), (0, -1, 0), (1, 0, 0)); REACH = arm((.34, -.55, -.76), (.10, -.45, -.89), (-.80, -.55, .2), (.02, -.60, -.80))              # hanging down in front, ready to grab


def flight(frames, speed, trunk, legs, reach, mid, air, fold, bob, sway, look, soft, open_=0):
    """A loop of two beats. reach, mid: of the shoulder; air: how far the air bends the wing; fold: tips to the feet on the way up;
    bob: metres the beat throws her up; sway: metres off her line; soft: how much weaker the second beat is; open_: wings spread ahead."""
    def at(w):
        t = tau * 2 * w; a = t - .25 * cos(t) + .25; s = tau * w; big = 1 - soft * (1 - cos(s)) / 2      # a: 0 top, pi bottom; faster down than up
        shut = lambda late: fold * ((1 - sin(a - late)) / 2) ** 1.6; bend = lambda late: air * big * sin(a - late); follow = lambda late: big * cos(a - late); roll = 70 * sway * sin(s); q = 60 * bob
        def side(o):
            return [mid + reach * follow(0) - o * roll * .4, -8 + open_, -3 + .75 * reach * follow(.35) + .4 * bend(.35), -5 + .4 * shut(-.2), -10 + .22 * reach * follow(.7) + .8 * bend(.7), .6 * shut(.1), -6 + bend(1.05), 3 + .5 * shut(.4)]
        def leg(v, late, k): return [x + k * q * y * sin(a - late - z) for x, y, z in zip(v, (.5, 1.0, 1.3, 1.6), (.8, 1.4, 2.0, 2.5))]
        def hang(o):
            v = list(REACH); d = .05 + .5 * bob
            for i, z in ((0, 1.0), (3, 1.7), (9, 2.3)): v[i + 2] += d * .6 * sin(a - z + o * .25); v[i + 1] += d * sin(a - z - .5 + o * .25)
            return v
        return dict(at=[sway * sin(s) + .3 * sway * sin(2 * s + 1), .25 * bob * sin(a), HEIGHT - bob * big * sin(a - .25) + .4 * sway * sin(s + 2)], whole=[look * .25 * sin(s - .3), roll],
                    trunk=[trunk[0] + q * .5 * sin(a - .9), trunk[1] - q * .45 * sin(a - .2), trunk[2] - q * .2 * sin(a - .5), trunk[3] - q * .1 * sin(a - .7)], twist=[look * .3 * sin(s - .6)], face=[look * sin(s - .8)],
                    leg_l=leg(legs[0], 0, 1), leg_r=leg(legs[1], .4, .85), arm_l=hang(1), arm_r=hang(-1), wing_l=side(1), wing_r=side(-1))
    return dict(frames=frames, beat=at, speed=speed)


LOOPS = {
    # On the spot, as WBC2: lies on the air with shallow beats; a little more upright, for she does not move, and looks round.
    'Idle': flight(60, None, (50, 40, 20, 4), ((52, 26, 44, 30), (68, 42, 58, 42)), 15, 12, 6, 7, .045, .035, 16, .30),
    'Walk': flight(44, 300, (60, 50, 27, 6), ((74, 44, 64, 50), (90, 58, 78, 60)), 21, 14, 9, 12, .065, .025, 5, .20),        # easy flight, ours
    # The deep beats of WBC2, high V to under the belly, at her balance speed.
    'Run': flight(34, 450, (68, 59, 34, 9), ((88, 56, 78, 62), (102, 70, 90, 72)), 29, 14, 12, 15, .085, .012, 0, .08, -3),
}
IDLE = LOOPS['Idle']['beat'](0)
W = lambda *v: [x for p in v for x in p]
HIGH = W((42, -10), (18, -4), (-8, 0), (-14, 0)); SLAM = W((-9, -8), (-24, -6), (-12, 0), (10, 4))
KEYS = {
    # As WBC2: rears with the wings high, then both feet are thrown forward while the wings beat down. The hands follow, the
    # right one first, and the beat lifts her back. She strikes down, for her enemies stand on the ground.
    'Attack': dict(last=34, events={'hit': 16}, keys={
        'at': {6: (0, .08, 1.30), 11: (0, .12, 1.34), 16: (0, -.30, .84), 20: (0, -.32, .80), 27: (0, -.10, 1.14)},
        'trunk': {6: (22, 8, 2, 8), 11: (-4, -12, -8, 12), 16: (-22, 2, 14, 20), 20: (-10, 18, 22, 20), 27: (32, 32, 20, 8)}, 'twist': {6: (6,), 11: (16,), 16: (4,), 20: (-14,), 25: (10,)}, 'whole': {11: (0, 0), 20: (0, 0)}, 'face': {6: (0,), 11: (-8,), 20: (6,), 26: (0,)},
        'leg_l': {6: (16, 6, 14, 4), 11: (-34, -10, -8, -24), 16: (-50, -106, -64, -58), 20: (-34, -66, -26, 4), 27: (24, 0, 14, 10)}, 'leg_r': {6: (24, 10, 20, 8), 11: (-28, -4, 0, -20), 16: (-42, -90, -52, -50), 20: (-22, -46, -12, 12), 27: (40, 16, 30, 22)},
        'arm_r': {6: arm((.60, -.30, -.30), (.30, -.70, .20), (-.75, .1, .65), (.2, -.9, 0)), 11: arm((.72, .10, .62), (.30, -.50, .82), (-.75, .3, .6), (.18, -.88, .46)), 16: arm((.50, -.80, .26), (.08, -.96, -.02), (-.9, -.05, .3), (.02, -.92, -.42)), 19: arm((.30, -.78, -.56), (-.22, -.74, -.64), (-.85, .1, .3), (-.24, -.50, -.84)), 26: arm((.40, -.42, -.82), (.08, -.52, -.86), (-.85, -.4, .2), (.02, -.6, -.8))},
        'arm_l': {6: arm((.56, -.36, -.52), (.24, -.76, -.10), (-.75, .1, .65), (.15, -.9, -.2)), 12: arm((.70, .02, .50), (.28, -.60, .74), (-.75, .3, .6), (.18, -.92, .32)), 18: arm((.56, -.78, .24), (.10, -.96, .06), (-.9, -.05, .3), (.03, -.94, -.34)), 22: arm((.32, -.74, -.60), (-.18, -.70, -.70), (-.85, .1, .3), (-.2, -.46, -.86)), 28: arm((.38, -.48, -.80), (.10, -.48, -.88), (-.82, -.5, .2), (.02, -.6, -.8))},
        'wing': {6: W((32, -8), (14, -2), (-2, 4), (-6, 4)), 11: HIGH, 17: W((8, -8), (-8, -4), (4, 0), (10, 2)), 21: SLAM, 27: W((8, -8), (-14, 0), (-18, 6), (-14, 6))}}),
    # Struck: thrown back, the wings lose the air and stream up as she drops on her front; the wings come down last. WBC2 has only a burst.
    'Death': dict(last=54, events={'land': 23}, land=23, keys={
        'at': {4: (.02, .14, 1.34), 9: (.05, .20, 1.26), 15: (.08, .18, .55), 19: (.10, .14, -.10), 23: (.11, .10, -.62), 32: (.12, .08, -.66), 54: (.12, .08, -.66)},
        'whole': {4: (4, 4), 10: (12, 14), 17: (18, 12), 23: (20, 3), 30: (20, 0), 54: (20, 0)},
        'trunk': {4: (24, -4, -22, -30), 9: (30, 14, -4, -14), 16: (54, 52, 40, 30), 20: (72, 70, 50, 40), 23: (84, 82, 64, 52), 28: (86, 89, 88, 84), 36: (86, 88, 86, 80), 54: (86, 88, 86, 80)}, 'twist': {4: (-12,), 10: (8,), 18: (4,), 24: (0,), 54: (0,)}, 'face': {5: (10,), 16: (12,), 24: (24,), 32: (36,), 54: (36,)},
        'leg_l': {4: (4, -8, 6, -10), 10: (20, 6, 30, 30), 17: (62, 46, 76, 76), 23: (88, 84, 112, 100), 28: (94, 96, 118, 108), 36: (94, 72, 92, 82), 54: (94, 72, 92, 82)}, 'leg_r': {4: (20, 4, 18, 0), 10: (38, 26, 50, 44), 17: (72, 60, 88, 84), 23: (86, 70, 96, 90), 28: (90, 82, 106, 98), 37: (90, 60, 84, 80), 54: (90, 60, 84, 80)},
        'arm_l': {5: arm((.76, -.50, .10), (.50, -.70, .40), (-.7, -.6, .3), (.4, -.6, .5)), 12: arm((.78, -.36, .46), (.50, -.50, .66), (-.6, -.7, .1), (.3, -.7, .6)), 19: arm((.80, -.40, .40), (.45, -.70, .50), (-.8, -.55, .1), (.3, -.8, .4)), 25: arm((.80, -.58, .06), (.40, -.91, .02), (-.91, -.40, 0), (.35, -.94, .06)), 32: arm((.80, -.58, -.04), (.40, -.91, -.04), (-.91, -.40, 0), (.35, -.94, -.02)), 54: arm((.80, -.58, -.04), (.40, -.91, -.04), (-.91, -.40, 0), (.35, -.94, -.02))},
        'arm_r': {5: arm((.80, -.36, .20), (.60, -.60, .44), (-.7, -.6, .3), (.5, -.5, .5)), 12: arm((.84, -.10, .44), (.60, -.30, .70), (-.5, -.8, .1), (.4, -.5, .7)), 19: arm((.88, .06, .40), (.66, -.50, .50), (-.6, -.75, .1), (.6, -.6, .4)), 25: arm((.93, .22, .06), (.78, -.62, .02), (-.60, -.80, 0), (.75, -.66, .06)), 32: arm((.93, .30, -.04), (.80, -.60, -.04), (-.60, -.80, 0), (.75, -.66, -.02)), 54: arm((.93, .30, -.04), (.80, -.60, -.04), (-.60, -.80, 0), (.75, -.66, -.02))},
        'wing_l': {4: W((24, 0), (10, 4), (2, 6), (0, 6)), 10: W((26, 4), (14, 8), (12, 8), (12, 6)), 18: W((40, 6), (18, 6), (14, 8), (14, 6)), 23: W((38, 6), (16, 6), (14, 6), (14, 6)), 34: W((-4, 4), (-8, 6), (-2, 6), (0, 6)), 54: W((-4, 4), (-8, 6), (-2, 6), (0, 6))},
        'wing_r': {4: W((18, 2), (6, 8), (2, 10), (2, 8)), 10: W((14, 10), (10, 14), (12, 12), (12, 8)), 18: W((36, 12), (16, 12), (16, 12), (14, 8)), 24: W((40, 14), (16, 12), (14, 10), (14, 8)), 37: W((-6, 14), (-10, 12), (-4, 10), (-2, 8)), 54: W((-6, 14), (-10, 12), (-4, 10), (-2, 8))}}),
}


def arm_turns(v, side):
    """World turns of upper arm, forearm and hand from their directions; the right arm is the mirror."""
    o = 1 if side == 'l' else -1; up, fore, thumb, hand = (V((v[i] * o, v[i + 1], v[i + 2])) for i in range(0, 12, 3)); return [poses.aim(d, thumb, poses.LEFT * o, poses.FWD).to_quaternion() for d in (up, fore, hand)]


def arm_keys(keys, side):
    """Between keys the arm turns by quaternions, for directions that cross the thumb side would spin it round."""
    res = {}; before = None
    for f in sorted(keys):
        q = arm_turns(keys[f], side)
        if before: [x.negate() for x, y in zip(q, before) if x.dot(y) < 0]
        res[f] = [c for x in q for c in x]; before = q
    return res


def table(clip):
    """Values of each part on every frame, from keys on its own frames."""
    last = clip['last']; own = dict(clip['keys']); res = {}; land = clip.get('land', 1e9)
    if 'wing' in own: v = own.pop('wing'); own.update(wing_l=v, wing_r=v)
    own = {c: {1: IDLE[c], **k, **({} if 'land' in clip else {last: IDLE[c]})} for c, k in own.items()}
    for x in 'lr': own['arm_' + x] = arm_keys(own['arm_' + x], x)
    down = lambda f: min(max((f - land + 4) / 6, 0), 1)                          # on the ground nothing swings past its key
    path = lambda xs, ys, f: spline(xs, ys, f) * (1 - down(f)) + (curve(xs, ys, f) * down(f) if down(f) else 0)
    for f in range(1, last + 1):
        ramp = max(min((f - 1) / 6, (last - f) / 6, 1), 0)
        res[f] = {c: [path(list(t), [v[i] for v in t.values()], f - (SOFT.get(c, 0) + LATE.get(c, (0,) * 12)[i]) * ramp) for i in range(len(IDLE[c]))] for c, t in own.items()}
        res[f]['turned'] = True
    return res


def turns(k):
    """World turn of every bone."""
    two = lambda v: [tuple(v[i:i + 2]) for i in range(0, 8, 2)]
    r = poses.turns_of(dict(trunk=k['trunk'], legs=(k['leg_l'], k['leg_r']), arms=REST, wings=two(k['wing_l']), wings_r=two(k['wing_r'])))
    for s in 'lr':
        v = k['arm_' + s]; q = [Quaternion(v[i:i + 4]).normalized() for i in (0, 4, 8)] if k.get('turned') else arm_turns(v, s); r.update({b + s: x.to_matrix() for b, x in zip(('upperarm_', 'lowerarm_', 'hand_'), q)})
    for b, part in (('spine_01', .3), ('spine_02', .65), ('spine_03', 1), ('neck_01', .8), *((b, 1) for s in 'lr' for b in WINGS[s])):      # the chest turns round its own length, the wings with it
        c = turn(k['trunk'][1]); r[b] = c @ turn(0, 0, k['twist'][0] * part) @ c.inverted() @ r[b]
    r['neck_01'] = turn(0, 0, k['face'][0] * .4) @ r['neck_01']; r['head'] = turn(0, 0, k['face'][0]) @ r['head']; yaw, roll = k['whole']; o = turn(0, roll, yaw)
    return {b: o @ m for b, m in r.items()}


def main():
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'aaha.blend'))
    rig, sc = bpy.data.objects['Armature'], bpy.context.scene; mesh = bpy.data.objects['Harpy']; sc.render.fps = FPS; rig.animation_data_create(); info = {}
    rest = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}; bones = poses.all_bones(rig); body = np.array([d.value == 0 for d in mesh.data.attributes['part'].data])
    for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'
    def key(f, k, prev):
        world = turns(k); world['root'] = Matrix.Identity(3)
        for b in bones:
            n, par = b['name'], b['parent']; world.setdefault(n, world.get(par)); q = (rest[n].inverted() @ (world[par].inverted() if par else Matrix.Identity(3)) @ world[n] @ rest[n]).to_quaternion()
            if n in prev and q.dot(prev[n]) < 0: q.negate()
            prev[n] = q; p = rig.pose.bones[n]; p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=f)
        p = rig.pose.bones['pelvis']; p.location = rest['pelvis'].inverted() @ V(k['at']); p.keyframe_insert('location', frame=f)
    def lowest(f):
        sc.frame_set(f); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); return co[2::3].min()
    for name in (*LOOPS, *KEYS):
        act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data.action = act; loop = name in LOOPS; clip = LOOPS[name] if loop else KEYS[name]
        last = clip['frames'] + 1 if loop else clip['last']; states = {f: clip['beat']((f - 1) / (last - 1)) for f in range(1, last + 1)} if loop else table(clip); prev = {}
        for f, k in states.items(): key(f, k, prev)
        if 'land' in clip:                                                       # from the impact on she lies on the ground, after one small bounce; the frames before take a growing part of that
            land = clip['land']; off = {f: -.005 - lowest(f) + .04 * max(0, sin(math.pi * (f - land) / 6)) * (f < land + 6) for f in states if f >= land}
            off.update({f: max(off[land] * max(0, (f - land + 8) / 8) ** 2, -.005 - lowest(f)) for f in states if f < land}); print('MOVED', {f: round(float(u) * 100, 1) for f, u in off.items() if f > land - 10})
            for f, k in states.items(): k['at'][2] += off[f]
            prev = {}; [key(f, k, prev) for f, k in states.items()]
        info[name] = dict(frames=[1, last], fps=FPS, loop=loop, **({'flySpeed': clip['speed']} if clip.get('speed') else {}), **({'events': clip['events']} if 'events' in clip else {}))
    rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_start, sc.frame_end = info['Idle']['frames'][0], info['Idle']['frames'][1] - 1; sc.frame_set(1)
    json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'harpy-clips.blend'), compress=True); print('CLIPS', info)


main()
