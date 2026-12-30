"""The half cape of the Axe Woman on its three bones, moved by her body, weight and wind (T609; bones of ../rig/rig.py).

run(frames, faces, chain, fps, loop, wind, ahead, start, body0) -> {'turns': per frame [three world turns], 'start': state at frame 1}
frames: per frame (turn of the chest, place of the first joint, points of her body). faces: those of the coat. chain: the four places
of the cape in the T-pose. wind, ahead and start as in banner_sim.py of the Dwarf Hero.
Each part has two angles, seen from her chest: out of her back, and across it. Weight, wind and her own motion push them, the part
above pulls the one below along, and the coat stops them: each joint keeps the distance to it that it has in the T-pose.
"""
import math
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

SUB, MOST = 8, 1.15                                               # steps a frame; the farthest a part stands out, in radians


def run(frames, faces, chain, fps, loop, wind, ahead, start, body0):
    n = len(frames) - 1 if loop else len(frames); dt = 1 / fps / SUB; total = n / fps; steady, gust = wind; chain = np.array(chain, float)
    trees = [BVHTree.FromPolygons([Vector(c) for c in co], faces) for _, _, co in frames[:n]]; rest = BVHTree.FromPolygons([Vector(c) for c in body0], faces)
    far = [rest.find_nearest(Vector(p))[3] * .85 for p in chain[1:]]; part = np.diff(chain, axis=0); long = np.linalg.norm(part, axis=1); lever = np.cumsum(long) * .67; cycles = lambda hz: max(round(hz * total), 1) / total if loop else hz
    pick = lambda i: i % n if loop else min(max(i, 0), n - 1); at = np.array([np.array(f[1]) for f in frames])
    pull = np.array([(at[pick(i + 1)] - 2 * at[i] + at[pick(i - 1)]) * fps * fps for i in range(n)]); pull = np.array([.25 * pull[pick(i - 1)] + .5 * pull[i] + .25 * pull[pick(i + 1)] for i in range(n)]); pull *= np.minimum(1, 14 / np.maximum(np.linalg.norm(pull, axis=1), 1e-6))[:, None]
    def turned(A, a, b): return A @ np.array(Matrix.Rotation(b, 3, 'Y') @ Matrix.Rotation(a, 3, 'X'))
    a, b = (np.array(q, float) for q in start['cape']) if start else (np.zeros(3), np.zeros(3)); va, vb = np.zeros(3), np.zeros(3); old, keep = None, []
    for r in range(8 if loop else 1):
        keep = []
        for f in range(n):
            keep.append((a.copy(), b.copy())); A0, A1 = frames[f][0].to_quaternion(), frames[pick(f + 1)][0].to_quaternion(); tree = trees[pick(f + 1)]
            for j in range(SUB):
                w = (j + 1) / SUB; t = (f + w) / fps; A = np.array(A0.slerp(A1, w).to_matrix()); x = at[f] * (1 - w) + at[pick(f + 1)] * w; joint = x
                g = .6 * math.sin(2 * math.pi * cycles(.35) * t) + .4 * math.sin(2 * math.pi * cycles(.8) * t + 1); push = np.array([0, 0, -9.8]) - (pull[f] * (1 - w) + pull[pick(f + 1)] * w) * .35
                for m in range(3):
                    R = turned(A, a[m], b[m]); d = R @ part[m] / long[m]; out = np.cross(R[:, 0], d); side = R[:, 0]; rel = np.array([.2 * steady * gust * g, ahead * .8 + .45 * steady * gust * max(g, -.3), 0]) - out * va[m] * lever[m]
                    flap = (.5 + .8 * min(ahead, 4)) * math.sin(2 * math.pi * cycles(1.5 + .25 * min(ahead, 4)) * t - 1.2 * m); air = rel * (.7 + .30 * np.linalg.norm(rel)); above = a[m - 1] if m else a[0]
                    va[m] += (((push + air) @ out + flap) / lever[m] + 45 * (above - a[m]) - 9 * va[m]) * dt; vb[m] += (-((push + air) @ side) / lever[m] * .6 - 40 * b[m] - 7 * vb[m]) * dt
                    a[m] += va[m] * dt; b[m] += vb[m] * dt
                    if a[m] > MOST: a[m], va[m] = MOST, min(va[m], 0)
                    if abs(b[m]) > .22: b[m], vb[m] = math.copysign(.22, b[m]), 0
                    a[m] = max(a[m], -.35)
                    for _ in range(4):
                        p = joint + turned(A, a[m], b[m]) @ part[m]; h, nr, _, q = tree.find_nearest(Vector(p)); q = math.copysign(q, (Vector(p) - h).dot(nr))
                        if q >= far[m] or q < -.2: break
                        a[m] += min((far[m] - q) / long[m], .03); va[m] = max(va[m], 0)
                    joint = joint + turned(A, a[m], b[m]) @ part[m]
        old = (a - keep[0][0], b - keep[0][1])
    if loop: keep = [(p - old[0] * i / n, q - old[1] * i / n) for i, (p, q) in enumerate(keep)] + [keep[0]]; print('  cape closes within %.1f degrees' % math.degrees(max(np.abs(old[0]).max(), np.abs(old[1]).max())))
    elif start and np.allclose(np.array(frames[0][0]), np.array(frames[-1][0]), atol=1e-4):          # ends standing
        for i in range(1, 15): j = len(keep) - i; w = 1 - (i - 1) / 14; w = w * w * (3 - 2 * w); keep[j] = tuple(k * (1 - w) + np.array(s) * w for k, s in zip(keep[j], start['cape']))
    else:
        for i in range(1, 8): keep[-i] = keep[-8]
    q = np.array(keep); c = np.concatenate([q[-2:-1], q, q[1:2]]) if loop else np.concatenate([q[:1], q, q[-1:]]); c = .25 * c[:-2] + .5 * c[1:-1] + .25 * c[2:]      # no trembling where the coat stops it
    if not loop: c[0], c[-1] = q[0], q[-1]
    keep = [(k[0], k[1]) for k in c]
    D = np.degrees([k[0] for k in keep]); print('  cape out of her back, degrees:', D.min(0).round(), D.max(0).round())
    return {'turns': [[Matrix(turned(np.array(frames[i][0]), p[m], q[m]).tolist()) for m in range(3)] for i, (p, q) in enumerate(keep)], 'start': {'cape': [k.tolist() for k in keep[0]]}}
