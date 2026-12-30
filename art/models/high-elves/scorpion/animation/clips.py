"""The clips of the Scorpion (T703), for ../../units/stiff_clips.py. Nobody pushes it, as in WBC2: it lifts its rear legs and rolls on two wheels. The lever pumps, arms and ropes draw to the winch,
and the six columns of bolts leave one after the other from the middle out; new bolts slide through the rack from behind."""
import math
from captured import curve
from unit import WHEEL
SPEED = 'rollSpeed'; sin, cos, pi = math.sin, math.cos, math.pi; wave = lambda a: sin(2 * pi * a)
keys = lambda f, *k: curve([a for a, _ in k], [b for _, b in k], f)
fall = lambda f, a, b: min(max((f - a) / (b - a), 0), 1) ** 2
glide = lambda f, a, b: 1 - (1 - min(max((f - a) / (b - a), 0), 1)) ** 2
ring = lambda f, a, high, every, fade: high * cos(2 * pi * (f - a) / every) * math.exp(-(f - a) / fade) if f >= a else 0
hop = lambda f, a, b, high: high * 4 * (f - a) * (b - f) / (b - a) ** 2 if a < f < b else 0
SHOT, ORDER = 30, (4, 2, 0, 1, 3, 5)                                              # the frame the first columns leave; frames later of each column


def idle(f):
    s = (1 - cos(2 * pi * (f - 1) / 72)) / 2; return dict(draw=((1.6 * s, 0, 0),), lever=((2.5 * s, 0, 0),))


def roll(turns, frames, lean, bump, shake):
    def at(f):
        w = (f - 1) / (frames - 1); r = 360 * turns * w; n = round(turns); jolt = .6 * wave(n * w) + .4 * wave(3 * n * w + .2)
        return dict(wheel_l=((r, 0, 0),), wheel_r=((r, 0, 0),), body=((4.0 + lean * jolt, lean * .5 * wave(n * w + .3), 0), (0, 0, bump * (.5 + .5 * wave(2 * n * w + .4)))), draw=((shake * wave(2 * n * w + .1), 0, 0),), lever=((shake * 1.4 * wave(n * w + .35), 0, 0),))
    return at


def attack(f):
    pull = sum(glide(f, a, a + 5) for a in (4, 11, 18)) / 3; pump = keys(f, (1, 0), (4, -26), (9, 32), (11, -26), (16, 32), (18, -26), (23, 32), (34, 32), (46, 0), (54, 0)); gone = f >= SHOT
    d = 15 * pull if not gone else ring(f, SHOT, -9, 6, 4) * (1 - fall(f, 44, 54)); kick = keys(f, (SHOT - 1, 0), (SHOT + 4, .07), (SHOT + 8, .07), (50, 0), (54, 0)) if gone else 0
    k = dict(draw=((d, 0, 0),), lever=((pump, 0, 0),), rack=((-1.2 * pull if not gone else ring(f, SHOT, 2.2, 7, 4) * (1 - fall(f, 44, 54)), 0, 0),), body=((0, 0, 0), (0, kick, hop(f, SHOT, SHOT + 6, .025))), **{f'wheel_{s}': ((-math.degrees(kick / WHEEL), 0, 0), (0, kick, 0)) for s in 'lr'})
    for i, late in enumerate(ORDER):
        out = f - SHOT - late // 2; new = 40 + late
        if out >= 0: k[f'bolt_{i + 1}'] = ((0, 0, 0), (0, -1.3 * (out + 1), 0), 1 if out < 1 else 0) if f < new else ((0, 0, 0), (0, .75 * (1 - glide(f, new, new + 8)), 0), min((f - new + 1) / 2, 1))
    return k


def death(f):
    """The axle breaks, the wheels fall outward, the nose hits the ground, it jumps once more on its rear legs; the rack leans out and the lever topples."""
    a, b = fall(f, 4, 11), glide(f, 11, 20); tilt = lambda s, t: 84 * fall(f, t, t + 9) - abs(ring(f, t + 9, 5, 5, 4)) * (f < t + 26)
    k = dict(body=((5.5 * a - hop(f, 14, 21, 1.6), 5 * a - 3.5 * b, 2 * b), (.03 * a, 0, -.30 * a + hop(f, 11, 16, .05))), rack=((9 * fall(f, 8, 15) + ring(f, 15, 3, 6, 3) * (f < 40), 0, 0),), draw=((-13 * glide(f, 5, 9) + ring(f, 9, 5, 6, 4) * (f < 45), 9 * a, 0),),
             lever=((62 * fall(f, 12, 21) - abs(ring(f, 21, 8, 6, 4)) * (f < 45), 0, 0),), floor=('body', ('wheel_l', 'wheel_r')))
    for i, (x, y) in enumerate(((6, -4), (2, 5), (0, 0), (-3, -3), (3, 4), (-7, 2))): k[f'bolt_{i + 1}'] = ((x * .4 * a, 0, y * a), (0, -.10 * a * (1 + i % 3), 0))
    for s, q, t in (('l', 1, 4), ('r', -1, 6)):
        r = math.radians(max(tilt(s, t), 0)); z = WHEEL * cos(r) + .13 * sin(r) - WHEEL; k[f'wheel_{s}'] = ((40 * glide(f, 1, 14), q * math.degrees(r), 0), (q * .34 * glide(f, t, t + 9), -.12 * glide(f, t, t + 12) * (2 - q), z))
    return k


CLIPS = {'Idle': dict(at=idle, frames=73, loop=True), 'Walk': dict(at=roll(2, 41, .7, .010, 1.2), frames=41, loop=True, speed=round(2 * 2 * pi * WHEEL * 100 * 24 / 40)), 'Run': dict(at=roll(3, 37, 1.2, .020, 2.2), frames=37, loop=True, speed=round(3 * 2 * pi * WHEEL * 100 * 24 / 36)),
         'Attack': dict(at=attack, frames=54, loop=False, events={'release': SHOT}), 'Death': dict(at=death, frames=60, loop=False)}
