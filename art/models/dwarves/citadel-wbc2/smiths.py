"""The Dwarven Smiths of the five films (T413): ways and jobs. Only for the films: in the game the builder disappears (T217).

MEN[1]: for each man where he waits, then his jobs: (from this progress, way there, place, turn, clip). Turn 0 looks at
the camera, 90 to the right of the picture. The men of the other levels are in upgrades.py. A place has a height when it is not the ground.
"""
import math

import numpy as np

RUN, JOG, CLIMB = 3.03 / 20, 1.25 / 15, 5.2 / 24  # metres a frame


def pol(deg, r, z=0.0, mid=(0, 2)):
    return (mid[0] + math.sin(math.radians(deg)) * r, mid[1] - math.cos(math.radians(deg)) * r, z)


TO_WHEEL = [(8.3, -7.6), (8.8, -.9), (12.2, 1.6), (13.95, 2.9)]


def wheel(home, a, b, way=((9.15, -8.4), (9.15, -.6), (12.2, 1.4), (13.95, 2.9))):  # between the towers and the timber
    return (home, [(a, [*way], (13.95, 4.25, .21), 90, "Wheel"), (b, [*way[::-1]], home[:2], home[2], "Idle")])


# ---------------------------------------------------------------- level 1
def front(s):
    """Up the scaffold beside the gate tower: to its upper deck."""
    return [pol(s * 28, 7.0), pol(s * 28, 5.75, 3.13), pol(s * 27, 5.2, 3.13), pol(s * 27, 4.95, 5.58)]


def window(s):
    """Up the ladder to the deck under a window."""
    return [(s * 3.62, -3.85, 0), (s * 3.25, -3.15, 2.15)]


def roof(s):
    return [pol(s * 28, 4.6, 5.58), pol(s * 28, 3.6, 7.07)]


def waller(s, home):
    look = 180 + s * 37
    return (home, [(.050 + .004 * s, [], (s * 2.95, -3.75), 180 + s * 30, "Attack"),
                   (.462 + .006 * s, window(s), (s * 3.74, -2.57, 2.15), look, "Attack"),
                   (.570, window(s)[::-1], (s * 4.6, -5.2), 180 + s * 30, "Idle"),
                   (.654, front(s), pol(s * 40, 5.0, 5.58), 180 + s * 40, "Attack"),
                   (.778, roof(s), (s * 2.35, .2, 6.83), 180 + s * 60, "Attack"),
                   (.834, [*roof(s)[::-1], *front(s)[::-1]], home[:2], home[2], "Idle")])


BACK = [(-6.5, -7.8), (-8.5, -2.6), (-8.5, 4.6), (-4.5, 8.7), (-.8, 7.9), (-.6, 7.2, 3.84)]
OVER = [(-.3, 6.4, 3.84), (-.3, 5.7, 5.55), (-.3, 5.0, 4.16), (-1.3, 2.2, 4.16), (-1.3, -.6, 4.16)]
UPPER = [(-1.6, 6.4, 3.84), (-1.6, 6.2, 5.79)]
one = [
    wheel((3.0, -8.4, -10), .018, .772, TO_WHEEL),
    ((-4.8, -8.4, 15), [(.012, [], (-10.4, -3.6), 240, "Attack"), (.800, [], (-4.8, -8.4), 15, "Idle")]),
    ((4.6, -8.2, -15), [(.016, [], (9.2, -5.7), 90, "Attack"), (.615, [], (4.6, -8.2), -15, "Idle"), (.872, [], (6.0, -7.7), 180, "Attack"), (.930, [], (4.6, -8.2), -15, "Idle")]),
    ((-3.2, -8.6, 10), [(.030, [], (-9.4, -7.4), 215, "Attack"), (.790, [], (-3.2, -8.6), 10, "Idle"), (.866, [], (-6.0, -7.7), 180, "Attack"), (.930, [], (-3.2, -8.6), 10, "Idle")]),
    waller(1, (1.7, -8.6, -5)),
    waller(-1, (-1.7, -8.6, 5)),
    ((.4, -8.3, 0), [(.024, [], (4.6, -8.9), 0, "Attack"), (.366, [(1.2, -7.9), (.1, -7.0)], (.10, -4.85), 180, "Attack"), (.806, [], (.4, -8.3), 0, "Idle")]),
    ((-.6, -8.9, 0), [(.028, [], (-4.1, -8.9), 0, "Attack"), (.434, BACK, (1.3, 6.6, 3.84), 0, "Attack"), (.512, OVER, pol(-14, 3.62, 5.43), 270, "Attack"),
                      (.572, OVER[::-1], (.8, 6.6, 3.84), 0, "Idle"), (.630, UPPER, (1.2, 6.2, 5.79), 0, "Attack"), (.806, [*UPPER[::-1], *BACK[::-1]], (-.6, -8.9), 0, "Idle")]),
    ((6.4, -8.6, -15), [(.420, [], (6.5, -9.6), 270, "Attack"), (.752, [], (6.4, -8.6), -15, "Idle")]),
]
MEN = {1: one}


class Man:
    def __init__(self, home, jobs, i, wheel):
        self.at, self.turn, self.wheel = np.array((*home[:2], 0.0)), home[2], wheel
        self.jobs, self.job, self.way, self.seed = [(-1, [], home[:2], home[2], "Idle"), *jobs], 0, [], i * 13

    def face(self, to):
        self.turn += ((to - self.turn + 180) % 360 - 180) * .35

    def step(self, f, p, moving):
        """Where he is and what he does in frame f: place, turn, clip, frame of the clip."""
        now = max(k for k, j in enumerate(self.jobs) if j[0] <= p)
        if now != self.job:
            self.way = [*self.jobs[now][1], self.jobs[now][2]] if now > self.job else [*self.jobs[self.job][1][::-1], self.jobs[now][2]]
            self.job = now
        _, _, _, turn, clip = self.jobs[self.job]
        if self.way:
            to = np.array((*self.way[0], 0.0)[:3])
            d = to - self.at
            far = np.linalg.norm(d)
            steep = abs(d[2]) > .3
            fast, name = (CLIMB, "Walk") if steep else (RUN * 1.15, "Sprint")
            if far <= fast:
                self.at, self.way = to, self.way[1:]
            else:
                self.at = self.at + d * fast / far
                look = d if d[2] >= 0 or not steep else -d  # down a ladder he goes backwards
                self.face(math.degrees(math.atan2(look[0], -look[1])))
            return self.at, self.turn, name, f + self.seed
        self.face(turn)
        if clip == "Wheel":  # he treads as fast as the wheel turns
            return self.at, self.turn, "Walk", int(self.wheel(p) * 2.05 / .77 * 24)
        return self.at, self.turn, clip if moving else "Idle", f + self.seed
