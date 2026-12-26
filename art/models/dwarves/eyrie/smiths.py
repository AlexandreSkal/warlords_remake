"""The Dwarven Smiths who work on the Dwarf Eyrie (T456): where each one is and what he does. From ../workshop/ and
../citadel-wbc2/smiths.py. men(works, level) gives (home, look, jobs) for each; a job: (hour, way there, place, look, what
he does). A place can be something he pushes; ("Jog", there) runs an errand back and forth."""
import math

import numpy as np

import work as k

SMITH = 1.6  # the size of the match (T420)
RUN, JOG, CLIMB = SMITH * 3.03 / 20, SMITH * 1.25 / 15, 5.2 / 24  # metres a frame


def look(at, to):
    """Place and the way he looks: at `to`."""
    return at, math.degrees(math.atan2(to[0] - at[0], at[1] - to[1]))


def follow(way, side=0.0, behind=1.35):
    """Behind something on its way: his place and the way he looks at a progress."""
    def at(p):
        c, d = way.at(p)
        q = c * (1, 1, 0) - d * behind + np.cross(k.UP, d) * side
        return q, math.degrees(math.atan2(d[0], -d[1]))
    return at


def pushing(way, back=(), **q):
    """Two jobs: he pushes it on its whole way."""
    return way.t[0] - .008, list(back), follow(way, **q), None, "Walk"


LEFT_ROUND = [(-6.2, -5.4), (-6.3, 4.2), (-4.6, 5.6)]                # behind the crag by the left, under the jib
RIGHT_ROUND = [(6.2, -5.4), (6.2, 3.6), (4.6, 5.6)]
LADDER_L, LADDER_R = [(-3.6, 5.0), (-3.6, 3.0, 6.27)], [(3.7, 5.0), (3.7, 3.0, 6.27)]
LOW_L = [(-3.6, 4.4), (-3.6, 2.7, 4.52)]                             # the first scaffold on the left
TO_WHEEL = [(-7.6, -5.0), (-12.6, -2.4), (-12.6, .91)]


def one(w):
    way = w.ways
    home = lambda i: (-7.9 + 2.1 * i, -9.3)  # noqa: E731
    rest = lambda i, t: (t, [], home(i), 0, "Idle")  # noqa: E731
    return [
        (home(0), 0, [(.012, TO_WHEEL, (-10.26, .91, .17), 270, "Wheel"), (.953, TO_WHEEL[::-1], home(0), 0, "Idle")]),
        (home(1), 0, [(.014, [], *look((-5.6, -4.2), (-3.2, -1.0)), "Attack"), pushing(way["block-0"]), pushing(way["block-2"]),
                      (.196, [], *look((-5.2, -3.2), (-3.0, -.6)), "Attack"),
                      (.236, [*LEFT_ROUND, *LOW_L], *look((-3.0, 1.9, 4.52), (-1.2, .9)), "Attack"), (.318, [*LOW_L[::-1], *LEFT_ROUND[::-1]], *look((-5.4, -2.6), (-3.6, .4)), "Attack"),
                      (.440, [*LEFT_ROUND, *LADDER_L], *look((-2.95, 2.0, 6.27), (-.4, .6)), "Attack"),
                      (.930, [*LADDER_L[::-1], *LEFT_ROUND[::-1]], home(1), 0, "Idle")]),
        (home(2), 0, [(.018, [], *look((-3.0, -5.0), (-1.2, -1.4)), "Attack"), pushing(way["block-1"]), pushing(way["stone-0"]), pushing(way["stone-1"]),
                      (.270, [], *look((-2.6, -5.0), (-1.4, -2.2)), "Attack"), (.336, [], *look((-3.6, -9.6), (-2.4, -8.0)), "Attack"),
                      (.480, [], *look((-5.2, -7.6), (-4.0, -7.6)), "Idle"), pushing(way["tray-0"]), (.806, [], home(2), 0, "Idle")]),
        (home(3), 0, [(.016, [], *look((.2, -5.2), (.3, -1.6)), "Attack"), (.336, [], *look((1.0, -5.6), (.9, -7.4)), "Attack"),
                      (.480, [], *look((-.2, -5.6), (.4, -7.4)), "Attack"), pushing(way["tray-1"]), (.660, [(-2.6, -5.4), (.6, -5.6)], home(3), 0, "Idle")]),
        (home(4), 0, [(.018, [], *look((3.6, -4.8), (1.8, -1.0)), "Attack"), pushing(way["block-3"]), pushing(way["stone-2"]), pushing(way["stone-3"]),
                      (.300, [], *look((4.8, -3.4), (3.0, -.6)), "Attack"), (.460, [], *look((6.2, -9.0), (6.0, -7.4)), "Attack"),
                      (.570, [], (6.0, -2.4), 0, ("Jog", (4.4, 5.4), [(6.0, 3.4)])), rest(4, .735)]),
        (home(5), 0, [(.020, [], *look((5.6, -5.2), (5.6, -7.0)), "Attack"),
                      (.456, [*RIGHT_ROUND, *LADDER_R], *look((3.0, 1.9, 6.27), (-.4, .6)), "Attack"),
                      (.924, [*LADDER_R[::-1], *RIGHT_ROUND[::-1]], home(5), 0, "Idle")]),
        (home(6), 0, [(.024, [], *look((10.2, -6.4), (10.2, -4.0)), "Attack"), (.470, [], *look((10.4, -7.2), (10.2, -5.0)), "Attack"), (.780, [], home(6), 0, "Idle")]),
    ]


def men(w, level):
    if level == 1:
        return one(w)
    import upgrades
    return upgrades.men(w, level)


class Man:
    def __init__(self, home, turn, jobs, i, crane):
        self.at, self.turn, self.crane = np.array((*home[:2], 0.0)), turn, crane
        self.jobs, self.job, self.way, self.seed, self.out = [(-1, [], home[:2], turn, "Idle"), *jobs], 0, [], i * 13, False
        assert all(a[0] < b[0] for a, b in zip(self.jobs, self.jobs[1:])), (i, [round(j[0], 3) for j in self.jobs])
        self.joined, self.gone, self.load = False, 0.0, False

    def face(self, to):
        self.turn += ((to - self.turn + 180) % 360 - 180) * .35

    def step(self, f, p, moving):
        """Where he is and what he does in frame f: place, turn, clip, frame of the clip."""
        now = max(i for i, j in enumerate(self.jobs) if j[0] <= p)
        if now != self.job:
            goal = [] if callable(self.jobs[now][2]) else [self.jobs[now][2]]
            self.way = [*self.jobs[now][1], *goal] if now > self.job else [*self.jobs[self.job][1][::-1], *goal]
            self.job, self.joined, self.load = now, False, False
        _, _, place, turn, clip = self.jobs[self.job]
        if callable(place) and not self.way:  # he keeps up with what he pushes
            to, look_ = place(p)
            d = to - self.at
            far = np.linalg.norm(d)
            fast = RUN * (1.3 if self.joined else 1.8)
            self.joined |= far < .3
            self.at = to if far <= fast else self.at + d * fast / far
            self.face(look_ if self.joined else math.degrees(math.atan2(d[0], -d[1])))
            self.gone += min(far, fast)
            return self.at, self.turn, ("Walk" if self.joined else "Sprint") if far > .004 else "Idle", int(self.gone / (.055 * SMITH)) + self.seed if far > .004 else f + self.seed
        errand = isinstance(clip, tuple)
        if errand and not self.way and moving:  # back and forth with straw
            self.out, self.load = not self.out if self.load else True, True
            between_ = list(clip[2]) if len(clip) > 2 else []
            self.way = [*between_, clip[1]] if self.out else [*between_[::-1], place]
        if errand and not moving and self.load:
            return self.at, self.turn, "Idle", f + self.seed
        if self.way:
            to = np.array((*self.way[0], 0.0)[:3])
            d = to - self.at
            far = np.linalg.norm(d)
            steep = abs(d[2]) > .3
            fast, name = (CLIMB, "Walk") if steep else (JOG * 1.35, "Jog") if errand and self.load else (RUN * 1.15, "Sprint")
            if far <= fast:
                self.at, self.way = to, self.way[1:]
            else:
                self.at = self.at + d * fast / far
                way = d if d[2] >= 0 or not steep else -d  # down a ladder he goes backwards
                self.face(math.degrees(math.atan2(way[0], -way[1])))
            return self.at, self.turn, name, f + self.seed
        self.face(turn)
        if clip == "Wheel":  # he treads as fast as the wheel turns
            return self.at, self.turn, "Walk", int(abs(self.crane.at(p)[2]) * 1.82 / (.77 * SMITH) * 24)
        return self.at, self.turn, clip if moving else "Idle", f + self.seed
