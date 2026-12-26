"""Levels 2 and 3 of the Crystal Mine as a Blender solid (T440, T396), out of the very code of level 1.

    blender -b --factory-startup -t 8 -P build_level.py -- <3|2> build <level.blend> <checkout with unreal SourceArt> <warlords-media>
    blender -b <level.blend> -t 8 -P build_level.py -- <3|2> <view> <out.png> <checkout> <warlords-media> [scale of the picture, 1]

Views as in character.py. WBC2 draws the stone, its foot and the rubble the same at every level, so they
run from character.py itself, with the same rocks; only what a larger level adds is written here. Numbers
in brackets are the parts of "Level 3" in wbc2-details.md; "Level 2" there says which of them it has. Metres, front -Y, right +X, ground 0.
stages_level.py takes level 3 apart (T400); level 2 has no stages yet.
"""
import sys
from pathlib import Path

LEVEL = int(sys.argv.pop(sys.argv.index("--") + 1))
assert LEVEL in (2, 3), LEVEL
SOURCE = (Path(__file__).resolve().parent / "character.py").read_text()


def run(start, end, swap=()):
    """Run character.py from `start` up to `end`, some of its text replaced."""
    text = SOURCE[SOURCE.index(start):]
    text = text[:text.index(end)] if end else text
    for old, new in swap:
        assert old in text, old
        text = text.replace(old, new)
    exec(compile(text, "character.py", "exec"), globals())


def traced(points, k, dx, z0):
    """Outline read off BRC2 enlarged 24 times: k metres a pixel, dx the pixel of u = 0, z0 the height of pixel 0."""
    return [((x - dx) * k[0], z0 - y * k[1]) for x, y in points]


# [1] The signs over the fish of level 1. On the leaning stone u counts from its axis.
LEAF_A = [(118, 575), (106, 500), (128, 425), (160, 378), (192, 370), (212, 392), (185, 440), (152, 490), (130, 522)]
LEAF_B = [(125, 598), (152, 588), (215, 520), (280, 460), (345, 408), (328, 395), (245, 390), (218, 425), (172, 488), (138, 540)]
BOW = [(235, 525), (275, 495), (318, 472), (330, 520), (350, 580), (348, 640), (328, 678), (296, 690), (276, 672), (275, 630), (262, 580)]
EYE = [(275, 110), (300, 45), (325, 35), (325, 140), (380, 195), (402, 250), (395, 325), (350, 365), (290, 378), (240, 355), (190, 300), (168, 220), (172, 160), (210, 118)]
HOLE = [(212, 178), (238, 165), (248, 200), (275, 228), (320, 252), (322, 298), (290, 306), (250, 280), (218, 235)]
SIGNS = [traced(p, (.0037, .0034), 219, 8.78) for p in (LEAF_A, LEAF_B, BOW)]
if LEVEL == 3:
    SIGNS += [traced(p, (.0030, .0031), 236, 8.70) for p in (EYE, HOLE)]

VIOLET = ((.085, .062, .47, 1), (.30, .25, .85, 1))
ORANGE = ((.40, .070, .006, 1), (.88, .27, .035, 1))
RED = ((.20, .004, .006, 1), (.62, .035, .016, 1))
# carts: colour, place of the middle, degrees the tongue turns from the front to the right, load of upright splinters
CARTS = [("violet", (.22, -4.55), 0, False), ("orange", (2.90, -3.85), 30, False), ("red", (-2.25, -3.60), -27, True)][:LEVEL]
# crystal groups: foot, then the tip from the foot and the thickness of each crystal
GROUPS = {
    "orange": ((2.60, -.85, .04), [((-.22, -.18, 2.30), .22), ((-.85, -.75, 1.20), .28), ((.22, .18, 1.80), .24), ((.62, .48, 1.62), .25),
                                   ((.85, .72, 1.05), .20), ((-.42, -.72, .52), .21), ((.22, -.72, .50), .22), ((.68, -.32, .58), .20)]),
    "red": ((-2.55, -.60, .04), [((.02, .02, 3.05), .37), ((-.85, -.80, 1.30), .32), ((.72, .70, 1.95), .26),
                                 ((-.38, -.62, .62), .23), ((.42, -.70, .66), .22), ((-.55, .30, .95), .20), ((.30, -.25, 1.15), .19)]),
}

run("import math", "# ---------- the battle", [
    ("MID = (.85, -1.9)", "MID = (.70, -2.0)"),
    ("SPOTS = [(-7.4, -2.6), (-6.0, -4.8), (-1.6, -5.4), (1.4, -5.2), (4.4, -4.0), (6.2, -1.6), (7.4, 1.6), (-8.0, .6)]",
     "SPOTS = [(-7.6, -2.0), (-6.2, -4.6), (-2.7, -5.7), (2.1, -5.4), (4.9, -4.1), (6.5, -1.6), (7.4, 1.8), (-7.6, 1.4)]"),
    ("DOTS = [(-.02, 7.12, .20), (.06, 7.72, .15)]", "DOTS = []"),
    ("    for (x0, y0), (x1, y1) in zip(RUNE, RUNE[1:] + RUNE[:1]):", "    for (x0, y0), (x1, y1) in (e for line in [RUNE, *SIGNS] for e in zip(line, line[1:] + line[:1])):"),
    ("(.085, .062, .47, 1), (.30, .25, .85, 1)", "COLOUR"),
    ("    CRYSTAL = crystal_material()\n", "    COLOUR = VIOLET\n    CRYSTAL = crystal_material()\n"),
    ("rnd.uniform(.15, 1.1))).normalized() * rnd.uniform(.16, .34)", "rnd.uniform(.15, 1.1) + 2.2 * UPRIGHT)).normalized() * rnd.uniform(.16, .34) * (1 + .5 * UPRIGHT)"),
    ("    holder.location = (.22, -4.55, 0)\n    holder.rotation_euler.z = math.radians(-92)", "    holder.location = (*CART_AT, 0)\n    holder.rotation_euler.z = math.radians(-92 + CART_TURN)"),
    ("    cart()\n    barrel(3.62, -2.05, .25, .66, .4)\n    barrel(4.12, -1.62, .32, .88, 1.9)\n", "    larger()\n"),
    ("def barrel(", '''def larger():
    """[2] to [5]: crystal groups, carts, and the loose rocks and barrels that make room for them."""
    global CRYSTAL, COLOUR, CART_AT, CART_TURN, UPRIGHT
    crystal_of = {"violet": CRYSTAL}
    for name, colour in (("orange", ORANGE), ("red", RED)):
        COLOUR = colour
        crystal_of[name] = crystal_material()
        crystal_of[name].name = "crystal-" + name
    names = [c[0] for c in CARTS]
    for o in [o for o in mine.children if o.name.startswith("rock")]:
        v = np.empty(len(o.data.vertices) * 3, np.float32)
        o.data.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        x, y = (v.min(0) + v.max(0))[:2] / 2
        r = np.ptp(v[:, 0]) / 2
        if 2.2 < x < 3 and -3.2 < y < -2 and r > .12:  # the group at the front right goes behind the new cart
            o.location = (.72, .62, 0)
        near = min(math.hypot(x - GROUPS[n][0][0], y - GROUPS[n][0][1]) - r for n in names if n in GROUPS)
        if near < .28 or ("red" in names and x + r * .5 < -2.05 and y < .75):
            bpy.data.objects.remove(o)
    for name, at, turn, upright in CARTS:
        CRYSTAL, CART_AT, CART_TURN, UPRIGHT = crystal_of[name], at, turn, upright
        cart()
        if name in GROUPS:
            foot, tips = GROUPS[name]
            for i, (tip, r) in enumerate(tips):
                crystal(foot, Vector(foot) + Vector(tip), r, (700 if name == "red" else 600) + i)
    barrel(4.55, -1.72, .25, .66, .4)
    barrel(5.02, -1.25, .32, .88, 1.9)


def barrel('''),
])

# Same pixels per metre as level 1, on larger pictures. The camera of `game` is that of level 1.
run("# ---------- the battle", None, [
    ('"ORTHO", 11.4', '"ORTHO", 11.4 * 1280 / 1152'),
    ("(.8, -1.5, 3.8), 40, (1024, 1152)", "(.7, -1.7, 3.6), 40, (1240, 1280)"),
    ("(*MID, 4.6), 40, (2048, 2048)", "(*MID, 4.6 + 11.4 * 64 / 1152), 40, (2276, 2276)"),
    ("(*MID, 2.6), 40, (2048, 2048)", "(*MID, 2.6), 40, (2276, 2276)"),
])
