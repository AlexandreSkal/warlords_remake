"""The Gold Mine of level 3 coming back by itself (T407): its own hours, and what it has more than level 1.

Three storeys, posts of two timbers, three carts, ladders. The code of coming_back.py moves the parts; the tables here
say when and which way. Storey by storey: posts close, the lowest deck, the middle one, then the gear waits as one
spool beside the tower until the platform stands. What was built in the way of a piece sends it round: boards leave the
stack on the lowest deck through the open right side, the bucket goes in under the lowest deck and up through the holes.
"""
import re

import numpy as np

import coming_back as one
from coming_back import AX, LOW, UNIT, q_axis, q_mul, when

up = lambda z: np.array([0, 0, z])

# From nothing to the ruin. These lean on each other there, so they come up as one piece (TOGETHER).
WRECK = r"deck0-|rail0-|rim0-[bl]|joist0-|strut0-bl|deck1-l|rim1-l|joist1-l|rail1-l|drum-b|spare2|post-br-up"
SIDE = r"deck1-r|rim1-r|joist1-r|rail1-r|rim0-r"
BACK = r"deck-l|rim-l|joist-l|top-l"


class Return(one.Return):
    SECONDS = 30  # of the film: a third more to put up than at level 1
    AXLE, ROPE = 11.95, 6.36
    LOWER, PULL = (.884, .936), (.940, .968)
    LEAN = 2, 5, .45  # its timbers are longer
    SPLIT = one.SPLIT | {"gold1", "gold2", "gold3"}
    SEAT = {"post-fr": .356, "post-br": .364, "post-bl": .371, "post-fl": .378}
    TOGETHER = [(WRECK, 5.7), (SIDE, 3.0), (BACK, 2.4), ("gate-f", 2.1), ("gate-b", 1.0), ("post-br-top|strut0-br", 1.5)]
    FREE = [(-.50, .80, 4.8, 5.6), (1.25, 2.30, 5.7, 6.3)]  # right of the ladders and kegs, behind the frames
    CHUTE = (-2.05, 7.02), (-4.95, 6.20), 1.35
    SPOOL = (3.5, -4.55, 0)
    RISE = [
        ("feet", .010, .085), ("shaft", .025, .07), ("post-..$", .020, .095), ("sill", .050, .06), ("floor-", .062, .06), ("low-", .080, .06),
        (WRECK, .085, .115), (SIDE, .150, .090), (BACK, .165, .080), ("gate-b", .175, .060), ("gate-f", .180, .070),
        ("post-..-top|strut0-br", .110, .075), ("post-..-up", .120, .075), ("x", .155, .075), ("trough|prop", .100, .08), ("cart", .140, .08, 0, 0, .008),
        ("bucket", .185, .06), ("drum-f", .190, .080), ("axle|coil", .205, .070), ("ladder", .200, .070), ("keg", .200, .05, 0, 0, .004), ("deck-r", .225, .05)]
    WAY = {
        2: [("drum-b", .318, .065, 0, 0, 0), ("axle|coil", .374, .055, 0, 0, 0), ("drum-f", .406, .060, 0, 0, 0),
            ("cart", .318, .052, 0, .7, .010), ("bucket", .380, .045, 0, 1.0, 0), ("floor-", .325, .045, 0, 1.2, .003), ("low-", .392, .045, 1.2, .6, .004),
            ("rim1-l|joist1-l", .380, .055, .8, 1.0, 0), ("deck1-l", .382, .055, .4, 1.5, .002), ("rail1-l", .386, .055, .6, 1.0, .004), ("post-..-up", .388, .055, 0, 3.0, 0),
            ("rim0-[lr]|joist0-l", .394, .045, .6, .8, 0), ("rim0-|joist0-", .388, .046, .8, .8, 0), ("strut0-", .404, .046, 1.2, .2, 0),
            ("deck0-l", .404, .045, .3, 1.2, .003), ("deck0-r", .410, .045, .3, 1.2, .003), ("rail0-", .448, .042, .9, .9, .004),
            ("rim1-|joist1-", .396, .058, .8, 1.0, 0), ("deck1-r", .412, .050, .4, 1.5, .003), ("rail1-", .452, .048, .9, .9, .005), ("strut1-", .444, .046, 1.2, .2, 0),
            ("x", .456, .056, 1.6, .2, 0), ("prop", .384, .050, -.6, 3.0, 0), ("trough", .424, .060, 0, 1.6, 0), ("ladder", .490, .048, 1.2, .6, 0),
            ("deck-l(0|1|10)$", .462, .048, 0, 0, 0), ("deck-l[245]$", .472, .048, 0, 0, 0), ("deck-l[689]$", .482, .048, 0, 0, 0), ("deck-r", .492, .048, 0, 0, 0), ("rim-", .476, .050, 0, 0, 0),
            ("post-f.", .486, .045, 0, .8, 0), ("gate-f", .498, .055, 0, 0, 0), ("gate-b", .500, .050, 0, 1.0, 0), ("keg", .496, .045, 0, .8, .002)],
        3: [("low-|rail0-", .566, .040, 1.0, .8, .002), ("post-fl-up", .564, .060, 0, 3.0, 0), ("post-fr-up", .576, .060, 0, 3.0, 0),
            ("deck1-l", .598, .052, .4, 1.6, .003), ("deck1-r", .600, .052, .4, 1.6, .003), ("x2b", .618, .048, 1.6, .2, 0), ("x2f1", .630, .048, 1.6, .2, 0), ("x2f2", .640, .056, 1.6, .2, 0),
            ("rail1-", .640, .050, .9, .9, .003), ("rim-", .640, .057, .8, 1.0, 0), ("joist-", .648, .055, 0, 1.6, 0), ("strut-", .652, .052, 1.4, .2, 0),
            ("deck-r", .666, .052, .4, 1.6, .0018), ("deck-l[689]$", .680, .052, .4, 1.6, 0), ("deck-l[245]$", .688, .052, .4, 1.6, 0), ("deck-l", .696, .052, .4, 1.6, 0),
            ("keg", .700, .040, 0, .8, .003), ("spare1", .738, .045, 1.4, .6, 0), ("spare2", .752, .045, 1.4, .6, 0),
            ("gate-f-post", .704, .058, 0, 0, 0), ("gate-b-post", .710, .058, 0, 0, 0), ("gate-f-beam", .730, .058, 0, 0, 0), ("gate-b-beam", .736, .058, 0, 0, 0),
            ("top-l", .742, .058, .9, 1.0, .004), ("drum-f", .752, .070, 0, 0, 0), ("coil", .770, .070, 0, 0, 0), ("drum-b", .786, .072, 0, 0, 0),
            ("top-b", .788, .058, .9, 1.0, .004), ("top-r", .796, .058, .9, 1.0, .004), ("top-f", .852, .058, .9, 1.0, .004), ("cart3", .852, .052, 0, .5, 0)]}
    # It would go through the tower: it sinks where it lies and comes up at its new place. Group and hour it leaves.
    DIVE = [("gate-f", .306), ("keg[156]", .308)]
    GONE = [("cart3", .303), ("spare2|x2f2", .304), ("top-l|joist-l", .312)]  # not in stage 2: when it sinks
    LATE = "cart3"  # comes up where it stands
    STACK = "deck-|rim-", (9.0, 0, 2.0), (4.0, 0, 2.5)  # boards that wait on a deck: arrows of leaving it and of arrival
    # Stage, group: arrow of leaving and of arrival in place of those of the table; None keeps that one.
    ROUND = [
        (2, "drum-f|coil|axle", (0, 0, 3.0), (3.9, -1.55, .3)), (2, "drum-b", (.5, -1.0, 3.6), (0, 0, 1.6)),
        (2, "deck-|rim-", (3.0, 1.0, 1.6), (8.0, .5, 1.3)),  # under the middle deck from the open right side
        (3, "post-fl-up", (0, -3.0, 5.0), (0, -2.5, 3.0)), (3, "post-fr-up", (1.5, 0, 4.0), (2.0, -1.5, 3.0)),
        (3, "gate-", None, (0, 2.5, 3.2)), (3, "drum-f|coil", (3.2, -1.3, 5.0), (0, 0, 4.0)), (3, "drum-b", (0, 0, 5.0), (0, 0, 4.0)),
        (3, "keg", (1.2, 0, 1.3), None)]

    def move(self, part, t0, row, a, b, leave):
        out = one.outwards(b[0]) * row[3] if row[3] >= 0 else np.array([row[3], 0, 0])
        arrive = out + up(row[4])
        stage = 2 if t0 < one.STAGES[2] else 3
        for s, names, go, come in self.ROUND:
            if s == stage and re.match(names, part.name):
                leave, arrive = leave if go is None else go, arrive if come is None else come
        if stage == 3 and re.match(self.STACK[0], part.name) and a[0][2] > 2:
            leave, arrive = self.STACK[1:]
        part.go(t0, t0 + row[2], a, b, leave, arrive)

    def sink(self, part, a, t0=None):
        t0 = next((t for names, t in self.GONE if re.match(names, part.name)), None) if t0 is None else t0
        if t0 is None:
            return super().sink(part, a)
        part.go(t0, t0 + .05, a, (a[0] - up(self.high(part, a[1]) + a[0][2] + .15), a[1], 1.0))

    @staticmethod
    def high(part, q):
        """How far it reaches above its middle when it is turned so."""
        return one.q_turn(np.asarray(q)[None], part.co - part.pivot)[:, 2].max()

    def buried(self, part, b):
        if part.name != self.LATE:
            return super().buried(part, b)
        self.holes.append((b[0][0], b[0][1], part))
        q = q_mul(q_axis((1, .4, 0), .30), b[1])
        return b[0] * (1, 1, 0) - up(self.high(part, q) + .12), q, 1.0

    def travel(self, part, g, s, a, b):
        if s == 3 and g == "axle":  # left behind by drums and coil it drops, then slides through frames and hubs from the front
            low, front = a[0] - up(a[0][2] - .16), b[0] + (0, -4.3, 0)
            part.go(.802, .816, a, (low, a[1], 1))
            part.go(.816, .862, (low, a[1], 1), (front, b[1], 1), (1.0, -3.0, 4.0), (.4, -2.0, -1.0))
            part.go(.862, .892, (front, b[1], 1), b)
        elif s == 3 and g == "bucket":  # in through the gap of the railing, up through the hole of the lowest deck
            low = b[0] - up(LOW)
            under = low * (1, 1, 0) + up(1.35)
            part.go(.838, .868, a, (under, b[1], 1), up(.7), (-.4, -2.0, .1))
            part.go(.870, .902, (under, b[1], 1), (low, b[1], 1))
            part.go(*self.PULL, (low, b[1], 1), b)
        else:
            t0, row = when(self.WAY[s], g)
            gone = next((t for names, t in self.DIVE if s == 2 and re.match(names, g)), None)
            if gone is None:
                self.move(part, t0, row, a, b, up(1.6 + .35 * abs(b[0][2] - a[0][2])))
                return
            self.sink(part, a, gone)
            part.gap = part.segs[-1][1], t0
            part.go(t0, t0 + row[2], (b[0] - up(self.high(part, b[1]) + b[0][2] + .15), b[1], 1.0), b)

    def gold(self):
        """What the ruin spilt jumps back into the two carts that stand first; the third is filled last."""
        carts = [(self.stones(f"gold{n}", f"gold.{2 * n - 1}", 2)[3], its) for n, its in ((1, lambda c: c[0] < 0), (2, lambda c: True))]
        self.nuggets(carts, .0028)
        self.fill("gold1", "gold.0", "gold.1", .880, .950)
        self.fill("gold2", "gold.2", "gold.3", .895, .965)
        self.fill("gold3", "gold.4", "gold.5", .908, .978)
