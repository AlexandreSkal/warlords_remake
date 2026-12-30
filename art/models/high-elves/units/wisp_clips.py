"""How the Wisps move (T703): clips(size, slow, walk, run) for ../<wisp>/animation/clips.py. Light in a glass ball: it hangs in the air, the glass and the core turn against each other and the crystal follows
a little late. It strikes by drawing back, swelling its core and throwing its light at the enemy; it dies when the light swells once more and goes out, and the crystal drops."""
import math
from captured import curve
HOVER = .55; SPEED = 'flySpeed'; pi = math.pi; wave = lambda a: math.sin(2 * pi * a)
keys = lambda f, *k: curve([a for a, _ in k], [b for _, b in k], f)
fall = lambda f, a, b: min(max((f - a) / (b - a), 0), 1) ** 2


def clips(size, slow, walk, run):
    def float_(frames, lean, bob, sway, beat, lag):
        def at(f):
            w = (f - 1) / (frames - 1); up = wave(w); return dict(body=((lean + 3 * wave(w + .2), sway * 60 * wave(w + .1), 0), (sway * wave(w + .25), 0, HOVER * size + bob * size * up)), glass=((0, 0, 360 * w),), core=((360 * w, 0, 0), (0, 0, 0), 1 + beat * (.5 + .5 * wave(2 * w))),
                                                                  crystal=((-lean * .4, 0, 360 * w), (-sway * .5 * wave(w + .15), lag * size, .05 * size + bob * .5 * size * wave(w - .15))))
        return at
    rest = float_(97, 0, .05, .025, .08, 0); n = lambda f: round(f * slow); last = n(36); hit = n(16)

    def attack(f):
        k = rest(1); w = (f - 1) / (last - 1); s = size; y = keys(f, (1, 0), (n(10), .20), (hit, -.32), (n(21), -.26), (last, 0)) * s; back = keys(f, (1, 0), (n(10), -13), (hit, 20), (n(22), 12), (last, 0)); turn = 360 * curve([1, hit, last], [0, .55, 1], f)
        (bx, by, bz), (px, py, pz) = k['body']; cx, cz = k['crystal'][1][0], k['crystal'][1][2]
        return dict(body=((bx + back, by, bz), (px, py + y, pz + keys(f, (1, 0), (n(10), .10), (hit, -.05), (last, 0)) * s)), glass=((0, 0, turn), (0, 0, 0), keys(f, (1, 1), (n(10), .93), (hit, 1.09), (n(22), 1.02), (last, 1))), core=((turn, 0, 0), (0, 0, 0), k['core'][2] * keys(f, (1, 1), (n(6), .92), (hit - 1, 1.38), (hit + 2, .72), (n(26), .92), (last, 1))),
                    crystal=((0, 0, 2 * turn), (cx, keys(f, (1, 0), (n(10), .02), (hit, -.06), (last, 0)) * s, cz + keys(f, (1, 0), (n(10), .10), (hit, -.03), (n(23), .05), (last, 0)) * s)))

    def death(f):
        k = rest(1); s = size; (bx, by, bz), (px, py, pz) = k['body']; go = 1 - fall(f, 18, 27); swell = keys(f, (1, 1), (6, .90), (11, 1.04), (18, 1.16), (27, 1.16), (56, 1.16)); down = fall(f, 17, 30); lift = keys(f, (1, 0), (6, -.05), (17, .10), (56, .10)) * s; tilt = 82 * fall(f, 24, 34) - abs(math.cos((f - 34) * 1.1)) * 9 * math.exp(-(f - 34) / 4) * (34 <= f < 50)
        shake = .02 * s * wave(f / 3) * (4 < f < 19); base = pz + (lift if f < 18 else lift * (1 - down)) - pz * down; drop = .775 * s if s < 1.2 else .81 * s; cz = k['crystal'][1][2] * (1 - down)
        return dict(body=((bx * (1 - down), by * (1 - down), 0), (px * (1 - down) + shake, 0, base)), glass=((0, 0, 7 * (f - 1)), (0, 0, 0), max(swell * go, 0)), core=((10 * (f - 1), 0, 0), (0, 0, 0), max(keys(f, (1, k['core'][2]), (6, .8), (17, 1.7), (56, 1.7)) * (1 - fall(f, 17, 24)), 0)),
                    crystal=((0, tilt, 120 * (min(f, 34) - 1) / 33), (k['crystal'][1][0] * (1 - down), 0, cz - drop * down + .16 * s * 4 * max((f - 30) * (36 - f), 0) / 36 * .35)), floor=('crystal', ('glass', 'core')))
    return {'Idle': dict(at=rest, frames=97, loop=True), 'Walk': dict(at=float_(65, 9, .04, .02, .06, .04), frames=65, loop=True, speed=walk), 'Run': dict(at=float_(33, 20, .045, .012, .10, .09), frames=33, loop=True, speed=run),
            'Attack': dict(at=attack, frames=last, loop=False, events={'hit': hit}), 'Death': dict(at=death, frames=56, loop=False)}
