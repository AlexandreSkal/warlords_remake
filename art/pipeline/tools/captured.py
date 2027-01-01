"""Captured motion (art/pipeline/mocap/, made by mocap.py) for the clip builders of the units (T182, T191)."""
import json, math, os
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


def through(xs, ys, x):
    """Cubic through the keys that never stops at one on the way (Catmull-Rom), at rest at both ends: a blow does not stutter where it strikes (T727)."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float); h = np.diff(xs); d = np.diff(ys) / h; m = np.zeros(len(xs)); m[1:-1] = (d[:-1] * h[1:] + d[1:] * h[:-1]) / (h[:-1] + h[1:])
    i = int(np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)); t = np.clip((x - xs[i]) / h[i], 0, 1)
    return float((1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h[i] * m[i] + t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])


def load(name):
    with open(os.path.join(HERE, '../mocap', name + '.json')) as f: return json.load(f)


def mirrored(d):
    """The same motion with left and right changed over, for a unit that holds its weapon in the left hand (T674)."""
    other = {'_l': '_r', '_r': '_l'}; at = [d['bones'].index(b[:-2] + other[b[-2:]] if b[-2:] in other else b) for b in d['bones']]; flip = lambda way: [[-p[0], *p[1:]] for p in way]
    return {**d, 'pelvis': flip(d['pelvis']), 'foot_l': flip(d['foot_r']), 'foot_r': flip(d['foot_l']), 'turns': [[v for k in at for v in (t[k * 4], t[k * 4 + 1], -t[k * 4 + 2], -t[k * 4 + 3])] for t in d['turns']]}


class Mocap:
    """Captured motion (art/pipeline/tools/mocap.py) on this body: turns as they are, travel scaled by the leg (metres, hip to ankle).
    roll: how much more ground the sole covers than the ankle, as it rolls from heel to toes; bob: how much of the rise and fall of the hips stays; start: captured frame a loop begins at;
    head: mean lean of the head in degrees, 0 = looks ahead. Captured heads lean 18 to 45 degrees more than ours, whose T-pose already has the neck forward (T196);
    open: degrees the arms hang further from the body, clear of a bag or a wide coat;
    side: how much of the distance between the feet, side to side, stays, for a narrower stance (T648); mirror: left and right changed over (T674); even: the back bends the same at each of its three joints, for a body whose skin tears where one takes it all (T673); upright: degrees the back leans less forward; up: metres the hips are higher, for a stance with straighter legs (T648); calm: how much of the twist of the back is taken away, 1 = held still, both to keep what he carries on it clear of the head (T324)."""
    def __init__(self, leg, *files, mix=0, frames=None, reach=1, sway=1, lift=1, bob=1, roll=1, start=0, times=None, home=None, head=None, open=0, upright=0, calm=0, up=0, side=1, mirror=False, even=False):
        self.even = even; self.d = [mirrored(load(f)) if mirror else load(f) for f in files]; d = self.d[0]; self.mix, self.reach, self.sway, self.lift = mix, reach, sway, lift; self.times, self.home, self.start = times, home, start
        self.loop, self.n = d['loop'], len(d['turns']); self.frames = frames or self.n; self.stride = d.get('stride', 0) * leg * reach * roll; self.leg, self.bob, self.mean = leg, bob, sum(p[2] for p in d['pelvis']) / len(d['pelvis']) * leg

        self.level = {b + s: Quaternion((0, 1, 0), math.radians(-open * o)) for b in ('upperarm', 'lowerarm', 'hand') for s, o in (('_l', 1), ('_r', -1))} if open else {}
        if upright: self.level |= {b: Quaternion((1, 0, 0), math.radians(-upright * part)) for b, part in (('spine_01', 1 / 3), ('spine_02', 2 / 3), ('spine_03', 1), ('clavicle_l', 1), ('clavicle_r', 1))}
        if head is not None:                                                     # one constant turn each, so the head keeps its small captured moves
            lean = {b: sum(self._lean(self._turn(k, i, i, 0)) for i in range(self.n)) / self.n for k, b in enumerate(d['bones']) if b in ('spine_03', 'neck_01', 'head')}
            self.level |= {b: Quaternion((1, 0, 0), math.radians(to - lean[b])) for b, to in (('neck_01', (lean['spine_03'] - upright + head) / 2), ('head', head))}

        self.calm, self.back, self.up, self.side = calm, {}, up, side
        if calm:                                                                 # the mean turn of the back over the loop
            for k, b in enumerate(d['bones']):
                if b.startswith(('spine', 'clavicle')):
                    q = [self._turn(k, i, i, 0) for i in range(self.n)]; self.back[b] = Quaternion([sum(a[c] * (1 if a.dot(q[0]) > 0 else -1) for a in q) for c in range(4)]).normalized()

    @staticmethod
    def _lean(q):
        up = q @ Vector((0, 0, 1)); return math.degrees(math.atan2(-up.y, up.z))

    def _turn(self, k, i, j, w):
        q = [Quaternion(d['turns'][i][k * 4:k * 4 + 4]).slerp(Quaternion(d['turns'][j][k * 4:k * 4 + 4]), w) for d in self.d]
        return q[0].slerp(q[1], self.mix) if len(q) > 1 and not self.d[0]['bones'][k].startswith(('pelvis', 'thigh', 'calf', 'foot', 'ball')) else q[0]

    def __call__(self, f):
        """Turns by bone name, and travel (metres) of pelvis, foot_l and foot_r at frame f of the clip."""
        x = curve(*zip(*self.times), f) if self.times else ((f - 1) / self.frames * self.n + self.start) % (self.n if self.loop else 1e9); i = int(x); w = x - i; i, j = (i % self.n, (i + 1) % self.n) if self.loop else (min(i, self.n - 1), min(i + 1, self.n - 1)); turns, move = {}, {}
        for k, b in enumerate(self.d[0]['bones']):
            turns[b] = self._turn(k, i, j, w)
            if b in self.back: turns[b] = turns[b].slerp(self.back[b], self.calm)
            if b in self.level: turns[b] = self.level[b] @ turns[b]
        if self.even: turns['spine_01'], turns['spine_02'] = (turns['pelvis'].slerp(turns['spine_03'], part) for part in (1 / 3, 2 / 3))
        for k in ('pelvis', 'foot_l', 'foot_r'):
            v = Vector(self.d[0][k][i]).lerp(Vector(self.d[0][k][j]), w) * self.leg; v.y *= self.reach; v.x *= self.sway if k == 'pelvis' else self.side; v.z = self.mean + (v.z - self.mean) * self.bob if k == 'pelvis' else v.z * self.lift; v.z += self.up if k == 'pelvis' else 0; move[k] = v
        if self.home:                                                            # shifted until he is up, so that he rises where he fell
            a, b, by = self.home; t = min(max((f - a) / (b - a), 0), 1); by *= 1 - t * t * (3 - 2 * t)
            for v in move.values(): v.y += by
        return turns, move


class Take:
    """A captured deed that begins and ends as the unit stands (T648), used like Mocap.
    stand: the Mocap of the Idle clip, whose first frame is the stance; keys: (frame of the clip, captured frame), so that parts can be slowed down;
    into, out: frames between which he goes over from the stance and back (out=None: he stays, a death); his feet step over one after the other.
    at: (forward, left) moves the whole deed, in metres; follow: how much of the way of the hips over the ground stays;
    wide: (forward, sideways, height) how much of the captured stance stays, 1 = all of it, less = feet and hips nearer to where they are when he stands;
    planted: his feet stay flat where they stand: True = all the time, (a, b) = until frame a, and by frame b they go as captured (T673);
    (a, b, c) = by b they turn as captured, over the toes, and only from b to c they leave their place;
    ball: from the ball of the foot to its ankle, metres (0, back, up): with it the toes stay where they are and the heel goes up over them."""
    def __init__(self, leg, stand, file, keys, into, out=None, at=(0, 0), follow=1, step=.10, wide=(1, 1, 1), planted=False, ball=None, **more):
        self.ball = ball; self.planted, self.by, self.stand, self.into, self.out, self.at, self.follow, self.step, self.wide = planted, Mocap(leg, file, times=keys, **more), stand, into, out, at, follow, step, wide; self.d, self.stride, self.loop, self.frames, self.press = self.by.d, 0, False, keys[-1][0] - 1, True

    def share(self, f, first=0, last=1):
        """How much of him is in the deed: 0 = stands. first, last: the part of the going over in which a foot goes."""
        s = lambda a, b: (lambda t: t * t * (3 - 2 * t))(min(max(((f - a) / (b - a) - first) / (last - first), 0), 1)); w = s(*self.into); return w * (1 - s(*self.out)) if self.out else w

    def __call__(self, f):
        q0, m0 = self.stand(1); q1, m1 = self.by(f); w = self.share(f); turns = {b: q0[b].slerp(q1[b], w) for b in q1}
        for b, up in ((b + s, up + s) for s in ('_l', '_r') for b, up in (('upperarm', 'clavicle'), ('lowerarm', 'upperarm'), ('hand', 'lowerarm'))):          # joint by joint, or a turned hand goes the wrong way round
            turns[b] = turns[up] @ (q0[up].inverted() @ q0[b]).slerp(q1[up].inverted() @ q1[b], w)
        move, home = {}, m1['pelvis'] * (1 - self.follow)
        for k, v in m1.items():
            v = v - Vector((home.x, home.y, 0)) + Vector((self.at[1], -self.at[0], 0)); v = Vector(a + (b - a) * w_ for a, b, w_ in zip(m0[k], v, (self.wide[1], self.wide[0], self.wide[2] if k == 'pelvis' else 1))); part = w if k == 'pelvis' else self.share(f, *((0, .6) if k == 'foot_l' else (.4, 1))); move[k] = m0[k].lerp(v, part)
            if k != 'pelvis': gap = v - m0[k]; gap.z = 0; move[k].z += min(gap.length * .5, self.step) * 4 * part * (1 - part)
        if self.planted:
            t = 0 if self.planted is True else min(max((f - self.planted[0]) / (self.planted[1] - self.planted[0]), 0), 1); t *= t * (3 - 2 * t)
            for b in ('foot_l', 'foot_r', 'ball_l', 'ball_r'): turns[b] = q0[b].slerp(turns[b], t)
            if self.planted is not True and len(self.planted) > 2: t = min(max((f - self.planted[1]) / (self.planted[2] - self.planted[1]), 0), 1); t *= t * (3 - 2 * t)
            for k in ('foot_l', 'foot_r'):
                over = turns[k] @ Vector(self.ball) - q0[k] @ Vector(self.ball) if self.ball else Vector(); move[k] = (m0[k] + over).lerp(move[k], t)
        return turns, move


def plant(low, feet, last, loop, stride, grip=.35, press=False):
    """How much to lift each foot so that the soles stand on the ground: down while that foot carries him, never below.
    low[frame, side] = its lowest point, feet[frame, side] = its vertices, stride = metres per loop.
    A loop without a stride stands; press: feet that hang less than 5 cm over the ground come down to it."""
    soles, planted = {}, set()
    for (f, s), z in low.items():
        i, j = (f, f + 1) if f < last else (1, 2); v = feet[f, s][:, 2].argmin(); step = feet[j, s][v, 1] - feet[i, s][v, 1]          # of the point that touches
        if press or loop and not stride: soles[f, s] = -z * min(max((.08 - z) / .05, 0), 1); continue
        down = loop and abs(step - stride / (last - 1)) < grip * stride / (last - 1)
        if down: planted.add((f, s))
        soles[f, s] = -z if down else max((.008 if loop else 0) - z, 0)
    if loop and stride:
        for s in ('_l', '_r'):
            v = [soles[f, s] for f in range(1, last)]
            for i in range(last - 1): soles[i + 1, s] = v[i] if (i + 1, s) in planted else max(v[i] if v[i] > 0 else -low[i + 1, s], .25 * v[i - 1] + .5 * v[i] + .25 * v[(i + 1) % (last - 1)])
            soles[last, s] = soles[1, s]
    return soles
