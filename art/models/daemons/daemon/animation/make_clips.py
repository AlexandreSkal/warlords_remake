"""Key the clips of the Daemon after the WBC2 unit AADE (T313).

blender -b --python-exit-code 1 -P make_clips.py -- <dir of rig/body: daemon.blend, grip.json> <out dir>
He never stands (owner, T244): every clip but the end of Death is in the air, and the height is in the clip
(pelvis key). Idle, Walk and Run are one soft or strong wing beat written as waves: the root leads, wrist and
tip follow. Attack and Death are tables of key poses, numbered in frames, with cubic curves between them.
In Attack and Death the lash has no keys: chain.py of the Minotaur lets it swing from the hand
and its tip is pulled along a path (guide).

Blender axes, metres, degrees; he faces -Y, his left is +X:
  at      pelvis from rest: left, back, up           lean    pelvis, chest, head (+ forward)
  legs    thigh, calf, foot of the left leg, then of the right one (+ back)
  yaw     chest to his left   roll  whole body, + leans to his left   side  head turned on the neck
  r_at    right fist from the shoulder; r_to where the lash leaves it; r_face the fingers; r_elbow the elbow
  l_up, l_fore  direction of the left upper arm and forearm
  wing_l, wing_r  beat of the three bones, then fold of the three (rig/poses.py)
  coil    direction of the first bone of the lash, then the turn of each next one, for the lash in loops
"""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../../../../pipeline/tools'), os.path.join(HERE, '../../../minotaurs/minotaur/animation'), os.path.join(HERE, '../rig')]
import chain, poses
from captured import curve
turn, basis = poses.turn, poses.basis
FPS, SIDES = 24, (('l', 1), ('r', -1))
chain.BALL, chain.LINK, chain.HEAVY = .03, .03, 1.6                              # a lash, not a ball: the tip is the lightest piece
chain.BODY = (('thigh_l', 'calf_l', .20), ('thigh_r', 'calf_r', .20), ('calf_l', 'foot_l', .17), ('calf_r', 'foot_r', .17), ('pelvis', 'spine_03', .36), ('spine_03', 'head', .30))

GLIDE = dict(at=(0, 0, 1.25), lean=(62, 50, 10), legs=(70, 86, 118, 80, 100, 126), yaw=(0,), roll=(0,), side=(0,),
             r_at=(-.06, -.52, -.64), r_to=(0, -.80, .60), r_face=(-.05, -.60, -.80), r_elbow=(-.9, .4, .2), l_up=(.52, -.62, -.60), l_fore=(.10, -.80, -.58),
             wing_l=(22, 6, -10, 0, 0, 0), wing_r=(22, 6, -10, 0, 0, 0), coil=(0, -.25, -.97, 48))
FLY = {**GLIDE, 'at': (0, 0, 1.30), 'lean': (76, 66, 16), 'legs': (82, 94, 128, 90, 106, 134), 'l_up': (.50, -.70, -.52), 'l_fore': (.12, -.90, -.42), 'r_at': (-.08, -.60, -.56)}


def beat(base, middle, reach, up, bob, sway):
    """One wing beat, w from 0 to 1. middle, reach: of the three bones; up: how far the wing folds on the way up; bob: metres the body rises and sinks."""
    def at(w):
        k = {c: list(v) for c, v in base.items()}; a = 2 * math.pi * w
        wing = [m + r * math.cos(a - i * .55) for i, (m, r) in enumerate(zip(middle, reach))] + [up * u * (1 - math.sin(a - .5)) / 2 for u in (.3, 1, .7)]
        k['wing_l'] = k['wing_r'] = wing; k['at'][2] -= bob * math.sin(a); s = math.sin(a - .7)
        k['lean'] = [x + sway * y * s for x, y in zip(k['lean'], (-1, -1.6, .3))]
        k['legs'] = [x + sway * y * math.sin(a - z) for x, y, z in zip(k['legs'], (1, 2, 2.4, -.6, 1.6, 2.2), (1.2, 1.7, 2.2, 1.5, 2, 2.5))]
        for c, y in (('r_at', .012), ('l_up', .02), ('l_fore', .03)): k[c][2] += y * sway * math.sin(a - 1.3)
        k['coil'][1] += .05 * sway * math.sin(a - 1.6); k['coil'][3] += 1.2 * sway * math.sin(a - 2.1)
        return k
    return at


IDLE = beat(GLIDE, (20, 2, -8), (9, 17, 9), 5, .045, 1)
START = IDLE(0)
ARM = lambda at, to, face, elbow: dict(r_at=at, r_to=to, r_face=face, r_elbow=elbow)
LEFT = lambda up, fore: dict(l_up=up, l_fore=fore)
BOTH = lambda *w: dict(wing_l=w, wing_r=w)
SPLAT = dict(at=(0, .10, -1.13), lean=(90, 92, 84), legs=(91, 88, 142, 87, 86, 137), yaw=(6,), roll=(0,), side=(48,), **ARM((-.55, -.62, .02), (-.35, -.93, 0), (-.6, -.8, -.1), (-1, .3, .3)), **LEFT((.93, -.35, -.05), (.45, -.89, -.02)),
             wing_l=(-10, -42, -8, 6, 14, 10), wing_r=(-11, -42, -18, 10, 24, 14))
CRACK = ((17, .6, 5.9), (19, 1.2, 5.6), (21, 2.6, 4.3), (23, 3.2, 2.6), (25, 3.2, 1.3), (27, 2.8, .8), (31, 2.2, .7))                       # Attack: where the tip is pulled to: frame, ahead, up
crack = {f: V((-.35, -curve([c[0] for c in CRACK], [c[1] for c in CRACK], f), curve([c[0] for c in CRACK], [c[2] for c in CRACK], f))) for f in range(17, 32)}
CLIPS = {
    # Stand sheet: he hangs in the air with open wings and hardly moves; ours beats them softly.
    'Idle': dict(wbc2='stand', frames=40, beat=IDLE),
    # Slow flight, more upright, for when he is slowed.
    'Walk': dict(wbc2='w', frames=28, speed=300, beat=beat({**GLIDE, 'at': (0, 0, 1.35), 'lean': (46, 34, 6), 'legs': (40, 72, 106, 56, 90, 118)}, (18, -8, -4), (22, 30, 18), 14, .09, 2)),
    # Sheet w: body level, one full beat, tips from high above him to far below.
    'Run': dict(wbc2='w', frames=20, speed=600, beat=beat(FLY, (16, -16, -6), (28, 36, 22), 20, .11, 2.4)),
    # Sheet f: the coil falls open, the arm goes back and up while the wings beat down, then arm and lash come over and down in front with the wings high; he dives to reach.
    'Attack': dict(wbc2='f', hit=25, guide=crack, wbc2Frames=[1, 3, 5, 7, 9, 11, 14, 16, 19, 21, 23, 24, 25, 28, 31, 34], keys={
        1: {},
        5: dict(at=(0, .04, 1.22), lean=(50, 38, 8), legs=(56, 80, 112, 70, 98, 124), yaw=(-8,), **ARM((-.40, .02, -.72), (-.10, -.70, -.70), (-.10, -.60, -.80), (-.8, .6, .1)), **LEFT((.62, -.62, -.40), (.25, -.90, -.30)), **BOTH(34, 12, 0, 0, 0, 0)),
        9: dict(at=(0, .12, 1.28), lean=(40, 26, 6), legs=(34, 70, 104, 58, 96, 122), yaw=(-22,), **ARM((-.68, .22, -.12), (-.45, .40, -.10), (-.50, -.40, -.75), (-.6, .8, -.2)), **LEFT((.66, -.72, -.05), (.35, -.92, .10)), **BOTH(16, -14, -4, 0, 0, 0)),
        13: dict(at=(0, .14, 1.40), lean=(34, 20, 6), legs=(18, 64, 100, 48, 92, 118), yaw=(-28,), **ARM((-.50, .06, .60), (.10, .62, .78), (-.40, -.70, .60), (-1, .1, -.2)), **LEFT((.66, -.74, .02), (.40, -.90, .15)), **BOTH(4, -34, -16, 0, 0, 0)),
        17: dict(at=(0, .06, 1.34), lean=(38, 28, 10), legs=(26, 66, 100, 52, 92, 118), yaw=(-16,), **ARM((-.32, -.16, .74), (.05, .10, .99), (-.05, -.98, .20), (-1, 0, .1)), **LEFT((.72, -.60, -.10), (.45, -.85, 0)), **BOTH(12, -22, -20, 0, 10, 8)),
        20: dict(at=(0, -.06, 1.12), lean=(48, 44, 18), legs=(36, 72, 98, 58, 96, 122), yaw=(4,), **ARM((-.10, -.68, .28), (.05, -.72, .69), (.02, -.70, -.71), (-1, 0, .2)), **LEFT((.76, -.30, -.50), (.55, -.70, -.30)), **BOTH(24, 0, -10, 0, 8, 8)),
        23: dict(at=(0, -.16, .80), lean=(58, 58, 24), legs=(44, 78, 104, 66, 100, 126), yaw=(16,), **ARM((.02, -.76, -.24), (.05, -.98, -.12), (.04, -.12, -.99), (-.9, .2, .3)), **LEFT((.74, -.08, -.66), (.62, -.50, -.60)), **BOTH(36, 14, 0, 0, 0, 0)),
        26: dict(at=(0, -.16, .74), lean=(62, 62, 24), legs=(52, 82, 108, 72, 102, 128), yaw=(20,), **ARM((.06, -.66, -.46), (.05, -.96, -.28), (.04, -.28, -.96), (-.9, .3, .3)), **LEFT((.72, -.04, -.69), (.60, -.45, -.66)), **BOTH(38, 18, 4, 0, 0, 0)),
        30: dict(at=(0, -.08, .92), lean=(60, 56, 18), legs=(60, 84, 112, 76, 102, 128), yaw=(10,), **ARM((-.02, -.60, -.56), (.02, -.92, .10), (0, -.50, -.86), (-.9, .4, .2)), **LEFT((.62, -.36, -.68), (.35, -.68, -.64)), **BOTH(20, -6, -10, 0, 0, 0)),
        35: dict(at=(0, -.02, 1.18), lean=(61, 52, 12), yaw=(2,), **BOTH(16, -4, -14, 0, 4, 4)), 41: {}}),
    # WBC2 has no fall: he bursts into fire. Ours is struck, loses the air, drops on his chest and lies there with open wings.
    'Death': dict(wbc2='d', settle=30, guide={f: V((-1.3 - .03 * (f - 14), -1.9 - .05 * (f - 14), max(3.4 - .0105 * (f - 14) ** 2, .04))) for f in range(14, 39)}, keys={
        1: {},
        8: dict(at=(0, .12, 1.32), lean=(30, 8, -22), legs=(36, 70, 100, 54, 90, 116), yaw=(10,), roll=(4,), **ARM((-.62, .02, .16), (-.50, -.60, .60), (-.6, -.6, .3), (-.8, .6, -.2)), **LEFT((.86, .10, .30), (.70, -.40, .60)), wing_l=(40, 22, 6, 0, 0, 0), wing_r=(34, 14, 0, 0, 6, 0)),
        14: dict(at=(0, .14, 1.12), lean=(38, 26, 14), legs=(20, 58, 92, 44, 84, 112), yaw=(14,), roll=(10,), side=(10,), **ARM((-.60, -.16, .30), (-.40, -.50, .70), (-.6, -.7, .2), (-.8, .6, .1)), **LEFT((.80, -.05, .55), (.60, -.30, .75)), wing_l=(44, 34, 18, 0, 8, 6), wing_r=(42, 28, 14, 4, 14, 10)),
        20: dict(at=(0, .10, .30), lean=(62, 58, 44), legs=(48, 70, 104, 60, 92, 120), yaw=(12,), roll=(9,), side=(22,), **ARM((-.58, -.42, .36), (-.40, -.80, .50), (-.6, -.75, .1), (-.9, .4, .3)), **LEFT((.80, -.40, .42), (.50, -.70, .50)), wing_l=(52, 38, 22, 4, 12, 10), wing_r=(48, 34, 20, 8, 18, 12)),
        27: {**SPLAT, 'at': (0, .10, -1.00), 'lean': (84, 82, 66), 'legs': (76, 80, 118, 72, 88, 118), 'roll': (4,), 'side': (36,), 'wing_l': (46, 28, 18, 6, 12, 10), 'wing_r': (42, 24, 16, 8, 20, 12)},
        30: {**SPLAT, 'legs': (100, 112, 140, 96, 118, 134), 'wing_l': (24, 8, 12, 6, 14, 10), 'wing_r': (20, 6, 12, 10, 22, 14)},
        36: {**SPLAT, 'wing_l': (-8, -36, -8, 6, 14, 10), 'wing_r': (-9, -32, -14, 10, 24, 14)}, 40: {**SPLAT, 'wing_l': (-7, -32, -4, 6, 14, 10), 'wing_r': (-8, -28, -10, 10, 24, 14)}, 45: SPLAT, 64: SPLAT}),
}


def flat(k):
    return {c: tuple(v) for c, v in k.items()}


def main():
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); grip = json.load(open(os.path.join(src, 'grip.json')))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'daemon.blend')); rig, mesh, sc = bpy.data.objects['Armature'], bpy.data.objects['Daemon'], bpy.context.scene; sc.render.fps = FPS
    rig.animation_data_clear()
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    B = rig.data.bones; rest = {b.name: b.matrix_local.to_3x3() for b in B}; H = {b.name: b.head_local.copy() for b in B}; par = {b.name: b.parent.name if b.parent else None for b in B}
    H['weapon_r'] = H['hand_r']; joints = [H[b] for b in poses.LASH] + [V(grip['whip']['end'])]; lash = [(b - a).normalized() for a, b in zip(joints, joints[1:])]; g = grip['r']
    part = np.array([d.value for d in mesh.data.attributes['part'].data]); cloth = np.array([d.value for d in mesh.data.attributes['cloth'].data]); names = {v.index: v.name for v in mesh.vertex_groups}
    main_ = np.array([names[max(v.groups, key=lambda x: x.weight).group] for v in mesh.data.vertices])
    trunk = (part == 0) & (cloth != 3) & (cloth != 1) & ~np.array([n.startswith(('hand', 'lowerarm', 'upperarm')) for n in main_]); wing = {s: [np.isin(main_, [f'wing_{s}_{i:02d}' for i in range(j, 4)]) for j in (1, 2, 3)] for s in 'lr'}
    arms = {s: np.isin(main_, [f'hand_{s}', f'lowerarm_{s}']) & (part == 0) for s in 'lr'}
    for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'

    def skin():
        m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); return co.reshape(-1, 3)

    def pose(k, aimed=None):
        """World turns and heads of all bones but the lash."""
        roll = Matrix.Rotation(math.radians(k['roll'][0]), 3, 'Y'); l = k['legs']
        T = poses.body(*k['lean'], (l[0], l[3]), (l[1], l[4]), (l[2], l[5]), k['yaw'][0]); T = {b: roll @ t for b, t in T.items()}; T['root'] = Matrix.Identity(3)
        T['head'] = T['head'] @ Matrix.Rotation(math.radians(k['side'][0]), 3, 'Z'); T['neck_01'] = T['neck_01'] @ Matrix.Rotation(math.radians(k['side'][0] * .5), 3, 'Z')
        for s, o in SIDES:
            t = T['spine_03']; w = k['wing_' + s]
            for i, b in enumerate(poses.WINGS[s]): t = t @ turn(0, w[i + 3] * o, w[i] * o); T[b] = t
        P = {'root': H['root'], 'pelvis': H['pelvis'] + V(k['at'])}
        def heads():
            for b in B:
                n = b.name
                if n.startswith('whip'): continue
                q = par[n]; T.setdefault(n, T[q]) if q else None
                if n not in ('root', 'pelvis'): P[n] = P[q] + T[q] @ (H[n] - H[q])
        for b in ('clavicle_l', 'clavicle_r'): T[b] = T['spine_03']
        low = (-.3, -1, .1)
        for b, d in (('upperarm_l', k['l_up']), ('lowerarm_l', k['l_fore'])): T[b] = basis(d, low) @ basis((1, 0, 0), (0, -1, 0)).inverted()
        T['hand_l'] = T['lowerarm_l']; T.update(dict.fromkeys(('upperarm_r', 'lowerarm_r', 'hand_r'), T['spine_03'])); heads()
        hand = (aimed or basis(k['r_to'], k['r_face'])) @ basis(g['along'], g['away']).inverted(); info = poses.arm(rig, T, 'r', hand, (g['at'], P['upperarm_r'] + V(k['r_at']), k['r_elbow']), P['upperarm_r'])
        heads(); T['weapon_r'], P['weapon_r'] = T['hand_r'], P['hand_r']; return T, P, info

    def coiled(k, hand):
        to = V(k['coil'][:3]).normalized(); t = (hand @ lash[0]).rotation_difference(to).to_matrix() @ hand; r = [t]
        for _ in range(5): t = Matrix.Rotation(math.radians(k['coil'][3]), 3, 'X') @ t; r.append(t)
        return r

    def key(f, T, P, whip, prev):
        world = {**T, **dict(zip(poses.LASH, whip))}
        for b in B:
            n, q = b.name, par[b.name]; r = (rest[n].inverted() @ (world[q].inverted() if q else Matrix.Identity(3)) @ world[n] @ rest[n]).to_quaternion()
            if n in prev and r.dot(prev[n]) < 0: r.negate()
            prev[n] = r; p = rig.pose.bones[n]; p.rotation_quaternion = r; p.keyframe_insert('rotation_quaternion', frame=f)
        p = rig.pose.bones['pelvis']; p.location = rest['pelvis'].inverted() @ (P['pelvis'] - H['pelvis']); p.keyframe_insert('location', frame=f)

    info, start = {}, None
    for name, clip in CLIPS.items():
        act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act; loop = 'beat' in clip
        if loop: last = clip['frames'] + 1; states = {f: (flat(clip['beat']((f - 1) / (last - 1))), None) for f in range(1, last + 1)}
        else:
            keys = {f: flat({**START, **k}) for f, k in clip['keys'].items()}; xs = sorted(keys); last = xs[-1]; q = [basis(keys[x]['r_to'], keys[x]['r_face']).to_quaternion() for x in xs]
            for a, b in zip(q, q[1:]):
                if a.dot(b) < 0: b.negate()
            states = {f: ({c: tuple(curve(xs, [keys[x][c][i] for x in xs], f) for i in range(len(START[c]))) for c in START}, Quaternion([curve(xs, [k[i] for k in q], f) for i in range(4)]).normalized().to_matrix()) for f in range(1, last + 1)}
        solved = {f: pose(*s) for f, s in states.items()}
        if 'settle' in clip:                                                     # what lies on the ground touches it and is never in it: first the body, then arms and wings
            fix, land = {}, clip['settle']
            for f in (*range(land, last + 1), *range(land - 6, land)):           # on the ground first; the frames before it take a growing part of the same change
                k = {c: list(v) for c, v in states[f][0].items()}; w = float(f >= land)
                if f < land: k = {c: [x + (b - a) * (f - land + 6) / 6 for x, a, b in zip(v, states0[c], fix[land][c])] for c, v in k.items()}
                elif f == land: states0 = states[land][0]
                for _ in range(5):
                    s = pose(k, states[f][1]); key(f, *s[:2], [s[0]['hand_r']] * 6, {}); sc.frame_set(f); bpy.context.view_layer.update(); co = skin(); low = co[trunk, 2].min(); k['at'][2] -= low * (w if low > 0 else 1)
                    for s_, o in SIDES:
                        lo = co[arms[s_], 2].min() - low * (w if low > 0 else 1)
                        if s_ == 'r': k['r_at'][2] -= (lo - .01) * (w if lo > .01 else 1)
                        else: k['l_up'][2] -= (lo - .01) * .9 * (w if lo > .01 else 1); k['l_fore'][2] -= (lo - .01) * .6 * (w if lo > .01 else 1)
                        for i in (0, 1, 2):
                            lo = co[wing[s_][i], 2].min()
                            if lo < .01: k['wing_' + s_][i] += (.01 - lo) * (18, 26, 40)[i]
                fix[f] = k
            for f, k in fix.items():                                             # evenly over the neighbours
                near = [fix.get(j, fix[last] if j > last else {c: list(v) for c, v in states[j][0].items()}) for j in (f - 1, f, f + 1)]
                states[f] = ({c: tuple(np.dot((.25, .5, .25), [n[c][i] for n in near]) if c not in ('at',) else k[c][i] for i in range(len(k[c]))) for c in k}, states[f][1]); solved[f] = pose(*states[f])
        if loop: whips = {f: coiled(states[f][0], solved[f][0]['hand_r']) for f in states}
        else: whips, tips = chain.swing({f: s[:2] for f, s in solved.items()}, last, False, joints, H, start, clip.get('guide', {}), back=name != 'Death', still=40); print('TIP', name, ' '.join(f'{f}:{-b.y:.2f},{-b.x:.2f},{b.z:.2f}' for f, b in tips.items()))
        if name == 'Idle': start = whips[1]
        prev = {}; [key(f, *solved[f][:2], whips[f], prev) for f in range(1, last + 1)]
        far = max(solved, key=lambda f: solved[f][2]['reach missing']); print('CLIP', name, last, far, solved[far][2])
        n = {'stand': 16, 'w': 16, 'd': 10}.get(clip['wbc2']); info[name] = dict(frames=[1, last], fps=FPS, loop=loop, wbc2=clip['wbc2'], wbc2Frames=clip.get('wbc2Frames') or [1 + round(i * (last - 1) / (n if loop else n - 1)) for i in range(n)])
        if 'speed' in clip: info[name].update(flySpeed=clip['speed'])
        if 'hit' in clip: info[name]['events'] = {'hit': clip['hit']}
    rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_start, sc.frame_end = 1, info['Idle']['frames'][1] - 1; sc.frame_set(1)
    json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'daemon-clips.blend'), compress=True)


main()
