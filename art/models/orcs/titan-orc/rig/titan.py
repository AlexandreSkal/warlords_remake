"""Bones, weights and poses of the Titan of the Orcs: the stone lizard of the Basilisk with a rider on its back (T676).

The lizard keeps its 22 bones, its weights and its poses (minotaurs/basilisk/rig/lizard.py); 12 more carry the rider, the standard and the grip, 34 in all.
Metres, facing -Y, +X his own left. At rest every axis is that of the world and the rider sits as he was modelled: + about X dips the front.
"""
import math, os, sys
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../high'), os.path.join(HERE, '../../../minotaurs/basilisk/rig')]
import lizard, put
from lizard import LEVEL, frame, ramp, turn
B, S = put.BIG, put.SEAT
at = lambda x, y, z: Vector((S.x + x * B, S.y + y * B, S.z + z * B))                                            # from the frame of seated.npz
CROSS = put.STANDARD.translation.copy(); HANG = put.STANDARD @ Vector((0, 0, (1440 - 385) / 1950))              # where the poles cross; the cord the banner hangs from
SHOULDER, ELBOW, WRIST = (.300, .025, .670), (.340, -.120, .450), (.200, -.330, .372)                          # his left arm as seat.py bends it; joints() reads the true ones
RIDER = [('r_pelvis', 'spine_02', (0, .020, .100)), ('r_chest', 'r_pelvis', (0, .030, .250)), ('r_head', 'r_chest', (0, .030, .800))]


def joints(npz):
    """The arm of seated.npz; both sides are mirrors."""
    global BONES, PARENT, JOINT
    arm = {k: at(*(float(v) for v in npz[k])) for k in ('shoulder', 'elbow', 'wrist')}; arm = {k: Vector((abs(v.x), v.y, v.z)) for k, v in arm.items()}
    B_ = [(n, up, at(*p)) for n, up, p in RIDER]
    for s, k in (('l', 1), ('r', -1)):
        for n, up, j in (('r_upperarm', 'r_chest', 'shoulder'), ('r_lowerarm', 'r_upperarm_' + s, 'elbow'), ('r_hand', 'r_lowerarm_' + s, 'wrist')): v = arm[j]; B_.append((f'{n}_{s}', up, Vector((k * v.x, v.y, v.z))))
    B_ += [('standard', 'r_pelvis', CROSS), ('banner', 'standard', HANG), ('grip', 'r_pelvis', put.GRIP.copy())]
    BONES = list(lizard.BONES) + [(n, up, p, LEVEL) for n, up, p in B_]; PARENT = {n: up for n, up, *_ in BONES}; JOINT = {n: p for n, _, p, _ in BONES}; return BONES


def weights(co, edges, part, npz, skin):
    """part: as in make_light.py. The lizard by lizard.py; the rider as seat.py turned the high model, read from its nearest points; the rest stiff on its own bone.
    skin(M): what lizard.horns needs to know is done by the caller, on the points of the lizard."""
    from mathutils.kdtree import KDTree
    names = [b[0] for b in BONES]; col = {n: i for i, n in enumerate(names)}; M = np.zeros((len(co), len(names))); own = np.where(part == 0)[0]; back = np.full(len(co), -1); back[own] = np.arange(len(own)); e = back[edges]; e = e[(e >= 0).all(1)]
    ln, L = lizard.weights(co[own], e); L = skin(own, L)
    for i, n in enumerate(ln): M[own, col[n]] = L[:, i]
    P = np.array(npz['co'], float) * B + np.array(S); tree = KDTree(len(P)); [tree.insert(p, i) for i, p in enumerate(P)]; tree.balance(); keys = [k for k in npz.files if k not in ('co', 'shoulder', 'elbow', 'wrist', 'grip')]; V = np.stack([npz[k] for k in keys], 1); to = {k: col['r_' + k] for k in keys}
    for i in np.where(part == 1)[0]:
        near = tree.find_n(co[i], 6); w = np.mean([V[j] for _, j, _ in near], 0)
        for k, v in zip(keys, w): M[i, to[k]] += v
    # where a forearm touches belly or skirt the one skin runs from one to the other: the step is spread over the points round it, so no edge takes it all
    er = edges[(part[edges] == 1).all(1)]; limb = M[:, [i for n, i in col.items() if n[:9] in ('r_lowerar', 'r_hand_l', 'r_hand_r')]].sum(1); step = er[np.abs(limb[er[:, 0]] - limb[er[:, 1]]) > .55]; near_ = np.zeros(len(co), bool); near_[step] = True
    for _ in range(2): near_[er[near_[er].any(1)]] = True
    for _ in range(8):
        g, c = np.zeros_like(M), np.zeros(len(co)); [(np.add.at(g, er[:, x], M[er[:, 1 - x]]), np.add.at(c, er[:, x], 1)) for x in (0, 1)]; M[near_] = .4 * M[near_] + .6 * (g[near_] / np.maximum(c[near_], 1)[:, None])
    for n, i in col.items():                                                                                  # and nothing follows an arm of the other side
        if n[:2] == 'r_' and n[-2:] in ('_l', '_r'): M[(part == 1) & (co[:, 0] * (1 if n[-1] == 'l' else -1) < 0), i] = 0
    for p, n in ((2, 'standard'), (4, 'standard'), (5, 'standard'), (6, 'grip')): M[part == p, col[n]] = 1
    c = part == 3; t = ramp(HANG.z - co[:, 2], -.02, .16); M[c, col['banner']] = t[c]; M[c, col['standard']] = 1 - t[c]
    keep = np.argsort(-M, 1)[:, :4]; Q = np.zeros_like(M); np.put_along_axis(Q, keep, np.take_along_axis(M, keep, 1), 1); Q[Q < .02] = 0; return names, Q / Q.sum(1, keepdims=True)


# --- poses: those of lizard.py, and: sit (dip, roll, yaw of the rider beside the back of the beast), lift (metres his seat rises), spine, look: chest and head; pole, cloth: standard and banner;
# bar (forward, left, up in metres, dip, roll, yaw): where the grip is held; the arms follow it, so his fists never leave it. free (0-1): how much of the turn of the back he takes out.
REST = {**lizard.REST, 'sit': (0, 0, 0), 'lift': (0,), 'spine': (0, 0, 0), 'look': (0, 0, 0), 'pole': (0, 0, 0), 'cloth': (0, 0, 0), 'bar': (0,) * 6, 'free': (.5,)}


def solve(k):
    k = {**REST, **k}; q, way, short = lizard.solve(k); G = {'root': Matrix.Identity(3)}; P = {'root': Vector()}                         # places and turns of the lizard in the world
    for n, up, j, _ in lizard.BONES:
        if up: G[n] = G[up] @ q[n].to_matrix(); P[n] = P[up] + G[up] @ (JOINT[n] - JOINT[up]) + (way if n == 'pelvis' else Vector())
    def follow(n, own, extra=Vector()): up = PARENT[n]; G[n] = G[up] @ own; P[n] = P[up] + G[up] @ (JOINT[n] - JOINT[up] + extra)
    back = G['spine_02'].to_quaternion(); calm = back.inverted().slerp(Matrix.Identity(3).to_quaternion(), 1 - k['free'][0]).to_matrix()
    follow('r_pelvis', calm @ turn(*k['sit']), Vector((0, 0, k['lift'][0]))); follow('r_chest', turn(*k['spine'])); follow('r_head', turn(*k['look'])); follow('standard', turn(*k['pole'])); follow('banner', turn(*k['cloth']))
    f, l, u, *deg = k['bar']; follow('grip', turn(*deg), Vector((l, -f, u)))
    for s in 'lr':
        a, b, c = (f'r_{n}_{s}' for n in ('upperarm', 'lowerarm', 'hand')); goal = P['grip'] + G['grip'] @ (JOINT[c] - JOINT['grip']); P[a] = P['r_chest'] + G['r_chest'] @ (JOINT[a] - JOINT['r_chest'])
        la, lb = (JOINT[b] - JOINT[a]).length, (JOINT[c] - JOINT[b]).length; v = goal - P[a]; far = v.length; d = min(max(far, abs(la - lb) + .02), (la + lb) * .998); v.normalize(); short['r_' + s] = far - d
        rest = (JOINT[c] - JOINT[a]).normalized(); bend = JOINT[b] - JOINT[a]; bend = (bend - rest * bend.dot(rest)).normalized(); pole = G['r_chest'] @ bend; pole = (pole - v * pole.dot(v)).normalized(); t = (la * la + d * d - lb * lb) / (2 * d); mid = P[a] + v * t + pole * math.sqrt(max(la * la - t * t, 0)); end = P[a] + v * d; side, side0 = v.cross(pole), rest.cross(bend)
        G[a] = frame(mid - P[a], side) @ frame(JOINT[b] - JOINT[a], side0).transposed(); G[b] = frame(end - mid, side) @ frame(JOINT[c] - JOINT[b], side0).transposed(); P[b], P[c] = mid, end; G[c] = G['grip'].copy()
    moved = {'pelvis': way, 'r_pelvis': Vector((0, 0, k['lift'][0])), 'grip': Vector((l, -f, u))}
    return {n: (G[PARENT[n]].transposed() @ G[n] if PARENT[n] else G[n]).to_quaternion() for n in JOINT}, moved, short


def pose(rig, k, prev=None, key=None):
    q, moved, short = solve(k)
    for b in rig.pose.bones:
        b.rotation_mode = 'QUATERNION'; r = q[b.name]
        if prev is not None:
            if b.name in prev and r.dot(prev[b.name]) < 0: r.negate()
            prev[b.name] = r
        b.rotation_quaternion = r
        if key: b.keyframe_insert('rotation_quaternion', frame=key)
        if b.name in moved:
            b.location = moved[b.name]
            if key: b.keyframe_insert('location', frame=key)
    return short


POSES = {**{n: p for n, p in lizard.POSES.items() if n != 'fallen'},                                             # tests of the bones, see verify.py
         'raise': dict(sit=(-6, 0, 0), spine=(-10, 0, 0), look=(-6, 0, 0), bar=(.03, 0, .24, -10, 0, 0), pole=(-6, 0, 0), cloth=(12, 0, 0)),
         'press': dict(sit=(8, 0, 0), spine=(10, 0, 0), look=(4, 0, 0), bar=(.02, 0, -.03, 10, 0, 0), pole=(6, 0, 0), cloth=(-10, 0, 0)),
         'sway': dict(sit=(0, 6, 4), spine=(0, 5, 8), look=(0, -4, 14), bar=(0, .02, .01, 0, 6, 4), pole=(0, 5, 0), cloth=(6, 8, 0))}
