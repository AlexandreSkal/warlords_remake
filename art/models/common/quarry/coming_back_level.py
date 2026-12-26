"""The Quarry of level 3 coming back by itself (T409): what it has more than level 1, and its own hours.

The hill, the loose rock and the ways of a part come from coming_back.py. Here: three carts, each with its own fall,
three ladders, three signs and six kegs. The carts of the ruin that the half restored quarry shows empty are filled
again out of the last rubble while it drains; the sign on the boulder rises last.
"""
import numpy as np

import coming_back as one
from coming_back import FOOT, q_axis, q_mul, q_turn, smooth, up


class Return(one.Return):
    HIGH, SUNK, TUCK = 5.0, 3.9, True
    CARTS = 1, 2, 3
    STAND = {1: (.335, .400), 2: (.362, .425), 3: (.400, .450)}  # a cart gets on its wheels: 1 lay upside down, 2 on its side; 3 only settles
    LEVEL = {2: (.600, .636), 3: (.622, .660)}  # it stands level, and its last wheels go on
    FILL = {2: (.690, .800), 3: (.705, .865), 1: (.872, .905)}  # stones out of the rubble: the first and the last one lands
    LADDER = {1: (.478, .528), 2: (.466, .520), 3: (.448, .500)}
    SIGN = {1: ((.418, .468), (.580, .610)), 2: ((.436, .492), (.590, .620)), 3: (None, (.915, .972))}
    SIGNS = {1: FOOT, 2: (3.72, -2.12, 0), 3: (-3.02, 2.95, 1.95)}  # the foot it turns round
    FULL = 2, 3, 1  # the empty carts, in the order in which they take their stones

    def still(self):
        super().still()
        self.boulders = [p for p in self.parts if p.name == "boulder"]

    def rows(self, kind, cart=None):
        return [i for i, k in enumerate(self.kind) if k == kind and cart in (None, self.d["cart_of"][i])]

    def on_boulder(self, part, b):
        """Up together with the boulder it lies on."""
        rock = min(self.boulders, key=lambda q: np.linalg.norm(q.segs[0][5][:2] - b[0][:2]))
        t0, t1, a, _, _, c = rock.segs[0][:6]
        part.start = t0
        part.go(t0, t1, (b[0] + a - c, *b[1:]), b)

    # -------------------------------------------------------- carts
    def wood(self):
        self.carts = {c: self.cart(c) for c in self.CARTS}
        for c in self.CARTS:
            self.ladder(c)
            self.sign(c)
        for n, i in enumerate(self.rows("barrel")):
            part, b = self.alone(i, "keg")
            self.emerge(part, b[1], .175 + .010 * n, .060, 8)
            part.go(.440 + .013 * n, .490 + .013 * n, b[1], b[2], up(1.6), up(.9))
            if np.linalg.norm(b[2][0] - b[3][0]) > .01:
                part.go(.590 + .010 * n, .630 + .010 * n, b[2], b[3], up(.7), up(.6))

    def cart(self, c):
        """Returns how a place looks from the cart, and its ways: out of the ground, on its wheels, level."""
        frame = {s: self.d["cart"][s - 1][c - 1] for s in (1, 2, 3)}
        rows = self.rows("cart", c)
        fast = [i for i in rows if self.fast(i, frame)]
        part, at = self.rigid("cart", fast, frame)
        self.emerge(part, at[1], .135, .120, 5, .45)
        way = {1: part.segs[0]}
        part.go(*self.STAND[c], at[1], at[2], up(3.0 if c < 3 else 0), up(2.4 if c < 3 else 0))
        way[2] = part.segs[-1]
        if c in self.LEVEL:
            part.go(*self.LEVEL[c], at[2], at[3], up(.35), up(.25))
            way[3] = part.segs[-1]
        back = {s: at[s][1] * (1, -1, -1, -1) for s in at}
        seen = lambda b, s: (q_turn(back[s], b[0] - at[s][0]), q_mul(back[s], b[1]), b[2])
        wheels = {}
        for i in self.rows("wheel", c):
            wheels.setdefault(str(self.where[i][3][0].round(4).tolist()), []).append(i)
        for rows in [*wheels.values(), *([i] for i in rows if i not in fast)]:
            self.fixed(rows, seen, way, at, c)
        return seen, way

    def fixed(self, rows, seen, way, at, c):
        """A wheel or a board: on the cart, or lying about."""
        name = "wheel" if self.kind[rows[0]] == "wheel" else "board"
        part, b = self.rigid(name, rows, {s: self.where[rows[0]][s][0] for s in (1, 2, 3)})
        rel = {s: seen(b[s], s) for s in (1, 2, 3)}
        on = {s: np.linalg.norm(rel[s][0] - rel[3][0]) < .01 for s in (1, 2, 3)}
        side = lambda s: q_turn(at[s][1], rel[3][0] * (0, 1, 0)) * (2 if name == "wheel" else 0)  # wheels go on from the side
        if on[1]:
            part.start = .135
            self.carried(part, rel[3], .135, .255, way[1], 6)
        else:
            self.emerge(part, b[1], .175, .070, 9)
        t0, t1 = self.STAND[c]
        if on[1] and on[2]:
            self.carried(part, rel[3], t0, t1, way[2])
        elif on[2]:
            part.go(t1 - .002, t1 + .045, b[1], b[2], up(1.5), side(2) + up(.4 if name == "wheel" else 1.6))
        elif np.linalg.norm(b[1][0] - b[2][0]) > .01:  # it comes off while the cart turns, or finds a better place to lie
            part.go(t0 + .010, t1 - .005, b[1], b[2], up(1.8), up(1.0))
        if 3 not in way:
            assert on[2]
        elif on[2]:
            self.carried(part, rel[3], *self.LEVEL[c], way[3])
        else:
            part.go(self.LEVEL[c][0] + .014, self.LEVEL[c][1] + .022, b[2], b[3], up(.9), side(3) + up(.3))

    # -------------------------------------------------------- ladders and signs
    def ladder(self, c):
        fast, loose, frame = self.family(f"ladder-{c}")
        part, b = self.rigid("ladder", fast, frame)
        x, y = b[1][0][:2]
        t0, t1 = self.LADDER[c]
        a = b[1]
        if self.height(1, x, y) > .3:  # it lies on the fallen rock, comes with it and goes down with it
            self.ride(part, a, x, y)
            t, long = self.hour(1, x, y)
            down = a[0] + up(min(0, self.height(2, x, y) - self.height(1, x, y)))
            part.go(float(t), float(t + long), a, (down, *a[1:]))
            a = (down, *a[1:])
        else:
            self.emerge(part, a, .195, .050, 4)
        away = np.array([b[2][0][0] - 1.0, b[2][0][1] - 2.4, 0])
        away *= (0, 1, 0) if c == 1 else (1, 1, 0)
        part.go(t0, t1, a, b[2], up(2.6), 1.5 * away / np.linalg.norm(away) + up(1.0))
        for n, i in enumerate(loose):
            part, b = self.alone(i, "rung")
            self.emerge(part, b[1], .195, .050, 4)
            part.go(.350 + .02 * n, .390 + .02 * n, b[1], b[2], up(.9), up(.7))
            part.go(.680 + .03 * n, .722 + .03 * n, b[2], b[3], up(1.8), (0, -1.0, .3))

    def sign(self, c):
        fast, loose, frame = self.family(f"sign-{c}")
        assert not loose
        part, b = self.rigid("sign", fast, frame, pivot=self.SIGNS[c])
        first, last = self.SIGN[c]
        if first is None:
            self.on_boulder(part, b[1])
            part.go(*last, b[2], b[3], up(1.6), up(1.3))
        else:
            self.emerge(part, b[1], .185, .070)
            part.go(*first, b[1], b[2])
            part.go(*last, b[2], b[3])

    # -------------------------------------------------------- the loads
    def load(self):
        self.slabs, n = [], 0
        for i in self.rows("load"):
            c, m = self.d["cart_of"][i], self.where[i]
            seen, way = self.carts[c]
            home = np.linalg.inv(self.d["cart"][2][c - 1]) @ m[3][0]
            on = lambda s: bool(m[s]) and abs(np.linalg.inv(self.d["cart"][s - 1][c - 1]) @ m[s][0] - home).max() < 1e-3
            mine = {s: m[s][0] for s in (1, 2, 3) if s != 2 or on(2)}
            part, b = self.rigid("slab" if 2 not in mine else "bit", [i], mine)
            rel = seen(b[3], 3)
            if on(1):  # it stayed in the cart
                part.start = .135
                self.carried(part, rel, .135, .255, way[1], 6)
            else:
                self.lies(part, b[1])
            if 2 in b:
                t = .412 + .0030 * n if c == 1 else .478 + .012 * (n % 3)
                n += 1
                part.go(t, t + .036, b[1], b[2], up(1.8), up(1.5), True)
                if 3 in way:
                    self.carried(part, rel, *self.LEVEL[c], way[3], 6)
            else:
                self.slabs.append((part, b, i))

    def surface(self, s, x, y, p):
        a, b = self.height(s, x, y), self.height(s + 1, x, y)
        return a + (b - a) * smooth(self.phase(s, x, y, p))

    def reload(self, stay):
        """The empty carts take the last rubble: lowest stones first, out of the rock that drains."""
        x, y = np.meshgrid(self.gx[::5], self.gy[::5])
        x, y = x.ravel(), y.ravel()
        gone = self.height(2, x, y) - self.height(3, x, y)
        spots = np.where((gone > .25) & (y < 1.2))[0]
        for c in self.FULL:
            seen = self.carts[c][0]
            some = sorted((q for q in self.slabs if self.d["cart_of"][q[2]] == c), key=lambda q: seen(q[1][3], 3)[0][2])
            for (part, b, i), t1 in zip(some, np.linspace(*self.FILL[c], len(some))):
                t0 = t1 - .050
                like = [k for k, q in enumerate(stay) if q and q[2] == i and self.settled(q[1]) < t0]
                if like:  # a fallen stone of the same shape is the slab
                    k = max(like, key=lambda k: stay[k][1][2].max())
                    old, a = stay[k][:2]
                    t, long = (float(v) for v in self.hour(2, *a[0][:2]))
                    down = a[0] + up(self.height(3, *a[0][:2]) - self.height(2, *a[0][:2]))
                    if abs(down[2] - a[0][2]) > .005:
                        old.go(t, t + long, a, (down, a[1], a[2]))
                    old.go(t0, t1, (down, a[1], a[2]), b[3], up(2.0), up(1.5))
                    part.gap = part.gap[0], 2.0
                    part.end = part.gap[0]
                    stay[k] = None
                    continue
                k = self.rnd.choice(spots, p=gone[spots] / gone[spots].sum())
                size = np.linalg.norm((part.co - part.pivot) * b[3][2], axis=1).max()
                r = np.linspace(0, 2 * np.pi, 13)
                px, py = x[k] + size * np.r_[0, np.cos(r)], y[k] + size * np.r_[0, np.sin(r)]
                a = np.array([x[k], y[k], min(0, *self.surface(2, px, py, t0)) - size - .02])
                part.gap = part.gap[0], t0
                part.go(t0, t1, (a, q_mul(q_axis(self.rnd.normal(size=3), 1.5), b[3][1]), b[3][2]), b[3], up(3.4), up(1.6))

    def settled(self, b):
        """When the ground under a stone of the half restored quarry lies still."""
        t, long = self.hour(2, *b[0][:2])
        return float(t + long)
