"""The Ore Mine of level 3 coming back by itself (T398): what it has more than level 1, and its own hours.

Walls, core, vat, hoist and gate come back with the code of coming_back.py. Here: the chimney with its embers, two tubs
with an iron hood each, the bench, and three carts that fill one after the other. A hood lies beaten in at the ruin:
it is a rigid part and a skin at once, and its dents spring out while it flies. coming_back_level_2.py builds on this.
"""
import numpy as np

import coming_back as one
from coming_back import K, UNIT, Skin, fit, q_axis, q_turn, up

HOOD = {"hood-l": (.392, .055), "hood-r": (.428, .055)}  # its first flight: the dents spring out during it
EMBERS = (.888, .908)  # they cover the hole of the chimney before the rubble under it goes
FLAMES = (.945, .985)  # only in the film: the fire is an effect of the game


class Return(one.Return):
    HOOD, CARTS = HOOD, 3
    KEEPS = 2  # the cart that has a layer of ore in stage 2
    FILLED = {1: (.578, .672, .715), 2: (None, .790, .826), 3: (.778, .868, .900)}  # cart: first layer, it rises, the top
    FIRES = [(x, 5.55, z, wide, high, 5) for x in (2.55, -2.55) for z, wide, high in ((4.35 - .85, .64 * .72, 1.45), (1.06, .55, .75))]  # as in look.py
    LOOSE = one.Return.LOOSE + ("ore-1", "ore-2", "ore-3", "ore-fill-1", "ore-fill-2", "ore-fill-3", "chimney-embers")
    # Free ground: clear of the bench, both tubs, the carts, and the slabs, frame, hood and roller that lie ready in stage 2.
    GROUND = np.array([(4.7, -2.4), (5.4, -1.8), (5.3, -.2), (4.0, -5.4), (4.9, -4.0), (-1.8, -5.8), (-4.7, -2.9), (-5.3, -3.5), (-4.2, 5.0), (0, 5.9), (1.2, 6.1), (-1.2, 6.1)])
    SPOTS = {"cart-3": (4.7, -4.3)}
    WAY = {
        2: [("rail|sleeper", .322, .045, 0, .3, .003), ("frame-f", .384, .066, 0, 1.0, 0), ("keg", .350, .045, 0, .8, 0),
            ("cart-1", .352, .056, 0, .5, 0), ("cart-2", .400, .056, 0, .5, 0),
            ("jamb-.", .352, .045, .9, .3, .010), ("stone-m", .400, .050, 0, .9, 0), ("stone-", .470, .046, .9, .9, 0),
            ("cap-f", .374, .055, 0, 1.0, 0), ("cap-b", .428, .050, 0, 1.0, 0), ("cap-l", .462, .045, 0, 1.0, 0), ("cap-r", .508, .045, 0, 1.0, 0),
            ("tub-l", .316, .040, 0, 1.0, .0025), ("tub-r-1", .385, .045, 0, .9, .0020), ("tub-r-2", .418, .045, 0, 1.1, .0030), ("tub-r", .380, .045, 0, 1.0, .0025),
            ("prop-l", .350, .040, 0, .6, .0025), ("hood-l", *HOOD["hood-l"], 0, 1.3, 0), ("hood-r", *HOOD["hood-r"], 0, .9, 0),
            ("bench-leg", .376, .045, 0, .5, 0), ("bench-cross", .400, .045, 0, .7, 0), ("bench-rail", .424, .045, 0, .8, 0), ("bench-top", .462, .045, 0, .9, .008),
            ("buttress-..", .385, .050, .8, .5, .012), ("tube-.", .372, .045, 1.5, .1, .0022),
            ("lower-", .322, .042, 0, .8, 0), ("frame-b", .366, .062, 0, 1.4, 0), ("roller", .405, .050, 0, .9, 0)],
        3: [("buttress-..", .580, .055, .8, .7, 0), ("tube-.", .540, .045, 1.7, .1, .0025), ("tub-r", .600, .045, 0, 1.2, .006), ("frame-f", .650, .080, 0, 1.6, 0),
            ("bench-top", .585, .050, 0, .9, .016), ("prop-r", .690, .042, 0, .6, .003), ("hood-r", .752, .072, 0, 1.6, 0), ("cart-3", .700, .066, 0, .8, 0),
            ("roller", .752, .080, 0, 1.4, 0), ("cap-fa", .804, .054, 0, 1.5, 0), ("cap-fb", .810, .054, 0, 1.5, 0), ("cap-l", .816, .054, 0, 1.5, 0),
            ("cap-r", .823, .054, 0, 1.5, 0), ("cap-ba", .830, .054, 0, 1.5, 0), ("cap-bb", .836, .054, 0, 1.5, 0), ("stone-m", .648, .050, 1.0, 1.0, 0)]}

    def __init__(self, path):
        d = np.load(path)
        # The groups in the file do not tell the two tubs, the boards of the bench or the three carts apart.
        first, self.side, self.board, self.cart, self.whole = np.r_[0, np.cumsum(d["verts"])], {}, {}, {}, {}
        wagons = {"cart": [], "tongue": [], "ore": [], "ore-fill": []}
        for i in np.where(d["stage"] == 3)[0]:
            g, key = str(d["group"][i]), str(d["key"][i])
            self.side[key] = "r" if d["co"][first[i]:first[i + 1], 0].mean() > 0 else "l"
            if g == "bench-top":
                self.board[key] = len(self.board)
            elif g in wagons:
                wagons[g].append(key)
        for keys in wagons.values():  # built one cart after the other
            keys.sort(key=lambda k: int(k.split(".")[1]))
            self.cart.update({k: n * self.CARTS // len(keys) + 1 for n, k in enumerate(keys)})
        super().__init__(path)

    def name(self, g, key):
        if g.startswith("tub-"):
            return f"tub-{self.side[key]}-{g[4:]}"
        if key in self.cart:
            return f"{'cart' if g == 'tongue' else g}-{self.cart[key]}"
        return f"bench-top-{self.board[key]}" if g == "bench-top" else super().name(g, key)

    def lies(self, part, s, co):
        c, q = super().lies(part, s, co)
        if s > 1 or part.name not in self.HOOD:
            return c, q
        # Beaten in: its place is that of the points that kept their shape.
        use = np.ones(len(co), bool)
        for _ in range(60):
            c, q = fit(part.co[use], part.pivot, co[use])
            off = np.linalg.norm(c + q_turn(q[None], part.co - part.pivot) - co, axis=1)
            use = off <= max(np.quantile(off, .45), 1e-4)
        assert np.quantile(off, .3) < .004, (part.name, np.quantile(off, .3))
        beaten = part.pivot + q_turn((q * (1, -1, -1, -1))[None], co - c)
        t0, long = self.HOOD[part.name]
        self.skins.append(Skin(part, [beaten, part.co], [(t0 + .25 * long, t0 + .75 * long)]))
        return c, q

    def metal(self):
        """As at level 1 for the right tub. The left one was only broken at the rim: its metal stays, and rises."""
        spilt = [w[1] for w in self.loose["metal"] if 1 in w]
        mid = lambda rows: self.points(rows).mean(0)
        lip = np.array([3.05, 5.15, .02]) * K
        left = lambda rows: mid(rows)[0] < 0
        for rows in spilt:
            pool = mid(rows)[0] > 2.9 * K
            part = self.new("metal", rows, lip if pool else None, 1)
            if pool:
                part.start, part.end = .205, .392
                part.go(.205, .285, (lip, UNIT, .01), (lip, UNIT, 1))
                part.go(.335, .390, (lip, UNIT, 1), (lip, UNIT, .01))
            else:
                a = part.pivot, UNIT, 1.0
                part.start, part.end = .075, .370 if left(rows) else .500
                part.go(.075, .190, (a[0] - up(1.1), UNIT, 1), a)
        crusts, glows = ({left(w[s]): w[s] for w in self.loose["metal"] if s in w} for s in (2, 3))
        for side in (False, True):
            part, glow = self.new("crust", crusts[side], stage=2), self.new("molten", glows[side])
            c = part.pivot
            low = c * (1, 1, 0) + up((.80 if side else .52) * K)
            t = .318 if side else .400  # the hood closes over the left tub soon
            part.start, part.end = t, .742
            part.go(t, t + .040, (low, UNIT, (.01, .01, 1)), (low, UNIT, (.80, .80, 1)))
            part.go(t + .042, t + .100, (low, UNIT, (.80, .80, 1)), (c, UNIT, 1))
            part.go(.650, .740, (c, UNIT, 1), (glow.pivot - up(.02), UNIT, 1))
            size = lambda z, k, c=c: (c * (1, 1, 0) + up(z), UNIT, (k, k, 1))
            glow.start = .650
            glow.go(.650, .740, size(c[2] + .02, .01), size(glow.pivot[2], 1))
        part = self.new("embers", self.loose["chimney-embers"][0][3])
        part.start = EMBERS[0]
        part.go(*EMBERS, (part.pivot, UNIT, (.01, .01, 1)), (part.pivot, UNIT, 1))

    def ore(self):
        """The heap of the left cart jumps into the one that has a layer in stage 2 (at level 3 the middle one); the rest
        goes into the earth. Then the carts are filled out of the ground: one layer on the floor, which rises, and the top."""
        keeps = self.KEEPS
        heaps = {n: sorted(self.loose[f"ore-{n}"], key=lambda w: w[3][0]) for n in self.FILLED}
        carts = {n: self.points(self.whole[n]) for n in self.FILLED}
        base = carts[keeps].mean(0)
        # That cart in stage 2 tells how the heap lies when there is one layer.
        kept = [w for w in heaps[keeps] if 2 in w]
        full, flat = (np.concatenate([self.co_[w[s][0]] for w in kept]) for s in (3, 2))
        down = np.linalg.lstsq(np.c_[full, np.ones(len(full))], flat, rcond=None)[0]
        assert abs(np.c_[full, np.ones(len(full))] @ down - flat).max() < 2e-3
        lying = [w[1][0] for w in heaps[1] if 1 in w]
        ready = lying[:len(kept)]
        back = {n: lying[len(kept):] if n == 1 else [w[1][0] for w in heaps[n] if 1 in w and n != keeps] for n in heaps}
        for n, heap in heaps.items():
            c2, turn = fit(carts[keeps], base, carts[n])
            to = lambda v: c2 + q_turn(turn[None], np.atleast_2d(v) - base)[0]
            undo = lambda v: base + q_turn((turn * (1, -1, -1, -1))[None], np.atleast_2d(v) - c2)[0]
            assert np.linalg.norm(c2 + q_turn(turn[None], carts[keeps] - base) - carts[n], axis=1).max() < .01, n
            layer, rise, top = self.FILLED[n]
            for k, where in enumerate(heap):
                part = self.new("ore", where[3])
                done = part.pivot, UNIT, 1.0
                under = k < len(kept)  # it belongs to the first layer
                was = None
                if n == keeps and under:
                    b = self.co_[where[2][0]]
                    size = np.ptp(b, axis=0) / np.ptp(part.co, axis=0)
                    floor = b.mean(0) + (part.pivot - part.co.mean(0)) * size, UNIT, size
                    was = self.stone(part, ready[k])
                    t = .456 + .0012 * k
                    part.go(t, t + .036, was, floor, up(1.8), up(1.6), True)
                    part.go(rise, rise + .040, floor, done)
                    continue
                if back[n]:
                    was = self.stone(part, back[n].pop())
                    self.sink(part, was, .325 + .10 * self.rnd.random(), .035)
                t = layer + .0012 * k if under else top + .0012 * (k - len(kept))
                if under:
                    v = undo(part.pivot)
                    goal = to(np.r_[v, 1] @ down), UNIT, .95
                else:
                    goal = done
                hole = to(self.beside((1 if k % 2 else -1) * self.rnd.uniform(1.15, 1.5), self.rnd.uniform(-.8, .6))) * (1, 1, 0) - up(.27)
                q = q_axis(self.rnd.normal(size=3), self.rnd.uniform(1, 3))
                if part.segs:
                    part.gap = part.segs[-1][1], t
                else:
                    part.start = t
                part.go(t, t + .034, (hole, q, goal[2]), goal, up(1.9), up(1.6), True)
                if under:
                    part.go(rise, rise + .034, goal, done)
            assert not back[n]
            part = self.new("ore-fill", self.loose[f"ore-fill-{n}"][0][3])
            part.start = rise
            part.go(rise, rise + .036, (part.pivot * (1, 1, 0) + up(.72 * K + (c2 - base)[2]), UNIT, (.93, .93, .25)), (part.pivot, UNIT, 1))

    def beside(self, x, y):
        """A place on the ground, seen from the cart that has a layer in stage 2: to its side, and along it."""
        return np.array([x, -4.35 * K + y, 0])

    def stone(self, part, i):
        """Lying where piece i lies in the ruin, and thrown there out of the ground."""
        b = self.co_[i]
        size = float(np.linalg.norm(np.ptp(b, axis=0)) / np.linalg.norm(np.ptp(part.co, axis=0)))
        q = q_axis((0, 0, 1), self.rnd.uniform(0, 6.28))
        place = b.mean(0) - q_turn(q[None], (part.co.mean(0) - part.pivot)[None] * size)[0], q, size
        self.throw(part, .195 + .070 * self.rnd.random(), place, .3)
        return place

    def solid(self, g, where):
        if g.startswith("cart-"):
            self.whole[int(g[5:])] = where[3]
        super().solid(g, where)


