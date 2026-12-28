"""The cloth of the standard on its six bones, moved by wind, weight and the pole (T588; bones of ../rig/banner.py).

run(way, fps, loop, wind, ahead, start) -> {'poses': per frame {bone: (location, rotation) in the bone's own axes}, 'start': state at frame 1}
way: per frame (matrix with columns up, front, up x front of the pole; place of the hand). wind: (steady metres a second, gusts 0..1),
blowing from behind him; ahead: how fast he goes, so the air comes from the front. A loop runs until it repeats; other clips start
from `start` (standing) and come back to it in their last frames when they end standing.
Four springs hold the banner: how far the upper and the lower middle stand out, how far each free side has swung.
The loose end is a chain of two links that cannot enter the pole, his hand or the ground.
"""
import math
import numpy as np

HOLD, SUB, AIR = .84, 16, 3.2                                     # SUB: steps a frame; AIR: how much the air drags the cloth
SPOTS = {'banner_01': (0, 1.90, .05), 'banner_02': (0, 1.63, .05), 'banner_l': (.36, 1.95, .02), 'banner_r': (-.36, 1.95, .02)}      # (to his left, height, ahead of the pole)
PHASE = {'banner_01': 0, 'banner_02': 1.7, 'banner_l': .8, 'banner_r': 3.6}; ARM = .30                                           # ARM: from the hinge of a free side to its edge
CHAIN = np.array([(.038, 1.31, .020), (.066, 1.11, .025), (.094, .90, .030)]); LINK = np.linalg.norm(np.diff(CHAIN, axis=0), axis=1)


def quat(axis, a): return (math.cos(a / 2), *(np.asarray(axis, float) * math.sin(a / 2)))


def between(a, b):
    """Shortest turn from direction a to b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); q = np.array([1 + a @ b, *np.cross(a, b)]); return tuple(q / np.linalg.norm(q))


def mul(p, q):
    a, u, b, v = p[0], np.array(p[1:]), q[0], np.array(q[1:]); return (a * b - u @ v, *(a * v + b * u + np.cross(u, v)))


def spin(q, v): u = np.array(q[1:]); return v + 2 * np.cross(u, np.cross(u, v) + q[0] * v)


def run(way, fps, loop, wind, ahead, start):
    n = len(way) - 1 if loop else len(way); total = n / fps; steady, gust = wind; dt = 1 / fps / SUB
    def pole(x):
        """Pole at x frames: axes and hand, between the frames in a straight line."""
        i = int(x); w = x - i; a, b = ((way[i % n], way[(i + 1) % n]) if loop else (way[min(i, n - 1)], way[min(i + 1, n - 1)])); M = a[0] * (1 - w) + b[0] * w; u = M[:, 0] / np.linalg.norm(M[:, 0]); f = M[:, 1] - u * (M[:, 1] @ u); f /= np.linalg.norm(f)
        return np.column_stack([np.cross(u, f), u, f]), a[1] * (1 - w) + b[1] * w          # columns: to his left (x), up (y), front (z): the bones' own axes
    def spot(A, at, p): return at + A @ np.array([p[0], p[1] - HOLD, p[2]])
    cycles = lambda hz: max(round(hz * total), 1) / total if loop else hz
    def air(t, h):
        """Air speed at a place: steady, gusts that pass, and the head wind of his own speed (he looks along -Y)."""
        g = sum(a * math.sin(2 * math.pi * cycles(hz) * t + h * k + k) for a, hz, k in ((.55, .35, .3), (.35, .75, 1.1), (.25, 1.4, 2.3))); s = steady * (1 + gust * g)
        return np.array([.35 * steady * math.sin(2 * math.pi * cycles(.35) * t + h), -s + ahead * .8, 0])
    names = list(SPOTS); d, v = (np.array(q, float) for q in start['cloth']) if start else (np.zeros(4), np.zeros(4)); A, at = pole(0)
    links = np.array(start['chain'], float) if start else np.array([spot(A, at, c) for c in CHAIN]); lv = np.zeros((3, 3)); last = {k: spot(A, at, p) for k, p in SPOTS.items()}; keep, first = [], None
    rounds = 8 if loop else 1; old = None
    for r in range(rounds):
        for f in range(n):
            state = (d.copy(), v.copy(), links.copy()); A, at = pole(f)
            if r == rounds - 1:
                keep.append((A, at, d.copy(), links.copy()))
                if f == 0: first = {'cloth': (d.tolist(), v.tolist()), 'chain': links.tolist()}
            for j in range(SUB):
                x = f + (j + 1) / SUB; t = x / fps; A, at = pole(x); front = A[:, 2]
                for i, k in enumerate(names):
                    p = spot(A, at, SPOTS[k]); own = (p - last[k]) / dt; last[k] = p
                    if f + j == 0 and r == 0: own = np.zeros(3)
                    speed = air(t, SPOTS[k][1] * 2); rel = speed - own; blow = rel @ front - v[i]; strong = np.linalg.norm(rel - A[:, 1] * (rel @ A[:, 1]))
                    side = k in ('banner_l', 'banner_r'); flap = (11 if side else 5.5) * min(strong, 5) * math.sin(2 * math.pi * cycles(1.0 + .35 * min(ahead, 5)) * t - PHASE[k])
                    stiff = (46, 60, 40, 40)[i]; force = -stiff * d[i] * (1 + (d[i] / (.13 if side else .08)) ** 2) - 3.0 * v[i] + AIR * blow * (.35 + .16 * min(abs(blow), 6)) + flap * .55 - 9.8 * front[2] * (.35 if not side else .55)
                    v[i] += force * dt; d[i] += v[i] * dt
                    low, high = (-.20, .20) if side else (-.012, .14)
                    q = SPOTS[k]; ground = at[2] + A[2] @ np.array([q[0], q[1] - HOLD, q[2] + d[i]])              # never in the ground
                    if ground < .02 and abs(front[2]) > .2: low = max(low, d[i] + (.02 - ground) / front[2]) if front[2] > 0 else low
                    if d[i] < low: d[i], v[i] = low, max(v[i], 0) * .3
                    if d[i] > high: d[i], v[i] = high, min(v[i], 0) * .3
                # the loose end
                lv[0] = 0; links[0] = spot(A, at, CHAIN[0]); before = links.copy()
                for m in (1, 2):
                    rel = air(t, m) - lv[m]; wob = 2.2 * min(np.linalg.norm(rel), 5) * math.sin(2 * math.pi * cycles(1.5 + .3 * min(ahead, 5)) * t - 1.4 * m)
                    lv[m] += (np.array([0, 0, -9.8]) + rel * (1.3 + .35 * np.linalg.norm(rel)) + A[:, 0] * wob) * dt; links[m] += lv[m] * dt
                hand = at + A[:, 2] * .01
                for _ in range(4):
                    for m in (1, 2):
                        w = links[m] - links[m - 1]; links[m] = links[m - 1] + w / np.linalg.norm(w) * LINK[m - 1]
                        w = links[m] - at; along = w @ A[:, 1]; out = w - A[:, 1] * along; far = np.linalg.norm(out); need = .055 if along > .10 else .055 + .045 * min((.10 - along) / .06, 1)
                        if far < need: links[m] += out / max(far, 1e-6) * (need - far)
                        w = links[m] - links[0]; w1 = w @ A[:, 0]; links[m] += A[:, 0] * max((.035 + .02 * min(ahead, 4)) * m - w1, 0) * .3          # stays on his left side of the pole, where it is tied, and off his shoulder
                        links[m][2] = max(links[m][2], .05)
                for m in (1, 2):
                    lv[m] = (links[m] - before[m]) / dt * .999; fast = np.linalg.norm(lv[m]); lv[m] *= min(1, 4.2 / max(fast, 1e-6))
        if loop and old is not None: gap = max(np.abs(d - old[0]).max(), np.abs(links - old[1]).max())
        old = (d.copy(), links.copy())
    if loop:                                                      # what little is left to close goes over the whole loop
        A0, at0, d0, l0 = keep[0]; keep = [(A, at, dd + (d0 - d) * i / n, ll + (l0 - links) * i / n) for i, (A, at, dd, ll) in enumerate(keep)] + [keep[0]]; print('  cloth closes within %.1f mm' % (gap * 1000))
    elif start and np.allclose(way[0][0], way[-1][0], atol=1e-4):         # ends standing
        for i in range(1, 13):
            j = len(keep) - i; w = 1 - (i - 1) / 12; w = w * w * (3 - 2 * w); A, at, dd, ll = keep[j]; keep[j] = A, at, dd * (1 - w) + np.array(start['cloth'][0]) * w, ll * (1 - w) + np.array(start['chain']) * w
    else:                                                         # comes to rest
        for i in range(1, 9): keep[-i] = keep[-8] if i < 8 else keep[-i]
    D = np.array([k[2] for k in keep]); print('  cloth moves (cm)', {k: (round(a * 100, 1), round(b * 100, 1)) for k, a, b in zip(names, D.min(0), D.max(0))})
    poses = []
    for A, at, d_, l in keep:
        up, low, left, right = d_; pose = {'banner_01': ((0, 0, up), quat((1, 0, 0), max(min((up - low) / .27 * .5, .5), -.5) * 1)), 'banner_02': ((0, 0, low), quat((1, 0, 0), max(min(low / .30 * .8, .5), -.5)))}
        pose['banner_l'] = ((0, 0, up * .35), quat((0, 1, 0), -math.asin(max(min(left / ARM, .8), -.8)))); pose['banner_r'] = ((0, 0, up * .35), quat((0, 1, 0), math.asin(max(min(right / ARM, .8), -.8))))
        a, b = (A.T @ (l[1] - l[0]), A.T @ (l[2] - l[1])); q1 = between(CHAIN[1] - CHAIN[0], a); r2 = spin((q1[0], *(-np.array(q1[1:]))), b); pose['tail_01'] = ((0, 0, 0), q1); pose['tail_02'] = ((0, 0, 0), between(CHAIN[2] - CHAIN[1], r2)); poses.append(pose)
    return {'poses': poses, 'start': first}
