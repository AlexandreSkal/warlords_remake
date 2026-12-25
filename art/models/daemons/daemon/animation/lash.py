"""The lash of the whip as a rope: it hangs, trails in the wind and rolls out when it is thrown (T332).

24 pieces, heavy at the handle and light at the tip, so a stop of the hand sends a wave that gets faster on its way.
Gravity, air (wind = metres per second against him), round bodies for trunk and legs, the ground. Blender metres.
"""
import math
import numpy as np
from mathutils import Matrix, Vector

N, G = 24, 9.81
BODY = (('thigh_l', 'calf_l', .24), ('thigh_r', 'calf_r', .24), ('calf_l', 'foot_l', .24), ('calf_r', 'foot_r', .24), ('pelvis', 'spine_03', .36), ('spine_03', 'head', .30))
MASS = np.linspace(1, .22, N + 1) ** 2; AIR = np.linspace(.8, 2.4, N + 1)


def swing(poses, last, joints, H, loop=False, start=None, wind=0, air=lambda f: 1, calm=None, ground=.03, laps=3):
    """Six world turns per frame, and the rope of the last frame.
    poses[f] = (turns, heads) with weapon_r; joints: at rest, seven; start: rope at frame 1; air(f): share of the drag;
    calm: frame from which it comes to rest."""
    STEPS, ITERATIONS = (12, 16) if loop else (30, 30)                           # a throw is fast and needs small steps
    J = np.array([list(j) for j in joints]); size = np.linalg.norm(J[-1] - J[0]) / N; rest = [Vector(b - a).normalized() for a, b in zip(J, J[1:])]; dt = 1 / 24 / STEPS; away = joints[0] - H['weapon_r']; w = 1 / MASS; w[:2] = 0

    def at(x):
        i = min(max(int(x), 1), last - 1); t = x - i; (R, P), (S, Q) = poses[i], poses[i + 1]
        r = R['weapon_r'].to_quaternion().slerp(S['weapon_r'].to_quaternion(), t).to_matrix(); p = P['weapon_r'].lerp(Q['weapon_r'], t) + r @ away
        return np.array(p), np.array(r @ rest[0]), [(np.array(P[a].lerp(Q[a], t)), np.array(P[b].lerp(Q[b], t)), k) for a, b, k in BODY]

    def bones(p, r):
        """Each bone lies along its four pieces; the turn is carried on from the hand, so it never winds up."""
        res = []; up = r
        for i in range(6): to = Vector(p[(i + 1) * 4] - p[i * 4]).normalized(); up = (up @ rest[i]).rotation_difference(to).to_matrix() @ up; res.append(up)
        return res

    a, d, _ = at(1)
    if start is not None: p = start.copy()
    else: p = np.array([a + d * size + np.array((0, .25 * i * size, -i * size)) for i in range(-1, N)]); p[0] = a
    old = p.copy(); result, ropes = {}, {}
    for lap in range(laps if loop else 1):
        for f in range(1, last + 1):
            result[f] = bones(p, poses[f][0]['weapon_r']); ropes[f] = p.copy()
            if f == last: break
            for s in range(1, STEPS + 1):
                x = f + s / STEPS; a, d, bodies = at(x); v = (p - old) / dt; rel = v - np.array((0, wind, 0)); k = AIR * air(x) * (1 + (8 if calm and x > calm else 0))
                v = v + (np.array((0, 0, -G)) - k[:, None] * rel) * dt; old = p.copy(); p = p + v * dt; p[0], p[1] = a, a + d * size
                for _ in range(ITERATIONS):
                    for lo in (0, 1):                                            # every second piece at once
                        i = np.arange(lo, N, 2); q = p[i + 1] - p[i]; n = np.linalg.norm(q, axis=1); ws = w[i] + w[i + 1]; ws[ws == 0] = 1; c = q * ((n - size) / np.maximum(n, 1e-9) / ws)[:, None]; p[i] += c * w[i][:, None]; p[i + 1] -= c * w[i + 1][:, None]
                    for lo in range(3):                                          # leather: it cannot fold sharply
                        i = np.arange(lo, N - 1, 3); q = p[i + 2] - p[i]; n = np.linalg.norm(q, axis=1); ws = w[i] + w[i + 2]; ws[ws == 0] = 1; c = q * (.3 * np.minimum(n - 1.86 * size, 0) / np.maximum(n, 1e-9) / ws)[:, None]; p[i] += c * w[i][:, None]; p[i + 2] -= c * w[i + 2][:, None]
                for A, B, r in bodies:
                    e = B - A; t = np.clip((p - A) @ e / (e @ e), 0, 1); q = p - (A + t[:, None] * e); n = np.linalg.norm(q, axis=1); hit = (n < r + .03) & (w > 0)
                    if hit.any(): p[hit] += q[hit] / n[hit][:, None] * (r + .03 - n[hit])[:, None]; old[hit] += (p[hit] - old[hit]) * .1
                low = (p[:, 2] < ground) & (w > 0); p[low, 2] = ground; old[low] += (p[low] - old[low]) * .35; old[low, 2] = ground
    if loop:                                                                     # what still differs between two laps, spread over the loop
        for i in range(6):
            miss = result[1][i].to_quaternion() @ result[last][i].to_quaternion().inverted()
            for f in range(1, last + 1): result[f][i] = miss.__class__().slerp(miss, (f - 1) / (last - 1)).to_matrix() @ result[f][i]
        ropes[1] = ropes[last]
    return result, ropes


def home(turns, last, first, over=12):
    """The last frames go back to the turns of frame 1."""
    res = dict(turns)
    for f in range(last - over, last + 1): t = (f - last + over) / over; t = t * t * (3 - 2 * t); res[f] = [a.to_quaternion().slerp(b.to_quaternion(), t).to_matrix() for a, b in zip(turns[f], first)]
    return res
