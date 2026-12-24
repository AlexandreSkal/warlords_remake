"""Captured motion (art/pipeline/mocap/, made by mocap.py) for the clip builders of the units (T182, T191)."""
import json, os
import numpy as np
from mathutils import Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))


def curve(xs, ys, x):
    """Cubic through the keys without overshoot (Fritsch-Carlson)."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float); h = np.diff(xs); d = np.diff(ys) / h; m = np.zeros(len(xs))
    for i in range(1, len(xs) - 1):
        if d[i - 1] * d[i] > 0: w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    i = int(np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)); t = np.clip((x - xs[i]) / h[i], 0, 1)
    return float((1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h[i] * m[i] + t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])


class Mocap:
    """Captured motion (art/pipeline/tools/mocap.py) on this body: turns as they are, travel scaled by the leg (metres, hip to ankle).
    roll: how much more ground the sole covers than the ankle, as it rolls from heel to toes; bob: how much of the rise and fall of the hips stays; start: captured frame a loop begins at."""
    def __init__(self, leg, *files, mix=0, frames=None, reach=1, sway=1, lift=1, bob=1, roll=1, start=0, times=None, home=None):
        self.d = [json.load(open(os.path.join(HERE, '../mocap', f + '.json'))) for f in files]; d = self.d[0]; self.mix, self.reach, self.sway, self.lift = mix, reach, sway, lift; self.times, self.home, self.start = times, home, start
        self.loop, self.n = d['loop'], len(d['turns']); self.frames = frames or self.n; self.stride = d.get('stride', 0) * leg * reach * roll; self.leg, self.bob, self.mean = leg, bob, sum(p[2] for p in d['pelvis']) / len(d['pelvis']) * leg

    def __call__(self, f):
        """Turns by bone name, and travel (metres) of pelvis, foot_l and foot_r at frame f of the clip."""
        x = curve(*zip(*self.times), f) if self.times else ((f - 1) / self.frames * self.n + self.start) % (self.n if self.loop else 1e9); i = int(x); w = x - i; i, j = (i % self.n, (i + 1) % self.n) if self.loop else (min(i, self.n - 1), min(i + 1, self.n - 1)); turns, move = {}, {}
        for k, b in enumerate(self.d[0]['bones']):
            q = [Quaternion(d['turns'][i][k * 4:k * 4 + 4]).slerp(Quaternion(d['turns'][j][k * 4:k * 4 + 4]), w) for d in self.d]
            turns[b] = q[0].slerp(q[1], self.mix) if len(q) > 1 and not b.startswith(('pelvis', 'thigh', 'calf', 'foot', 'ball')) else q[0]
        for k in ('pelvis', 'foot_l', 'foot_r'):
            v = Vector(self.d[0][k][i]).lerp(Vector(self.d[0][k][j]), w) * self.leg; v.y *= self.reach; v.x *= self.sway if k == 'pelvis' else 1; v.z = self.mean + (v.z - self.mean) * self.bob if k == 'pelvis' else v.z * self.lift; move[k] = v
        if self.home:                                                            # shifted until he is up, so that he rises where he fell
            a, b, by = self.home; t = min(max((f - a) / (b - a), 0), 1); by *= 1 - t * t * (3 - 2 * t)
            for v in move.values(): v.y += by
        return turns, move


def plant(low, feet, last, loop, stride, grip=.35):
    """How much to lift each foot so that the soles stand on the ground: down while that foot carries him, never below.
    low[frame, side] = its lowest point, feet[frame, side] = its vertices, stride = metres per loop."""
    soles, planted = {}, set()
    for (f, s), z in low.items():
        i, j = (f, f + 1) if f < last else (1, 2); v = feet[f, s][:, 2].argmin(); step = feet[j, s][v, 1] - feet[i, s][v, 1]          # of the point that touches
        down = loop and abs(step - stride / (last - 1)) < grip * stride / (last - 1)
        if down: planted.add((f, s))
        soles[f, s] = -z if down else max((.008 if loop else 0) - z, 0)
    if loop:
        for s in ('_l', '_r'):
            v = [soles[f, s] for f in range(1, last)]
            for i in range(last - 1): soles[i + 1, s] = v[i] if (i + 1, s) in planted else max(v[i] if v[i] > 0 else -low[i + 1, s], .25 * v[i - 1] + .5 * v[i] + .25 * v[(i + 1) % (last - 1)])
            soles[last, s] = soles[1, s]
    return soles
