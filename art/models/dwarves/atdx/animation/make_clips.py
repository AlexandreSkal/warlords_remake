"""Key the clips of the Titan (T559; layout of the Firebat, T541). Why it moves like this: README.md.

blender -b --factory-startup --python-exit-code 1 -P make_clips.py -- <dir of rig/body: atdx.blend> <out dir>
Writes titan-clips.blend and clips.json. In place, 24 fps. Metres and degrees, the group faces -Y.

A state of the group (`apply`):
  litter, tilt     how far `body` is from rest (x, y, z), and its turns
  front, rear      of a pair: hips (back, up), lean of the trunk to the front, swing of the outer arms
  feet             (pair, side): ankle ahead of rest, up, toes up; the knees follow
  own              share of `loose` (thigh, calf, foot about X) instead of held feet: a man who fell on his face
  spine, chest, head, pad, banner, heads      turns
  fist             right fist from its rest, on the litter; hand: its turn. The left fist stays on the thigh
"""
import json, math, os, sys
import bpy
from mathutils import Euler, Matrix, Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../rig'), os.path.join(HERE, '../../../../pipeline/tools')]
from captured import curve
from poses import reach
from titan import ARMS, FIST, HIPS, LEG, MEN, PAIR

FPS = 24; tau = 2 * math.pi; sin, cos = math.sin, math.cos; rad = math.radians
UNDER = -8.0                                                                     # after the burst nothing is left: everything waits below the ground
SOLE = [(-.153, -.109), (-.152, -.131), (-.104, -.142), (.181, -.151), (.206, -.146), (.29, -.128), (.315, -.106), (.288, -.048)]      # outline of a boot from the ankle, heel to toes: ahead, up
SIDES = [(p, s) for p in PAIR.values() for s in 'lr']


def elbow(s): a, b, c = map(V, ARMS[s]); v = (c - a).normalized(); return (b - a) - v * (b - a).dot(v)
ELBOW = {s: elbow(s) for s in 'lr'}
REST = dict(litter=(0, 0, 0), tilt=(0, 0, 0), front=(0, 0, 0, 0), rear=(0, 0, 0, 0), own=(0,), loose_l=(0, 0, 0), loose_r=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), pad=(0, 0, 0), banner=(0,),
            fist=(0, 0, 0), hand=(0, 0, 0), **{f'head_{m}': (0, 0, 0) for m in MEN}, **{f'foot_{p}_{s}': (0, 0, 0) for p, s in SIDES})


# ---------------------------------------------------------------- one state
def legs(k, pair):
    """Turns about X that bring each ankle where it should be, whatever hips and trunk do."""
    back, up, lean, _ = k[pair]; a = rad(lean); drop = HIPS[1] - LEG['thigh'][1]; hip = V((LEG['thigh'][0] + back + drop * sin(a), HIPS[1] + up - drop * cos(a))); out = {}; short = 0
    h, kn, an = (V(LEG[n]) for n in ('thigh', 'calf', 'foot')); u, v = kn - h, an - kn; ang = lambda q: math.atan2(q.x, -q.y)      # 0 straight down, + to the back
    for s in 'lr':
        ahead, high, toes = k[f'foot_{pair}_{s}']; to = V((an.x - ahead, an.y + high)) - hip; far = (u.length + v.length) * .9995; short = max(short, to.length - far); d = min(to.length, far)
        bend = math.acos(min(max((u.length ** 2 + d * d - v.length ** 2) / (2 * u.length * d), -1), 1)); t = ang(to) - bend; knee = V((sin(t), -cos(t))) * u.length; c = ang(to.normalized() * d - knee)
        t, c, f = t - ang(u), c - ang(v), rad(-toes); turns = [t - a, c - t, f - c]
        if pair == 'front' and k['own'][0]: w = k['own'][0]; turns = [x * (1 - w) + rad(y) * w for x, y in zip(turns, k[f'loose_{s}'])]; short = 0 if w > .02 else short
        out.update({f'{pair}_{n}_{s}': (x, 0, 0) for n, x in zip(('thigh', 'calf', 'foot'), turns)})
    return out, short


def apply(rig, k):
    """Sets the pose; returns by how much a leg was too short."""
    r = {'body': k['tilt'], 'banner': (k['banner'][0], 0, 0), 'spine_01': k['spine'], 'spine_02': k['chest'], 'head': k['head'], 'clavicle_r': k['pad'], **{f'head_{m}': k[f'head_{m}'] for m in MEN}}
    r = {n: [rad(a) for a in t] for n, t in r.items()}; short = 0
    for p in PAIR.values(): r[p] = (rad(k[p][2]), 0, 0); r[f'{p}_arm'] = (rad(k[p][3]), 0, 0); turns, s = legs(k, p); r.update(turns); short = max(short, s)
    for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'; b.matrix_basis = Euler(r.get(b.name, (0, 0, 0))).to_matrix().to_4x4()
    rig.pose.bones['body'].location = V(k['litter'])
    for p in PAIR.values(): rig.pose.bones[p].location = V((0, k[p][0], k[p][1]))
    turn = lambda t: Euler([rad(a) for a in t]).to_matrix()
    reach(rig, 'l', V(FIST['l']), ELBOW['l'], turn((0, 0, 0))); reach(rig, 'r', V(FIST['r']) + V(k['fist']), V(k.get('elbow') or ELBOW['r']), turn(k['hand']))
    return short


# ---------------------------------------------------------------- ways to move
def planted(ground, toes):
    """Ankle of a foot that rolls over its sole without sliding: toes up it stands on its heel, toes down on its tip."""
    a = rad(toes); turned = [(x * cos(a) - y * sin(a), x * sin(a) + y * cos(a)) for x, y in SOLE]; i = min(range(len(SOLE)), key=lambda i: turned[i][1])
    way = math.copysign(sum(math.dist(p, q) for p, q in zip(SOLE[min(i, 3):max(i, 3)], SOLE[min(i, 3) + 1:])), i - 3); return ground + SOLE[3][0] + way - turned[i][0], SOLE[3][1] - turned[i][1], toes


def gait(frames, speed, on, ahead, strike, push, lift, hips, bob, lean, arms, banner, king):
    """A loop of two steps, both pairs alike as in WBC2. on: share of the loop a foot is on the ground; ahead: where it lands;
    strike, push: toes up when it lands, down when it leaves; hips: how low the men carry, bob: how much it changes (+ highest between the steps)."""
    T = frames / FPS; v = speed / 100
    def down(t): u = t / (on * T); toes = strike * max(1 - u / .25, 0) ** 1.5 - push * max((u - .5) / .5, 0) ** 1.7; return planted(ahead - v * t, toes)
    def foot(w):
        t = w % 1 * T
        if t <= on * T: return down(t)
        a, b = down(on * T), down(0); air = (1 - on) * T; u = (t - on * T) / air; e = 1e-3; va = [(x - y) / e for x, y in zip(a, down(on * T - e))]; vb = [(y - x) / e for x, y in zip(b, down(e))]
        va[2] *= .35; vb[2] *= .35; h = (2 * u ** 3 - 3 * u * u + 1, (u ** 3 - 2 * u * u + u) * air, 3 * u * u - 2 * u ** 3, (u ** 3 - u * u) * air)
        q = [h[0] * a[i] + h[1] * va[i] + h[2] * b[i] + h[3] * vb[i] for i in range(3)]; q[1] += lift * sin(math.pi * u) ** 2; return tuple(q)
    def at(w):
        s = tau * w; z = hips + bob * cos(2 * (s - tau * on / 2) + math.pi) ; k = dict(REST); sway = sin(s - tau * on / 2)
        k.update(litter=(0, 0, z), front=(0, z, lean, arms * sway), rear=(0, z, lean, arms * sway), banner=(banner[0] + banner[1] * sin(2 * s - 1.2) + .4 * banner[1] * sin(s),))
        beat = lambda late: cos(2 * (s - tau * on / 2) - late)
        k.update(spine=(king * .7 * beat(.5), 0, 0), chest=(king * beat(.9), .5 * king * sin(s), 0), head=(-king * 1.2 * beat(1.5), -.4 * king * sin(s - .4), 0))
        for i, m in enumerate(MEN): k[f'head_{m}'] = (-lean * .8 + 2.2 * beat(.8 + .25 * i), 0, 3 * sin(s + 1.7 * i))
        for p, side in SIDES: k[f'foot_{p}_{side}'] = foot(w + (0 if side == 'l' else .5))
        return k
    return dict(frames=frames, beat=at, speed=speed)


def idle(w):
    """They stand under the weight and breathe, each looks about in his own time; WBC2 stands dead still."""
    s = tau * w; k = dict(REST); z = -.020 + .005 * cos(2 * s); k.update(litter=(0, 0, z), front=(0, z, 0, 2 * sin(s)), rear=(0, z, 0, 2 * sin(s + .8)), banner=(3 + 3 * sin(s) + 1.5 * sin(2 * s + 1),))
    k.update(spine=(1.2 * sin(2 * s - .5), 0, 0), chest=(2 * sin(2 * s - .9), 0, 4 * sin(s - .3)), head=(2 - 2 * sin(2 * s - 1.2), 0, 11 * sin(s - .6)))
    for i, m in enumerate(MEN): p = s + 1.7 * i; k[f'head_{m}'] = (3 + 4 * sin(p + 1), 0, 16 * sin(p) + 6 * sin(2 * p))
    return k


LOOPS = {'Idle': dict(frames=72, beat=idle),
         'Walk': gait(24, 145, .60, .36, 16, 40, .07, -.070, .012, 2, 9, (6, 4), 1.6),
         'Run': gait(14, 450, .29, .27, 8, 46, .15, -.085, .024, 6, 15, (20, 6), 3.0)}
START = idle(0)

# ---------------------------------------------------------------- clips with a start and an end: values of a part on its own frames
KEYS = {
    # WBC2: only the king moves. He lifts the hammer before his face, leans forward with it and lowers it. Ours: the men brace.
    'Attack': dict(last=26, events={'release': 13}, keys={
        'spine': {5: (3, 0, 0), 9: (4, 0, 0), 13: (13, 0, 0), 16: (12, 0, 0)}, 'chest': {6: (2, 0, 0), 9: (3, 0, 0), 13: (11, 0, 8), 16: (9, 0, 7)}, 'head': {6: (0, 0, 4), 9: (0, 0, 4), 13: (-17, 0, -6), 17: (-14, 0, -4)},
        'pad': {5: (-2, 2, 0), 9: (-20, 10, 0), 13: (-20, 6, 0), 17: (-15, 4, 0)}, 'fist': {5: (.0, -.04, .19), 9: (.03, -.07, .36), 13: (.09, -.15, .21), 16: (.08, -.14, .15), 21: (.02, -.05, .03)},
        'hand': {5: (-8, 18, 0), 9: (-20, 30, 0), 13: (58, 8, 0), 16: (52, 6, 0), 21: (14, 1, 0)}, 'litter': {8: (0, 0, -.012), 14: (0, .025, -.045), 18: (0, .012, -.034)},
        'front': {8: (0, -.012, 0, 0), 14: (.025, -.045, 3, -8), 18: (.012, -.034, 2, -4)}, 'rear': {8: (0, -.012, 0, 2), 14: (.025, -.045, 3, -8), 18: (.012, -.034, 2, -4)}, 'banner': {9: (1,), 14: (-5,), 18: (9,)}}),
    # Ours, like the fall of the Firebat: the front men go down on their knees and faces, the litter dips and crashes, the rear men are pulled over on their backs.
    'Death': dict(last=58, events={'land': 22}, keys={
        'litter': {4: (0, .05, -.05), 12: (0, -.02, -.29), 16: (0, -.03, -.52), 20: (0, -.03, -.98), 23: (0, -.03, -1.28), 26: (0, -.03, -1.22), 29: (0, -.03, -1.283), 58: (0, -.03, -1.283)},
        'tilt': {4: (-2.5, 0, 0), 12: (9, 0, 0), 18: (7, 0, 0), 23: (3, 0, 0), 26: (.5, 0, 0), 29: (3, 0, 0), 58: (3, 0, 0)},
        'front': {4: (.05, -.05, -5, -14), 12: (-.02, -.40, 14, 10), 17: (-.13, -.46, 42, -30), 22: (-.29, -.64, 84, 34), 24: (-.30, -.64, 80, 30), 27: (-.30, -.66, 84, 34), 58: (-.30, -.66, 84, 34)},
        'own': {3: (0,), 11: (1,), 58: (1,)}, 'loose_l': {7: (-20, 70, 0), 11: (-14, 94, 50), 17: (-32, 88, 60), 22: (-8, 30, 45), 27: (-6, 12, 45), 58: (-6, 12, 45)}, 'loose_r': {7: (-20, 70, 0), 11: (-14, 94, 50), 17: (-34, 90, 60), 23: (-4, 24, 50), 28: (0, 0, 50), 58: (0, 0, 50)},
        'rear': {4: (.05, -.05, -4, -12), 12: (.0, -.15, 8, 14), 17: (.14, -.34, -14, -20), 22: (.28, -.62, -52, -46), 26: (.30, -.69, -86, -40), 58: (.30, -.69, -86, -40)},
        **{f'foot_rear_{s}': {12: (0, 0, 0), 19: (.12 + d, .0, 8), 26: (.36 + d, .045, 58), 30: (.37 + d, .045, 62), 58: (.37 + d, .045, 62)} for s, d in (('l', .03), ('r', -.09))},
        'spine': {4: (5, 0, 0), 12: (6, 0, 0), 20: (2, 0, 0), 25: (12, 0, 0), 30: (6, 0, 0), 38: (8, 0, 0), 58: (8, 0, 0)}, 'chest': {4: (5, 0, 0), 12: (6, 0, 0), 20: (2, 0, 0), 26: (12, 0, 6), 31: (6, 0, 4), 39: (8, 0, 5), 58: (8, 0, 5)},
        'head': {4: (12, 0, 4), 12: (2, 0, 0), 20: (4, 0, 0), 27: (20, 0, 10), 32: (12, 0, 8), 40: (17, 0, 10), 58: (17, 0, 10)}, 'fist': {5: (0, .02, .14), 12: (0, 0, .06), 20: (0, -.02, .13), 25: (0, -.12, .0), 58: (0, -.12, -.01)}, 'hand': {20: (0, 0, 0), 25: (16, 0, 0), 58: (18, 0, 0)}, 'pad': {5: (-8, 3, 0), 12: (-3, 0, 0), 20: (-8, 3, 0), 26: (0, 0, 0), 58: (0, 0, 0)},
        'banner': {5: (-6,), 12: (-8,), 20: (-20,), 26: (12,), 32: (-7,), 38: (-1,), 46: (-3,), 58: (-3,)},
        'head_fl': {5: (-14, 0, 0), 14: (18, 0, 0), 22: (-14, 0, 10), 28: (-12, 0, 20), 58: (-12, 0, 20)}, 'head_fr': {5: (-14, 0, 0), 14: (18, 0, 0), 22: (-14, 0, 6), 28: (-12, 0, 10), 58: (-12, 0, 10)},
        'head_rl': {5: (-14, 0, 0), 14: (14, 0, 0), 24: (24, 0, 10), 29: (-6, 0, 25), 58: (-6, 0, 25)}, 'head_rr': {5: (-14, 0, 0), 14: (14, 0, 0), 24: (24, 0, -8), 29: (-6, 0, -20), 58: (-6, 0, -20)}}),
    # It bursts as in WBC2, but in an orb of lightning, the magic of its attack (owner, 2026-12-27; T565). Struck, the king lifts the hammer; the orb
    # grows round him, lifts the throne off the shoulders and shakes it, the men go down under it; for two frames it draws in, then it bursts.
    'Burst': dict(last=58, events={'orb': 7, 'burst': 28}, keys={
        'litter': {4: (0, .05, -.06), 9: (0, 0, -.04), 13: (0, 0, .02), 20: (0, 0, .30), 26: (0, 0, .46), 28: (0, 0, .40), 58: (0, 0, .40)}, 'tilt': {4: (-2.5, 0, 0), 9: (1.5, 0, 0), 20: (-3, 0, 0), 28: (-4, 0, 0), 58: (-4, 0, 0)},
        'front': {4: (.05, -.06, -5, -14), 9: (0, -.05, 4, 4), 13: (0, -.06, 5, 0), 20: (-.08, -.26, 20, -34), 28: (-.12, -.33, 28, -44), 58: (-.12, -.33, 28, -44)},
        'rear': {4: (.05, -.06, -4, -12), 9: (0, -.05, 3, 4), 13: (0, -.06, 2, 0), 20: (.08, -.26, -12, -34), 28: (.12, -.33, -18, -44), 58: (.12, -.33, -18, -44)},
        'spine': {4: (6, 0, 0), 9: (4, 0, 0), 14: (3, 0, 0), 28: (2, 0, 0), 58: (2, 0, 0)}, 'chest': {4: (6, 0, 0), 9: (5, 0, 0), 14: (2, 0, 0), 28: (1, 0, 0), 58: (1, 0, 0)}, 'head': {4: (12, 0, 4), 9: (4, 0, 0), 14: (-2, 0, 0), 28: (-4, 0, 0), 58: (-4, 0, 0)},
        'pad': {4: (-2, 1, 0), 9: (-10, 4, 0), 14: (-26, 10, 0), 58: (-26, 10, 0)}, 'fist': {4: (0, -.02, .12), 9: (.02, -.05, .30), 14: (.03, -.02, .40), 58: (.03, -.02, .40)}, 'hand': {6: (-4, 10, 0), 14: (-16, 34, 0), 58: (-16, 34, 0)},
        'banner': {4: (-7,), 9: (9,), 15: (16,), 21: (-10,), 28: (20,), 58: (20,)},
        **{f'head_{m}': {5: (-14, 0, 0), 12: (-16, 0, z), 20: (10, 0, z / 2), 28: (14, 0, 0), 58: (14, 0, 0)} for m, z in zip(MEN, (-22, 22, -16, 16))}}),
}


def table(clip):
    """The state on every frame."""
    last = clip['last']; back = 'land' not in clip['events'] and 'burst' not in clip['events']; own = {c: {1: START[c], **k, **({last: START[c]} if back else {})} for c, k in clip['keys'].items()}; res = {}
    for f in range(1, last + 1):
        k = {**START, **{c: tuple(curve(list(t), [v[i] for v in t.values()], f) for i in range(len(START[c]))) for c, t in own.items()}}
        if 'burst' in clip['events']:
            b = clip['events']['burst']; grow = min(max((f - 7) / 18, 0), 1) * (f < b) * (-1) ** f; k['tilt'] = (k['tilt'][0] + .5 * grow, 1.3 * grow, 0); k['litter'] = (0, 0, k['litter'][2] + .010 * grow)
            if f > b: k['litter'] = (0, 0, UNDER); k['front'] = k['rear'] = (0, UNDER, 0, 0); k.update({f'foot_{p}_{s}': (0, UNDER, 0) for p, s in SIDES})
        res[f] = k
    return res


def main():
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'atdx.blend'))
    rig, sc = bpy.data.objects['Armature'], bpy.context.scene; mesh = bpy.data.objects['Titan']; names = [g.name for g in mesh.vertex_groups]; sc.render.fps = FPS; rig.animation_data_create(); info = {}
    men = {p: [v.index for v in mesh.data.vertices if any(names[g.group].startswith(p) for g in v.groups)] for p in PAIR.values()}
    for name in (*LOOPS, *KEYS):
        rig.animation_data.action = None; loop = name in LOOPS; clip = LOOPS[name] if loop else KEYS[name]; last = clip['frames'] + 1 if loop else clip['last']; poses = {}; worst = (0, 0)
        states = {f: clip['beat']((f - 1) / (last - 1)) for f in range(1, last + 1)} if loop else table(clip)
        for f, k in states.items(): worst = max(worst, (apply(rig, k), f)); poses[f] = {b.name: (b.matrix_basis.to_quaternion(), b.location.copy()) for b in rig.pose.bones}
        if 'land' in clip.get('events', {}):                                     # nobody sinks into the ground while he falls: his pair is held up by what is missing, smoothed over the neighbours
            for _ in range(3):
                up = {p: {} for p in PAIR.values()}
                for f, k in states.items():
                    apply(rig, k); bpy.context.view_layer.update(); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
                    for p in up: up[p][f] = max(0, -min(m.vertices[i].co.z for i in men[p]) - .004)
                print('HELD UP', {p: f'{max(u.values()) * 100:.1f} cm at frame {max(u, key=u.get)}' for p, u in up.items()})
                for f, k in states.items():
                    for p, u in up.items(): near = [max(u.get(g + h, 0) for h in (-1, 0, 1)) for g in (f - 1, f, f + 1)]; back, z, *more = k[p]; k[p] = (back, z + sum(near) / 3 * min((f - 1) / 4, 1), *more)
            for f, k in states.items(): apply(rig, k); poses[f] = {b.name: (b.matrix_basis.to_quaternion(), b.location.copy()) for b in rig.pose.bones}
        act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data.action = act; prev = {}
        for f, p in poses.items():
            for b in rig.pose.bones:
                q, at = p[b.name]
                if b.name in prev and q.dot(prev[b.name]) < 0: q.negate()
                prev[b.name] = q; b.rotation_quaternion = q; b.keyframe_insert('rotation_quaternion', frame=f)
                if b.name in ('body', *PAIR.values()): b.location = at; b.keyframe_insert('location', frame=f)
                else: b.location = (0, 0, 0)
        info[name] = dict(frames=[1, last], fps=FPS, loop=loop, **({'walkSpeed': clip['speed']} if clip.get('speed') else {}), **({'events': clip['events']} if 'events' in clip else {})); print(f'CLIP {name}: legs too short by at most {worst[0] * 100:.1f} cm (frame {worst[1]})')
    rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_start, sc.frame_end = 1, info['Idle']['frames'][1] - 1; sc.frame_set(1)
    json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'titan-clips.blend'), compress=True)


if __name__ == '__main__': main()
