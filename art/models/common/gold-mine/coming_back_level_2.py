"""The Gold Mine of level 2 coming back by itself (T441): its own hours and ways, on the code of level 3.

One deck between the ground and the platform, two carts. The two halves of the broken deck rise and close first; the
gear waits as one spool where the second cart will stand. The front of the upper storey stays open until the boards
are stacked on the deck, and the trough waits beside the heap from then until the platform is there to hold it.
"""
import numpy as np

import coming_back_level as three
from coming_back_level import one, up  # one: the rules of level 1, which export_mine.py asks for

# What leans on each other in the ruin comes up as one piece: the broken deck with the timber across it, and the platform.
WRECK = r"deck0-|rail0-|rim0-|joist0-|strut0-|post-fl-up"
PLATFORM = r"deck-l|rim-l|joist-l|top-l"


class Return(three.Return):
    SECONDS = 27  # of the film: between level 1 (24) and level 3 (30)
    AXLE, ROPE = 9.15, 3.26
    SPLIT = three.one.SPLIT | {"gold1", "gold2"}
    TOGETHER = [(WRECK, 5.0), (PLATFORM, 2.7), ("gate-f", 2.3), ("gate-b", 1.0)]
    FREE = [(-.45, .55, 4.9, 5.6), (1.20, 2.10, 5.5, 6.1)]  # right of the timbers and kegs, behind the frames
    CHUTE = (-1.62, 7.92), (-4.95, 6.73), 2.28
    SPOOL = (2.2, -4.75, 0)
    LATE, STACK = "cart2", ("deck-", (4.0, -4.5, 1.5), (5.0, 0, 2.5))
    RISE = [
        ("feet", .010, .085), ("shaft", .025, .07), ("post-..$", .020, .095), ("sill", .050, .06), ("floor-", .062, .06), ("low-", .080, .06),
        (WRECK, .090, .110), (PLATFORM, .160, .085), ("gate-b", .175, .060), ("gate-f", .180, .070), ("post-..-top", .110, .075), ("post-..-up", .130, .075),
        ("x", .165, .075), ("trough|prop", .100, .08), ("cart", .140, .08, 0, 0, .008), ("bucket", .185, .06), ("drum-b", .185, .080), ("drum-f", .195, .080),
        ("axle|coil", .205, .070), ("keg", .200, .05, 0, 0, .004), ("deck-r", .225, .05)]
    WAY = {
        2: [("drum-b", .318, .065, 0, 0, 0), ("axle|coil", .374, .055, 0, 0, 0), ("drum-f", .406, .060, 0, 0, 0), ("post-fl-up", .330, .058, 0, 0, 0),
            ("cart", .335, .050, 0, .7, 0), ("bucket", .385, .050, 0, 1.0, 0), ("floor-", .325, .045, 0, 1.2, .003), ("low-", .392, .045, 1.2, .6, .004),
            ("post-fr-up", .402, .050, .6, 1.2, 0), ("post-..-up", .388, .055, 0, 3.0, 0), ("rim0-[lr]|joist0-[lr]", .390, .045, .6, .8, 0), ("rim0-|joist0-", .388, .058, .8, .8, 0),
            ("strut0-", .404, .046, 1.2, .2, 0), ("deck0-l", .404, .045, .3, 1.2, .003), ("deck0-r", .410, .045, .3, 1.2, .003), ("rail0-", .452, .042, .9, .9, .004),
            ("x0", .452, .052, 1.6, .2, 0), ("x1", .482, .050, 1.6, .2, 0), ("rim-b", .486, .060, 0, 1.6, 0), ("trough", .468, .058, 0, 1.6, 0), ("prop", .516, .038, 0, 0, 0),
            ("deck-l(0|1|10)$", .462, .048, 0, 0, 0), ("deck-l[245]$", .472, .048, 0, 0, 0), ("deck-l[689]$", .482, .048, 0, 0, 0), ("deck-r", .492, .048, 0, 0, 0),
            ("gate-b", .496, .050, 0, 1.0, 0), ("gate-f", .500, .052, 0, 0, 0), ("keg", .500, .040, 0, .8, .002)],
        3: [("low-", .568, .040, 1.0, .8, .002), ("deck0-l", .574, .044, 0, 0, .006), ("deck0-r", .574, .044, 0, 0, .003), ("rail0-f", .616, .042, .9, .9, .003), ("rail0-", .606, .042, .9, .9, .003),
            ("post-fl-up", .600, .060, 0, 3.0, 0), ("post-fr-up", .612, .060, 0, 3.0, 0), ("x1b2", .630, .048, 1.6, .2, 0), ("x1f1", .656, .048, 1.6, .2, 0), ("x1f2", .660, .062, 1.6, .2, 0),
            ("rim-b", .648, .040, .3, .5, 0), ("rim-", .652, .068, .8, 1.0, 0), ("joist-", .668, .052, 0, 1.6, 0), ("strut-", .672, .060, 1.4, .2, 0),
            ("deck-r(0|1|10)$", .686, .052, .4, 1.6, 0), ("deck-r", .690, .052, .4, 1.6, .0018), ("deck-l[689]$", .696, .052, .4, 1.6, 0), ("deck-l[245]$", .704, .052, .4, 1.6, 0), ("deck-l", .712, .052, .4, 1.6, 0),
            ("keg", .690, .040, 0, .8, .003), ("prop", .690, .056, 0, 0, 0), ("gate-f-post", .718, .056, 0, 0, 0), ("gate-b-post", .724, .056, 0, 0, 0),
            ("gate-f-beam", .742, .056, 0, 0, 0), ("gate-b-beam", .748, .056, 0, 0, 0), ("top-l", .754, .056, .9, 1.0, .004),
            ("drum-f", .758, .068, 0, 0, 0), ("coil", .774, .068, 0, 0, 0), ("drum-b", .788, .070, 0, 0, 0),
            ("top-b", .790, .056, .9, 1.0, .004), ("top-r", .798, .056, .9, 1.0, .004), ("top-f", .852, .056, .9, 1.0, .004), ("cart2", .852, .052, 0, .5, 0)]}
    DIVE = [("gate-f", .306), ("prop", .310), ("keg[15]", .308)]
    GONE = [("cart2", .303), ("deck-r9|top-l|joist-l|rim-l", .312)]
    ROUND = [
        (2, "drum-f|coil|axle", (0, 0, 3.0), (3.9, -1.55, .3)), (2, "drum-b", (1.5, -1.0, 4.0), (0, 0, 3.0)),
        (2, "post-fl-up", (2.5, -1.0, 3.0), (1.5, 0, 2.5)), (2, "bucket", (2.0, -.8, 3.4), (4.0, 0, 1.2)),
        (2, "deck-", (6.0, 0, 5.0), (3.0, -4.0, 2.5)),  # round the right side, in at the open front
        (3, "deck0-l", None, (0, -2.5, 0)), (3, "deck0-r", None, (3.0, 0, .6)),
        (3, "post-fl-up", (0, -3.0, 5.0), (0, -2.5, 3.0)), (3, "post-fr-up", (1.5, 0, 4.0), (2.0, -1.5, 3.0)),
        (3, "prop", (-.5, -1.5, 3.5), (-.3, -2.5, 1.5)),
        (3, "gate-", None, (0, 2.5, 3.2)), (3, "drum-f|coil", (3.2, -1.3, 5.0), (0, 0, 4.0)), (3, "drum-b", (0, 0, 5.0), (0, 0, 2.8)),
        (3, "keg", (1.2, 0, 1.3), None)]
    SHED = {"deck0-r": (4.4, None), "deck0-l": (None, -3.1)}  # boards that hang over the floor go beside the tower: x, y

    def sink(self, part, a, t0=None):
        to = self.SHED.get(part.name[:7])
        if to is None or t0 is not None:
            return super().sink(part, a, t0)
        x, y = (new if new is not None else old for new, old in zip(to, a[0]))
        t0 = .345 + .02 * self.rnd.random()
        part.go(t0, t0 + .055, a, (np.array([x, y, -self.high(part, a[1]) - .15]), a[1], 1.0), up(.8), up(2.5))

    def travel(self, part, g, s, a, b):
        if s == 3 and g == "trough":  # out of the way of posts and braces, then up to the platform and its prop
            wait = np.array([-5.6, -4.4, a[0][2] - 3.72]), a[1], 1.0
            part.go(.564, .606, a, wait, (-.5, -2.0, 1.5), up(2.0))
            part.go(.744, .800, wait, b, up(5.0), (-1.2, -1.5, 2.0))
        elif s == 3 and g == "bucket":  # over the shaft, then up through the hole of the deck
            low = b[0] - up(three.LOW)
            under = low * (1, 1, 0) + up(1.45)
            part.go(.838, .866, a, (under, b[1], 1), up(.5), (.8, 0, .1))
            part.go(.866, .902, (under, b[1], 1), (low, b[1], 1))
            part.go(*self.PULL, (low, b[1], 1), b)
        else:
            super().travel(part, g, s, a, b)

    def gold(self):
        self.nuggets([(self.stones("gold1", "gold.1", 2)[3], lambda c: True)], .0028)
        self.fill("gold1", "gold.0", "gold.1", .885, .955)
        self.fill("gold2", "gold.2", "gold.3", .900, .970)
