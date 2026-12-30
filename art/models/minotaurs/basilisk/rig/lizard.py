"""Bones, weights and poses of the stone lizard: the Basilisk, and the mount of the Titan of the Orcs (T670).

Metres, LONG from snout to tail, facing -Y, +X its own left, claws on the floor. Names of the horses (humans/kit/horse.py): four legs do not fit the
humanoid skeleton, `root` is on top. At rest all axes are those of the world: + about X dips the front, + about Z turns the front to its left.
A beast of the same kind takes BONES and scales them; the clips are turns and ways of the paws, ways grow with the body.
"""
import math, os, sys
import numpy as np
from mathutils import Matrix, Vector
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../humans/kit')]
from horse import LEVEL, ramp

LONG = 2.8
SPINE = dict(pelvis=(.12, .50), spine_01=(-.12, .52), spine_02=(-.38, .54), neck_01=(-.74, .50), head=(-.96, .47),
             tail_01=(.32, .47), tail_02=(.60, .43), tail_03=(.86, .42), tail_04=(1.12, .42))                       # y, z
FRONT = [('upperarm', (.21, -.56, .50)), ('lowerarm', (.28, -.52, .29)), ('hand', (.27, -.69, .10))]                # shoulder, elbow, wrist
HIND = [('thigh', (.20, .06, .50)), ('calf', (.29, -.04, .30)), ('foot', (.28, .16, .10))]                         # hip, knee, heel
LEGS = dict(fl=('l', FRONT), fr=('r', FRONT), hl=('l', HIND), hr=('r', HIND))
ENDS = dict(hand=(.28, -.90, .02), foot=(.29, -.03, .02))                                                          # where the claws end

BONES = [('root', None, Vector(), LEVEL)]
for n, up in (('pelvis', 'root'), ('spine_01', 'pelvis'), ('spine_02', 'spine_01'), ('neck_01', 'spine_02'), ('head', 'neck_01'),
              ('tail_01', 'pelvis'), ('tail_02', 'tail_01'), ('tail_03', 'tail_02'), ('tail_04', 'tail_03')): BONES.append((n, up, Vector((0, *SPINE[n])), LEVEL))
for s, k in (('l', 1), ('r', -1)):
    for leg, up in ((FRONT, 'spine_02'), (HIND, 'pelvis')):
        for i, (n, (x, y, z)) in enumerate(leg): BONES.append((f'{n}_{s}', f'{leg[i - 1][0]}_{s}' if i else up, Vector((k * x, y, z)), LEVEL))
JOINT = {n: at for n, _, at, _ in BONES}; PARENT = {n: up for n, up, *_ in BONES}


def weights(co, edges):
    """Weights by bone name. The trunk goes along its length, the legs from the shoulder down; then neighbours share at the armpits and hips."""
    n = len(co); X, Y, Z = co.T; W = {b[0]: np.zeros(n) for b in BONES}

    def chain(share, first, keys):
        left = share.astype(float); rest = first
        for bone, along, a, b in keys: t = ramp(along, a, b); W[rest] += left * (1 - t); left = left * t; rest = bone
        W[rest] += left
    legs = np.zeros(n)
    for s, k in (('l', 1), ('r', -1)):
        x = X * k
        for leg, (fore, back), low in ((FRONT, (-.98, -.34), .20), (HIND, (-.20, .34), .20)):
            p = [v for _, v in leg]; mid = (fore + back) / 2; half = (back - fore) / 2; here = (Y > fore) & (Y < back) & (x > .04)
            beside = 1 - ramp(abs(Y - p[0][1] - .02), .15, .27)                                                  # over the elbow only the limb itself, not the flank
            up = (1 - ramp(Z, .34, .62)) * ramp(x, .15, .25) * beside
            free = np.where(Z < .17, 1, np.where(Z < low, ramp(x, .10, .15), 0)); mix = 1 - ramp(Z, low - .02, low + .10)
            amount = np.where(here, np.maximum(free, np.maximum(mix * ramp(x, .15, .20), up)), 0) * (1 - legs); legs += amount
            a, b = p[1], p[2]; elbow = a[2]; chain(amount, f'{leg[0][0]}_{s}', [(f'{leg[1][0]}_{s}', -Z, -elbow - .07, -elbow + .07), (f'{leg[2][0]}_{s}', -Z, -b[2] - .05, -b[2] + .03)])
    j = {q: SPINE[q][0] for q in SPINE}; body = 1 - legs; front = Y < j['pelvis']
    chain(np.where(front, body, 0), 'pelvis', [(q, -Y, -j[q] - r, -j[q] + r) for q, r in (('spine_01', .13), ('spine_02', .13), ('neck_01', .11), ('head', .08))])
    chain(np.where(front, 0, body), 'pelvis', [(q, Y, j[q] - .13, j[q] + .13) for q in ('tail_01', 'tail_02', 'tail_03', 'tail_04')])
    names = list(W); M = np.stack([W[q] for q in names], 1); a, b = edges.T; near = np.maximum(np.bincount(np.r_[a, b], minlength=n), 1)[:, None]
    soft = (.6 * ramp(Z, .14, .24) * (1 - ramp(Z, .66, .74)) * (1 - ramp(-Y, .92, 1.0)))[:, None]                # not the paws, the horns nor the skull
    for _ in range(10): mean = np.zeros_like(M); np.add.at(mean, a, M[b]); np.add.at(mean, b, M[a]); M = M * (1 - soft) + mean / near * soft
    for i, q in enumerate(names):                                                                               # the belly has long edges: no leg reaches over the middle
        if q[-2:] in ('_l', '_r'): M[:, i] *= ramp(X if q[-1] == 'l' else -X, .01, .09)
    M /= M.sum(1, keepdims=True)
    return names, M


def horns(co, faces, M, base):
    """A horn is stone: all its points turn as its foot does. base(i) says whether a point is on the skin; the pieces above it are the horns."""
    n = len(co); up = ~base; to = list(range(n))
    def find(i):
        while to[i] != i: to[i] = to[to[i]]; i = to[i]
        return i
    for f in faces:
        own = [i for i in f if up[i]]
        for i in own[1:]: to[find(i)] = find(own[0])
    group = np.array([find(i) if up[i] else -1 for i in range(n)]); done = 0
    for g in np.unique(group[group >= 0]):
        who = group == g; foot = who.copy()
        for f in faces:
            if who[list(f)].any(): foot[list(f)] = True
        M[foot] = M[foot & ~who].mean(0) if (foot & ~who).any() else M[who].mean(0); done += 1
    return done


# --- poses. A pose: at (forward, left, up of the pelvis from rest); body, waist, chest, neck, head: (dip, roll, yaw) added at pelvis, spine_01, spine_02, neck_01, head;
# tail: four (lift, yaw); fl fr hl hr: the paw from where it stands at rest: (ahead, out, up, heel up in degrees, toes out in degrees); on: how far the paws go with the body, 0 = on the ground.
REST = dict(at=(0, 0, 0), body=(0, 0, 0), waist=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), tail=(0,) * 8, fl=(0,) * 5, fr=(0,) * 5, hl=(0,) * 5, hr=(0,) * 5, on=(0,))
def turn(x, y, z): r = math.radians; return Matrix.Rotation(r(z), 3, 'Z') @ Matrix.Rotation(r(x), 3, 'X') @ Matrix.Rotation(r(y), 3, 'Y')
def frame(a, b): a = a.normalized(); b = (b - a * b.dot(a)).normalized(); return Matrix((a, b, a.cross(b))).transposed()


def solve(k):
    """Turns of all bones about the axes of their parents, and how much each leg falls short of its paw."""
    k = {**REST, **k}; G = {'root': Matrix.Identity(3)}; P = {'root': Vector()}; f, l, u = k['at']; P['pelvis'] = JOINT['pelvis'] + Vector((l, -f, u)); G['pelvis'] = turn(*k['body']); short = {}
    def follow(n, own): up = PARENT[n]; G[n] = G[up] @ own; P[n] = P[up] + G[up] @ (JOINT[n] - JOINT[up])
    for n, part in (('spine_01', 'waist'), ('spine_02', 'chest'), ('neck_01', 'neck'), ('head', 'head')): follow(n, turn(*k[part]))
    for i in range(4): follow(f'tail_0{i + 1}', turn(k['tail'][2 * i], 0, k['tail'][2 * i + 1]))                 # + lifts the tail, + swings its end to the right
    for name, (s, leg) in LEGS.items():
        o = 1 if s == 'l' else -1; ahead, out, high, heel, toes = k[name]; a, b, c = (f'{n}_{s}' for n, _ in leg); up = PARENT[a]; on = k['on'][0]
        tip = Vector((o * ENDS[leg[2][0]][0], *ENDS[leg[2][0]][1:])); paw = turn(heel, 0, o * toes); q = JOINT[c]                                    # the paw rolls over its claws
        ground = tip + Vector((o * out, -ahead, high)) + paw @ (q - tip); goal = ground.lerp(P['pelvis'] + G['pelvis'] @ (ground - JOINT['pelvis']), on); P[a] = P[up] + G[up] @ (JOINT[a] - JOINT[up])
        la, lb = (JOINT[b] - JOINT[a]).length, (q - JOINT[b]).length; v = goal - P[a]; far = v.length; d = min(max(far, abs(la - lb) + .03), (la + lb) * .995); v.normalize(); short[name] = far - d
        rest = (q - JOINT[a]).normalized(); bend = JOINT[b] - JOINT[a]; bend = (bend - rest * bend.dot(rest)).normalized(); way = (.5 * (G[up] @ bend) + .5 * (rest.rotation_difference(v) @ bend)); pole = (way - v * way.dot(v)).normalized()
        t = (la * la + d * d - lb * lb) / (2 * d); mid = P[a] + v * t + pole * math.sqrt(max(la * la - t * t, 0)); end = P[a] + v * d; side = v.cross(pole); side0 = rest.cross(bend)
        G[a] = frame(mid - P[a], side) @ frame(JOINT[b] - JOINT[a], side0).transposed(); G[b] = frame(end - mid, side) @ frame(q - JOINT[b], side0).transposed(); P[b], P[c] = mid, end
        G[c] = Matrix.Identity(3).lerp(G['pelvis'], on).to_quaternion().to_matrix() @ paw
    return {n: (G[PARENT[n]].transposed() @ G[n] if PARENT[n] else G[n]).to_quaternion() for n in JOINT}, P['pelvis'] - JOINT['pelvis'], short


def pose(rig, k, prev=None, key=None):
    q, at, short = solve(k)
    for b in rig.pose.bones:
        b.rotation_mode = 'QUATERNION'; r = q[b.name]
        if prev is not None:
            if b.name in prev and r.dot(prev[b.name]) < 0: r.negate()
            prev[b.name] = r
        b.rotation_quaternion = r
        if key: b.keyframe_insert('rotation_quaternion', frame=key)
    p = rig.pose.bones['pelvis']; p.location = at
    if key: p.keyframe_insert('location', frame=key)
    return short


POSES = {                                                                                                         # tests of the bones, see verify.py
    'stand': {},
    'stride': dict(at=(0, 0, .01), body=(0, 0, 9), waist=(0, 0, -8), chest=(0, 0, -9), neck=(0, 0, 4), head=(0, 0, 4), tail=(2, 10, 2, 12, 2, 8, 2, -6), fl=(.17, 0, .0, 0, 0), fr=(-.17, 0, 0, 24, 0), hl=(-.16, 0, 0, 30, 0), hr=(.17, 0, 0, 0, 0)),
    'lift': dict(at=(0, 0, .02), chest=(0, 2, 4), fl=(.10, 0, .16, 30, 0), hr=(.06, 0, .14, 40, 0)),
    'stare': dict(at=(-.03, 0, -.02), body=(-4, 0, 0), chest=(-5, 0, 0), neck=(-14, 0, 0), head=(12, 0, 0), tail=(10, 8, 6, 8, 4, 8, 2, 6)),
    'look': dict(waist=(0, 0, 4), chest=(0, 0, 7), neck=(-4, 3, 20), head=(-2, 6, 22), tail=(0, 14, 2, 16, 3, 16, 3, 14)),
    'fallen': dict(at=(0, .10, -.20), body=(0, -62, 0), chest=(0, -8, 5), neck=(4, -6, 8), head=(4, -6, 8), tail=(-3, 8, -4, 8, -3, 8, -2, 6), on=(1,), fl=(.02, .02, .10, 30, 0), fr=(.05, .05, .02, 20, 0), hl=(-.02, .02, .08, 40, 0), hr=(.03, .05, .02, 20, 0)),
}
