"""Turn free motion capture into small source files for the shared skeleton (T182).

python3 mocap.py bvh <file.bvh> <first> <last> <out.json> "<credit>"      one averaged walk cycle (100STYLE files)
python3 mocap.py run <file.bvh> <first> <last> <out.json> "<credit>"      the same for a run captured in curves
python3 mocap.py part <file.bvh> <first> <last> <out.json> "<credit>" [face=<degrees>] [loop=<frames>] [mirror=1] [back=1] [ground=1 [cut=a,b,k] [straight=1]]   that part as it is, 30 a second (T648)
    face: which way is ahead, in degrees from where his hips look at the first frame, + = to his left; loop: how many frames
    before <first> are melted into the end, so that it closes; mirror: left and right change places;
    back: played from its last frame to its first, so that a man who gets up goes down (T727);
    ground: a leap without its flight: every frame comes down until some joint touches the floor, and that joint does not slide (T668);
    cut: (with ground) frames a to b of the piece, as when he flies, become k frames in which he goes straight from one pose to the other, faster and faster;
    straight: (with ground) his turns to the left and right are taken out, he goes down the way he looked
Files of CMU (their BVH release of 2010) are known by their names and may be used by all of these; frame 0 is their T-pose.
blender -b -P mocap.py -- glb <file.glb> <action> <out.json> "<credit>"   one clip as it is (Quaternius files)
blender -b -P mocap.py -- glb-loop <file.glb> <action> <out.json> "<credit>"   a walk or run in place that closes (Quaternius)

Output, one row per frame: `turns` = world turn of every bone from its T-pose
(quaternion wxyz), which fits any unit of humanoid.json because they all rest in
the same T-pose; `pelvis`, `foot_l`, `foot_r` = travel from the T-pose in leg
lengths (hip to ankle). Space of the skeleton: facing -Y, +Z up. A walk is in
place: the mean speed is taken out and given as `stride` per cycle.
"""
import json, sys
import numpy as np

SIDES = (('l', 'Left', 'L'), ('r', 'Right', 'R'))
BVH = {'pelvis': 'Hips', 'spine_01': 'Chest', 'spine_02': 'Chest3', 'spine_03': 'Chest4', 'neck_01': 'Neck', 'head': 'Head'}
GLB = {'pelvis': 'DEF-hips', 'spine_01': 'DEF-spine.001', 'spine_02': 'DEF-spine.002', 'spine_03': 'DEF-spine.003', 'neck_01': 'DEF-neck', 'head': 'DEF-head'}
for s, a, b in SIDES:
    BVH.update({f'clavicle_{s}': a + 'Collar', f'upperarm_{s}': a + 'Shoulder', f'lowerarm_{s}': a + 'Elbow', f'hand_{s}': a + 'Wrist', f'thigh_{s}': a + 'Hip', f'calf_{s}': a + 'Knee', f'foot_{s}': a + 'Ankle', f'ball_{s}': a + 'Toe'})
    GLB.update({f'clavicle_{s}': f'DEF-shoulder.{b}', f'upperarm_{s}': f'DEF-upper_arm.{b}', f'lowerarm_{s}': f'DEF-forearm.{b}', f'hand_{s}': f'DEF-hand.{b}', f'thigh_{s}': f'DEF-thigh.{b}', f'calf_{s}': f'DEF-shin.{b}', f'foot_{s}': f'DEF-foot.{b}', f'ball_{s}': f'DEF-toe.{b}'})
CMU = {'Hips': 'Hips', 'Chest': 'LowerBack', 'Chest3': 'Spine', 'Chest4': 'Spine1', 'Neck': 'Neck', 'Head': 'Head'}          # those of 100STYLE to those of CMU
for _, a, _ in SIDES: CMU.update({a + n: a + c for n, c in dict(Hip='UpLeg', Knee='Leg', Ankle='Foot', Toe='ToeBase', Collar='Shoulder', Shoulder='Arm', Elbow='ForeArm', Wrist='Hand').items()})
UE = {n: {'head': 'Head'}.get(n, n) for n in GLB}                                       # the second Quaternius library has Unreal's names
YUP = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)                         # Y up facing +Z to Z up facing -Y


def about(axis, degrees):
    a = np.radians(degrees); c, s, o, i = np.cos(a), np.sin(a), np.ones_like(a), np.zeros_like(a)
    return np.moveaxis(np.array({'X': [[o, i, i], [i, c, -s], [i, s, c]], 'Y': [[c, i, s], [i, o, i], [-s, i, c]], 'Z': [[c, -s, i], [s, c, i], [i, i, o]]}[axis]), -1, 0)


def quat(m):
    """Rotation matrices (..., 3, 3) to quaternions wxyz."""
    t = np.stack([1 + m[..., 0, 0] + m[..., 1, 1] + m[..., 2, 2], 1 + m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] + m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] - m[..., 1, 1] + m[..., 2, 2]], -1)
    a, b, c = m[..., 2, 1] - m[..., 1, 2], m[..., 0, 2] - m[..., 2, 0], m[..., 1, 0] - m[..., 0, 1]
    d, e, f = m[..., 0, 1] + m[..., 1, 0], m[..., 0, 2] + m[..., 2, 0], m[..., 1, 2] + m[..., 2, 1]
    rows = np.stack([np.stack([t[..., 0], a, b, c], -1), np.stack([a, t[..., 1], d, e], -1), np.stack([b, d, t[..., 2], f], -1), np.stack([c, e, f, t[..., 3]], -1)], -2)
    q = np.take_along_axis(rows, t.argmax(-1)[..., None, None].repeat(4, -1), -2)[..., 0, :]; return q / np.linalg.norm(q, axis=-1, keepdims=True)


def smooth(q):
    """Same turns, no sign jumps from frame to frame (axis 0)."""
    q = q.copy()
    for i in range(1, len(q)): q[i] *= np.where((q[i] * q[i - 1]).sum(-1, keepdims=True) < 0, -1, 1)
    return q


def read_bvh(path, first, last):
    names, parent, offset, channels, stack, end = [], [], [], [], [], False
    with open(path) as f:
        for line in f:
            t = line.split()
            if not t: continue
            if t[0] in ('ROOT', 'JOINT'): names.append(t[1]); parent.append(stack[-1] if stack else -1); offset.append(None); channels.append([])
            elif t[0] == 'End': end = True
            elif t[0] == '{': stack.append(-2 if end else len(names) - 1)
            elif t[0] == '}': stack.pop(); end = False
            elif t[0] == 'OFFSET' and not end: offset[-1] = [float(x) for x in t[1:]]
            elif t[0] == 'CHANNELS': channels[-1] = t[2:]
            elif t[0] == 'Frame': dt = float(t[2]); break
        data = np.array([[float(x) for x in l.split()] for i, l in enumerate(f) if first <= i < last])
    R, P, k = {}, {}, 0
    for n, p, o, ch in zip(names, parent, offset, channels):
        turn, move = np.tile(np.eye(3), (len(data), 1, 1)), np.tile(o, (len(data), 1))
        for c in ch:
            if c.endswith('position'): move[:, 'XYZ'.index(c[0])] = data[:, k]
            else: turn = turn @ about(c[0], data[:, k])
            k += 1
        R[n], P[n] = (turn, move) if p < 0 else (R[names[p]] @ turn, P[names[p]] + np.einsum('nij,j->ni', R[names[p]], o))
    if 'LeftUpLeg' in names:                                                     # CMU: other names, and turns from the T-pose in frame 0
        assert first == 0, 'CMU files are read from frame 0, their T-pose'
        R = {n: R[c] @ R[c][0].T for n, c in CMU.items()}; P = {n: P[c] for n, c in CMU.items()}
        return {n: YUP @ r @ YUP.T for n, r in R.items()}, {n: p @ YUP.T for n, p in P.items()}, {n: YUP @ p[0] for n, p in P.items()}, dt
    rest = {}
    for n, p, o in zip(names, parent, offset): rest[n] = np.array(o) + (rest[names[p]] if p >= 0 else 0)
    return {n: YUP @ r @ YUP.T for n, r in R.items()}, {n: p @ YUP.T for n, p in P.items()}, {n: YUP @ r for n, r in rest.items()}, dt


def close(v):
    """steps + 1 samples to a loop of `steps`: the difference between end and start is spread over the cycle."""
    k = np.linspace(-.5, .5, len(v)).reshape(-1, *[1] * (v.ndim - 1)); return (v - k * (v[-1] - v[0]))[:-1]


def ground(m):
    """What the standing foot covers in a cycle, in leg lengths: this must match the ground; the way of the hips comes out shorter."""
    go = (np.roll(m, -1, 0) - m)[:, 1:, 1] * len(m); return float(np.median(go[m[:, 1:, 2] < m[:, 1:, 2].min(0) + .012]))


def run_cycle(path, first, last, steps=48, turn=70, least=.85):
    """One averaged cycle of a run captured in curves: each cycle is straightened along its own arc, and left and right turns are weighed the same, so that he does not lean into one."""
    R, P, rest, dt = read_bvh(path, first, last); hips = R['Hips']
    leg = np.linalg.norm(rest['LeftHip'] - rest['LeftKnee']) + np.linalg.norm(rest['LeftKnee'] - rest['LeftAnkle'])
    yaw = np.unwrap(np.arctan2(-hips[:, 0, 1], hips[:, 1, 1])); ahead = np.stack([np.sin(yaw), -np.cos(yaw)], 1)
    gap = ((P['LeftAnkle'] - P['RightAnkle'])[:, :2] * ahead).sum(1); start = np.where((gap[:-1] < 0) & (gap[1:] >= 0))[0]
    found = []; floor = np.percentile(np.minimum(P['LeftAnkle'][:, 2], P['RightAnkle'][:, 2]), 5); middle = np.median(np.diff(start))
    for a, b in zip(start, start[1:]):
        if abs(b - a - middle) > .15 * middle: continue
        x = np.linspace(a, b, steps + 1); i = np.minimum(x.astype(int), len(yaw) - 2); w = x - i; mix = lambda v: v[i] + (v[i + 1] - v[i]) * w.reshape(-1, *[1] * (v.ndim - 1))
        go = (P['Hips'][b] - P['Hips'][a])[:2]; bend = yaw[b] - yaw[a]; face = np.arctan2(go[0], -go[1]) + bend * np.linspace(-.5, .5, steps + 1)          # heading along the arc
        face0 = ((face.mean() - yaw[a:b].mean()) + np.pi) % (2 * np.pi) - np.pi
        if abs(np.degrees(bend)) > turn or abs(face0) > .35: continue
        length = np.linalg.norm(go) * (bend / 2 / np.sin(bend / 2) if abs(bend) > 1e-3 else 1); way = np.stack([np.sin(face), -np.cos(face), 0 * face], 1)
        path_ = np.vstack([np.zeros(3), np.cumsum((way[1:] + way[:-1]) / 2, 0)]) * length / steps; back = about('Z', -np.degrees(face))
        home = np.mean(mix(P['Hips']) - path_, 0) * [1, 1, 0]; row = [np.einsum('nij,nj->ni', back, mix(P[j]) - home - path_) for j in ('Hips', 'LeftAnkle', 'RightAnkle')]
        row[0][:, 2] -= floor + rest['Hips'][2] - rest['LeftAnkle'][2]; row[1][:, 2] -= floor; row[2][:, 2] -= floor; row[1][:, 0] -= rest['LeftAnkle'][0]; row[2][:, 0] -= rest['RightAnkle'][0]
        found.append((bend, length / leg, (b - a) * dt, np.stack([quat(back @ R[BVH[n]][np.round(x).astype(int)]) for n in BVH], 1), np.stack(row, 1) / leg))
    fast = np.percentile([f[1] / f[2] for f in found], 75); found = [f for f in found if f[1] / f[2] > least * fast]                    # speeding up and slowing down left out
    left = np.array([f[0] > 0 for f in found]); weight = np.where(left, .5 / max(left.sum(), 1), .5 / max((~left).sum(), 1)); weight /= weight.sum(); mean = lambda k: sum(w * f[k] for w, f in zip(weight, found))
    ref = smooth(found[0][3]); q = close(sum(w * f[3] * np.where((f[3] * ref).sum(-1, keepdims=True) < 0, -1, 1) for w, f in zip(weight, found))); q /= np.linalg.norm(q, axis=-1, keepdims=True)
    m = close(mean(4)); stride = ground(m); print(f'{len(found)} cycles ({left.sum()} to the left), {mean(2):.2f} s, stride {stride:.2f} legs, hips {mean(1):.2f}')
    return dict(loop=True, seconds=round(float(mean(2)), 3), stride=round(stride, 4), cycles=len(found)), q, m


def walk_cycle(path, first, last, steps=48):
    R, P, rest, dt = read_bvh(path, first, last); hips = R['Hips']
    leg = np.linalg.norm(rest['LeftHip'] - rest['LeftKnee']) + np.linalg.norm(rest['LeftKnee'] - rest['LeftAnkle'])
    yaw = np.unwrap(np.arctan2(-hips[:, 0, 1], hips[:, 1, 1])); ahead = np.stack([np.sin(yaw), -np.cos(yaw)], 1)
    gap = ((P['LeftAnkle'] - P['RightAnkle'])[:, :2] * ahead).sum(1); start = np.where((gap[:-1] < 0) & (gap[1:] >= 0))[0]        # the left foot passes the right one
    turns, moves, stride, time = [], [], [], []; floor = np.percentile(np.minimum(P['LeftAnkle'][:, 2], P['RightAnkle'][:, 2]), 5)
    middle = np.median(np.diff(start))
    for a, b in zip(start, start[1:]):
        if abs(b - a - middle) > .06 * middle or abs(yaw[b] - yaw[a]) > .15: continue
        x = np.linspace(a, b, steps + 1); i = np.minimum(x.astype(int), len(yaw) - 2); w = x - i; mix = lambda v: v[i] + (v[i + 1] - v[i]) * w.reshape(-1, *[1] * (v.ndim - 1))
        go = P['Hips'][b, :2] - P['Hips'][a, :2]; face = np.arctan2(go[0], -go[1]); back = about('Z', np.array([-np.degrees(face)]))[0]       # walk towards -Y
        if abs(((yaw[a:b].mean() - face) + np.pi) % (2 * np.pi) - np.pi) > .35: continue
        home = P['Hips'][a:b].mean(0); drift = np.outer((x - (a + b) / 2) / (b - a), [*go, 0])
        turns.append(np.stack([quat(back @ R[BVH[n]][np.round(x).astype(int)]) for n in BVH], 1))
        flat = np.array([home[0], home[1], 0]); row = [(mix(P[j]) - flat - drift) @ back.T for j in ('Hips', 'LeftAnkle', 'RightAnkle')]
        row[0][:, 2] -= floor + rest['Hips'][2] - rest['LeftAnkle'][2]; row[1][:, 2] -= floor; row[2][:, 2] -= floor; row[1][:, 0] -= rest['LeftAnkle'][0]; row[2][:, 0] -= rest['RightAnkle'][0]
        moves.append(np.stack(row, 1) / leg); stride.append(np.linalg.norm(go) / leg); time.append((b - a) * dt)
    ref = smooth(turns[0]); q = close(sum(t * np.where((t * ref).sum(-1, keepdims=True) < 0, -1, 1) for t in turns)); q /= np.linalg.norm(q, axis=-1, keepdims=True); m = close(np.mean(moves, 0))
    print(f'{len(turns)} cycles, {np.mean(time):.2f} s, stride {np.mean(stride):.2f} legs')
    return dict(loop=True, seconds=round(float(np.mean(time)), 3), stride=round(float(np.mean(stride)), 4), cycles=len(turns)), q, m


def part(path, first, last, face=0, loop=0, mirror=0, fps=30, ground=0, cut=None, straight=0, back=0):
    """A piece of a capture as it is, turned so that he looks ahead; it begins over the origin."""
    R, P, rest, dt = read_bvh(path, 0, last + 2); n = round((last - first) * dt * fps); x = first + np.arange(n + 1) / fps / dt; x = x[::-1] if back else x; begin = round(x[0])
    leg = np.linalg.norm(rest['LeftHip'] - rest['LeftKnee']) + np.linalg.norm(rest['LeftKnee'] - rest['LeftAnkle']); hips = R['Hips'][begin]
    yaw = np.arctan2(-hips[0, 1], hips[1, 1]) + np.radians(face); back = about('Z', np.array([-np.degrees(yaw)]))[0]; floor = min(np.percentile(P[a + 'Ankle'][first:last, 2], 5) for _, a, _ in SIDES)
    at = lambda v, x: (lambda i: v[i] + (v[i + 1] - v[i]) * (x - i)[:, None])(np.minimum(x.astype(int), len(v) - 2))
    def take(x):
        q = np.stack([smooth(quat(back @ R[BVH[b]][np.round(x).astype(int)])) for b in BVH], 1); home = [*P['Hips'][begin, :2], 0]
        m = np.stack([(at(P[j], x) - home) @ back.T for j in ('Hips', 'LeftAnkle', 'RightAnkle')], 1); m[:, 0, 2] -= rest['Hips'][2] - rest['LeftAnkle'][2]; m[:, :, 2] -= floor
        for i, j in ((1, 'LeftAnkle'), (2, 'RightAnkle')): m[:, i, :2] -= (rest[j] - rest['Hips'])[:2]
        return q, m / leg
    q, m = take(x)
    if ground:                                                                   # how low each joint ever gets is where its flesh lies on the floor
        hip = m[:, 0] * leg
        if straight:                                                             # where belly and spine point together: right upright and when he lies on his face
            w_, x_, y_, z_ = q[:, 0].T; ahead = np.stack([2 * (x_ * z_ + w_ * y_) - 2 * (x_ * y_ - w_ * z_), 2 * (y_ * z_ - w_ * x_) - (1 - 2 * (x_ * x_ + z_ * z_))], 1); turn = np.unwrap(np.arctan2(ahead[:, 0], -ahead[:, 1])); h = -(turn - turn[0]) / 2; print('turned', np.degrees(turn).round(), 'degrees')
            c, d = np.cos(h)[:, None], np.sin(h)[:, None]; q = np.stack([c * q[..., 0] - d * q[..., 3], c * q[..., 1] - d * q[..., 2], c * q[..., 2] + d * q[..., 1], c * q[..., 3] + d * q[..., 0]], -1)
        if cut:
            a, b, k = (int(c) for c in cut); w = (np.arange(1, k)[:, None] / k) ** 1.6; to = q[b] * np.where((q[b] * q[a]).sum(-1, keepdims=True) < 0, -1, 1); mid = q[a] * (1 - w[:, None]) + to * w[:, None]; mid /= np.linalg.norm(mid, axis=-1, keepdims=True)
            q, hip = np.concatenate([q[:a + 1], mid, q[b:]]), np.concatenate([hip[:a + 1], hip[a] * (1 - w) + hip[b] * w, hip[b:]]); q = np.stack([smooth(q[:, i]) for i in range(q.shape[1])], 1)
        bone, up_of = {v: i for i, v in enumerate(BVH.values())}, dict(Chest='Hips', Chest3='Chest', Chest4='Chest3', Neck='Chest4', Head='Neck'); p = {'Hips': hip + rest['Hips']}
        for _, a, _ in SIDES: up_of.update({a + 'Hip': 'Hips', a + 'Knee': a + 'Hip', a + 'Ankle': a + 'Knee', a + 'Toe': a + 'Ankle', a + 'Collar': 'Chest4', a + 'Shoulder': a + 'Collar', a + 'Elbow': a + 'Shoulder', a + 'Wrist': a + 'Elbow'})
        for j, u in up_of.items(): r, v = q[:, bone[u]], np.broadcast_to(rest[j] - rest[u], (len(q), 3)); c = np.cross(r[:, 1:], v); p[j] = p[u] + v + 2 * (r[:, :1] * c + np.cross(r[:, 1:], c))
        J = [j for j in p if not j.endswith(('Shoulder', 'Collar', 'Hip'))]; ankles = [a + 'Ankle' for _, a, _ in SIDES]; p0 = p; p = np.stack([p[j] for j in J], 1); soft = np.hanning(9)[1:-1]; soft /= soft.sum()
        up = p[:, :, 2] - p[:, :, 2].min(0); k = [J.index(j) for j in ankles]; up[:, k] = p[:, k, 2] - min(rest[j][2] for j in ankles); low = up.argmin(1); down = up.min(1); go = np.zeros((len(p), 2))
        for i in range(1, len(p)): go[i] = p[i, low[i - 1], :2] - p[i - 1, low[i - 1], :2]
        off = np.column_stack([np.cumsum(go, 0), down]); off = np.stack([np.convolve(np.pad(c, 3, 'edge'), soft, 'valid') for c in off.T], 1); print('flight taken out', np.round(down.max() / leg, 2), 'legs; touches', [J[i] for i in low])
        m = np.stack([p0[j] - rest[j] - off for j in ('Hips', *ankles)], 1) / leg
        for i, (_, a, _) in enumerate(SIDES): d = p0[a + 'Knee'] - p0[a + 'Ankle']; m[:, i + 1, 2] += .07 * (1 - (d[:, 2] / np.linalg.norm(d, axis=1)) ** 2) ** 2      # a shin that lies rests on its calf
    if loop:                                                                     # its last frames turn into those before the first
        k = round(loop * dt * fps); q0, m0 = take(x[:k] - k / fps / dt); w = np.linspace(0, 1, k + 1)[1:, None, None]; w = w * w * (3 - 2 * w); e = len(q) - k - 1
        q0 = q0 * np.where((q0 * q[e:e + k]).sum(-1, keepdims=True) < 0, -1, 1); q[e:e + k] = q[e:e + k] * (1 - w) + q0 * w; m[e:e + k] = m[e:e + k] * (1 - w) + m0 * w; q, m = q[:-1], m[:-1]
        q /= np.linalg.norm(q, axis=-1, keepdims=True)
    if mirror:
        swap = [list(BVH).index(b[:-2] + {'_l': '_r', '_r': '_l'}[b[-2:]] if b[-2:] in ('_l', '_r') else b) for b in BVH]; q = q[:, swap] * [1, 1, -1, -1]; m = m[:, [0, 2, 1]] * [-1, 1, 1]
    return dict(loop=bool(loop), seconds=round((len(q) if loop else len(q) - 1) / fps, 3), stride=0), q, m


def glb_clip(path, action):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=path); rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); sc = bpy.context.scene
    act = bpy.data.actions[action]; rig.animation_data_create(); rig.animation_data.action = act
    if act.slots: rig.animation_data.action_slot = act.slots[0]
    names = GLB if 'DEF-hips' in rig.data.bones else UE
    unit = lambda m: np.array((rig.matrix_world @ m).to_quaternion().to_matrix()); spot = lambda m: np.array((rig.matrix_world @ m).translation)
    rest = {n: rig.data.bones[b].matrix_local for n, b in names.items()}; h = {n: spot(m) for n, m in rest.items()}; leg = np.linalg.norm(h['thigh_l'] - h['calf_l']) + np.linalg.norm(h['calf_l'] - h['foot_l']); q, m = [], []
    f0, f1 = (round(x) for x in act.frame_range)
    for f in range(f0, f1 + 1):
        sc.frame_set(f); now = {n: rig.pose.bones[b].matrix.copy() for n, b in names.items()}
        q.append(quat(np.stack([unit(now[n]) @ unit(rest[n]).T for n in GLB]))); m.append([(spot(now[n]) - h[n]) / leg for n in ('pelvis', 'foot_l', 'foot_r')])
    return dict(loop=False, seconds=round((f1 - f0) / sc.render.fps, 3)), smooth(np.array(q)), np.array(m)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    if args[0] in ('bvh', 'run'): info, q, m = {'bvh': walk_cycle, 'run': run_cycle}[args[0]](args[1], int(args[2]), int(args[3])); out, credit = args[4:6]
    elif args[0] == 'part': info, q, m = part(args[1], int(args[2]), int(args[3]), **{k: [float(x) for x in v.split(',')] if ',' in v else float(v) for k, v in (a.split('=') for a in args[6:])}); out, credit = args[4:6]
    else: info, q, m = glb_clip(*args[1:3]); out, credit = args[3:5]
    if args[0] == 'glb-loop': q, m = close(q), close(m); q /= np.linalg.norm(q, axis=-1, keepdims=True); info.update(loop=True, stride=round(ground(m), 4)); print('LOOP', info)
    row = lambda a: [round(float(x), 5) for x in np.ravel(a)]
    with open(out, 'w') as f:
        json.dump(dict(format='warlords-mocap', version=1, credit=credit, **info, bones=list(BVH)), f, indent=1); f.seek(f.tell() - 2)
        for k, key in enumerate(('pelvis', 'foot_l', 'foot_r')): f.write(f',\n "{key}": ' + json.dumps([row(r) for r in m[:, k]]))
        f.write(',\n "turns": [\n  ' + ',\n  '.join(json.dumps(row(r)) for r in q) + '\n ]\n}\n')
    json.load(open(out))
