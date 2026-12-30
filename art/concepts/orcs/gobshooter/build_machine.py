"""The Gobshooter as one Blender solid: source of its views and its high detail model (T675).

    blender -b --factory-startup -P build_machine.py -- <textures> <out_dir> [pictures] [pixels] [samples]

`pictures`: a list like body:front,wheel:left,all:corner; parts are in PARTS. Left is the machine's own left.
Metres, front -Y, ground 0, middle of the machine at 0. Places come from machine_plan.py, which the light model
shares. Materials and shapes: art/concepts/common/solid.py; shape of the wheel: the one of the Dwarf Ballista.
Textures (Poly Haven, CC0, 2k jpg): dark_wood_diff, dark_wood_rough, rough_wood_disp, rusty_metal_02_diff.
"""
import math, os, random, sys
import bpy
from mathutils import Matrix, Vector as V, noise
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "../../common")]
import solid as S
from machine_plan import *

args = sys.argv[sys.argv.index("--") + 1:] + [None] * 5
TEX, OUT, VIEW, PIXELS, SAMPLES = args[0], args[1], args[2] or "all:corner", int(args[3] or 1024), int(args[4] or 48)
random.seed(4); bpy.ops.wm.read_factory_settings(use_empty=True); scene = bpy.context.scene
sharp = S.Nodes.edge; S.Nodes.edge = lambda n, radius: n.math("MULTIPLY", sharp(n, radius * .4), .62)              # worn edges as thin lines, not as a halo round every nail
S.materials(TEX, (.028, .115, .39, 1)); S.M["oak"] = S.wood("oak", (.032, .018, .010, 1), (.150, .086, .046, 1), (.27, .17, .10, 1))   # darker and browner than the wood of the common buildings


def horn(name):
    """Pale horn: long dark streaks, brown toward the tips."""
    n = S.Nodes(name); uv = n.add("ShaderNodeMapping", {"Vector": n.add("ShaderNodeUVMap"), "Scale": (1.6, 9, 1)})
    long = n.add("ShaderNodeTexNoise", {"Vector": uv, "Scale": 2.2, "Detail": 6}); broad = n.noise(3.2, 4)
    c = n.mix(n.ramp(long, .30, .66), (.16, .085, .034, 1), (.50, .34, .165, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.math("ADD", n.math("MULTIPLY", broad, .5), n.math("MULTIPLY", long, .5)), .50, .57), .9), c, (.050, .026, .013, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.06), .3, .9), .7), c, (.06, .035, .018, 1))
    return n.finish(c, .55, 0, long, .35, .01)


def ivory(name):
    n = S.Nodes(name); fine = n.noise(9, 7)
    c = n.mix(n.ramp(n.noise(3, 4), .3, .7), (.30, .195, .09, 1), (.52, .37, .20, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(fine, .57, .61), .9), c, (.085, .048, .022, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.06), .3, .9), .7), c, (.10, .06, .03, 1))
    return n.finish(c, .6, 0, fine, .35, .01)


def leather(name, dark, light, pale):
    n = S.Nodes(name); fine, broad = n.noise(26, 8), n.noise(3.4, 5)
    c = n.mix(n.ramp(broad, .32, .68), dark, light)
    c = n.mix(n.math("MULTIPLY", n.ramp(fine, .55, .72), .35), c, tuple(v * .35 for v in dark[:3]) + (1,))
    c = n.mix(n.math("MULTIPLY", n.edge(.02), .6), c, pale)
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.10), .25, .9), .8), c, tuple(v * .16 for v in dark[:3]) + (1,))
    return n.finish(c, .7, 0, n.math("ADD", fine, broad), .5, .012)


def cloth(name, colour):
    n = S.Nodes(name); fine, broad = n.noise(30, 8), n.noise(4, 5); dark = tuple(v * .45 for v in colour[:3]) + (1,)
    c = n.mix(n.ramp(broad, .3, .7), dark, colour)
    c = n.mix(n.math("MULTIPLY", n.ramp(fine, .5, .75), .25), c, tuple(min(1, v * 1.8 + .02) for v in colour[:3]) + (1,))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.noise(7, 9), .53, .64), .75), c, (.115, .062, .030, 1))              # rubbed through to the brown
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.05), .4, .95), .6), c, (.008, .015, .04, 1))
    return n.finish(c, .9, 0, n.math("ADD", fine, broad), .6, .012)


S.M.update(horn=horn("horn"), ivory=ivory("ivory"), seat=leather("seat", (.060, .017, .008, 1), (.255, .070, .022, 1), (.42, .17, .07, 1)),
           hide=leather("hide", (.10, .035, .014, 1), (.23, .085, .034, 1), (.36, .17, .08, 1)), cloth=cloth("cloth", (.024, .074, .205, 1)))


def plate(mat, x, outline, grain=(0, 1, 0), bevel=.010, uneven=0):
    n = len(outline); f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    return S.finish([(s, y, z) for s in x for y, z in outline], f, mat, grain, bevel=bevel, uneven=uneven)


def sheet(mat, grid, thick, bevel=.006, smooth=True):
    """A bent sheet: rows of points, thickness along its normals, softened."""
    r, c = len(grid), len(grid[0]); faces = [(i * c + j, i * c + j + 1, (i + 1) * c + j + 1, (i + 1) * c + j) for i in range(r - 1) for j in range(c - 1)]
    o = S.finish([p for row in grid for p in row], faces, mat, (0, 0, 1)); m = o.modifiers.new("t", "SOLIDIFY"); m.thickness, m.offset = thick, 0
    s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 2; return o


def wound(mat, path, radii, thick, loose=.25):
    """Rope wound side by side round a bent path."""
    length = [0]
    for a, b in zip(path, path[1:]): length.append(length[-1] + (b - a).length)
    turns = round(length[-1] / (thick * 1.9)); pts = []
    for k in range(turns * 28 + 1):
        s = length[-1] * k / (turns * 28); i = max(j for j in range(len(path) - 1) if length[j] <= s + 1e-9); f = (s - length[i]) / (length[i + 1] - length[i])
        c, r, t = path[i].lerp(path[i + 1], f), radii[i] + (radii[i + 1] - radii[i]) * f, (path[i + 1] - path[i]).normalized(); side = t.cross(V((0, 0, 1))).normalized(); a = 2 * math.pi * k / 28
        pts.append(c + t * thick * .3 * math.sin(k / 28 * 2.1) + (r + thick * (.8 + loose * math.sin(k / 28 * 2.4) * math.sin(k / 28 * .7))) * (math.cos(a) * side + math.sin(a) * t.cross(side)))
    return S.tube(mat, pts, thick, 10)


def nails(rows, normal, r=.016, high=.6, mat="worn"):
    for p in rows: S.stud(mat, p, normal, r, high)


# ---------------------------------------------------------------- body: beam, nose, axle, tail
S.group("body")
for s in (-1, 1):                                                                                 # two half logs leave the groove between them
    S.beam("oak", (s * (GROOVE + BEAM) / 2, NOSE + .02, (TOP + LOW) / 2), (s * (GROOVE + BEAM) / 2, TAIL, (TOP + LOW) / 2), BEAM - GROOVE, TOP - LOW, bevel=.018, uneven=.018)
    rail = sorted((s * (GROOVE - .012), s * (BEAM + .014)))
    S.box("cast", rail, (NOSE, TAIL), (TOP - .012, TOP + RAIL), (0, 1, 0), .012, .008)                      # iron rail, a lip down the side
    S.box("cast", sorted((s * (BEAM - .004), s * (BEAM + .018))), (NOSE, TAIL), (TOP - .075, TOP + .004), (0, 1, 0), .008, .005)
    nails([(s * (GROOVE + BEAM) / 2, y, TOP + RAIL) for y in [NOSE + .30 + .165 * k for k in range(19)] if y < TAIL - .32], (0, 0, 1))
    nails([(s * (BEAM + .018), y, TOP - .036) for y in [NOSE + .22 + .165 * k for k in range(20)] if y < TAIL - .32], (s, 0, 0), .013)
    for y, LOZENGE in zip(LOZENGES, PLATES):                                                                            # lozenge plates on both sides
        c = (TOP + LOW) / 2 - .035
        plate("cast", sorted((s * (BEAM - .01), s * (BEAM + .022))), [(y + a, c + b) for a, b in LOZENGE], bevel=.008)
        nails([(s * (BEAM + .022), y + a * .80, c + b * .78) for a, b in LOZENGE] + [(s * (BEAM + .022), y - .01, c + .01)], (s, 0, 0), .018)
S.box("tar", (-GROOVE, GROOVE), (NOSE + .02, TAIL), (LOW + .01, FLOOR), (0, 1, 0), .004, .010)                    # floor of the groove
# nose: block and clamp that hold the bow
S.box("cast", (-BEAM - .035, BEAM + .035), (NOSE - .035, NOSE + .20), (LOW - .035, TOP - .02), (1, 0, 0), .016, .010)
front, back, over = BOW_Y - GRIP, BOW_Y + GRIP, BOW_Z + GRIP
for s in (-1, 1):                                                                                 # straps: up the block, tight round the square grip, down behind it
    x = sorted((s * .115, s * .190)); wide = sorted((s * .112, s * .193))
    S.box("iron", x, (NOSE - .065, NOSE - .030), (LOW - .06, BOW_Z - GRIP - .004), (0, 0, 1), .010, 0)
    S.box("iron", wide, (NOSE - .068, front + .002), (BOW_Z - GRIP - .036, BOW_Z - GRIP + .001), (0, 1, 0), .010, 0)
    S.box("iron", x, (front - .032, front + .001), (BOW_Z - GRIP - .03, over + .028), (0, 0, 1), .010, 0)
    S.box("iron", wide, (front - .034, back + .034), (over - .001, over + .031), (0, 1, 0), .010, 0)
    S.box("iron", x, (back - .001, back + .032), (TOP, over + .028), (0, 0, 1), .008, 0)
    nails([(s * .152, NOSE - .065, z) for z in (LOW - .01, LOW + .30)] + [(s * .152, front - .032, BOW_Z + .02)], (0, -1, 0), .019); nails([(s * .152, y, over + .031) for y in (BOW_Y - .05, BOW_Y + .05)], (0, 0, 1), .018)
    claw = [(.150, NOSE - .045, .895), (.142, NOSE - .110, .878), (.128, NOSE - .158, .828), (.112, NOSE - .162, .768), (.098, NOSE - .132, .722), (.088, NOSE - .098, .708)]                     # forged claws over the bolt
    S.tube("cast", [V(p[:3]) for p in spline([(s * p[0], *p[1:]) for p in claw], 6)], [.040 - .028 * (k / 30) ** 1.6 for k in range(31)], 14)
    claw = [(.142, NOSE - .035, .500), (.128, NOSE - .092, .512), (.105, NOSE - .122, .552), (.080, NOSE - .122, .604), (.066, NOSE - .100, .640)]                                             # and under it, round the nailed block
    S.tube("cast", [V(p[:3]) for p in spline([(s * p[0], *p[1:]) for p in claw], 6)], [.034 - .024 * (k / 24) ** 1.6 for k in range(25)], 14)
S.box("cast", (-.100, .100), (NOSE - .075, NOSE - .02), (LOW + .005, TOP - .055), (1, 0, 0), .012, .006); nails([(x, NOSE - .075, z) for x in (-.076, .076) for z in (LOW + .035, LOW + .20)], (0, -1, 0), .016)
S.rod("iron", (-.170, NOSE - .110, .790), (.170, NOSE - .110, .790), .040, .012, 6); S.rod("cast", (-.062, NOSE - .110, .790), (.062, NOSE - .110, .790), .060, .014, 8)                                    # heavy bolt, its nut in the middle
S.rod("cast", (0, NOSE - .06, LOW + .115), (0, NOSE - .110, LOW + .115), .056, .010, 8); S.rod("iron", (0, NOSE - .09, LOW + .115), (0, NOSE - .140, LOW + .115), .032, .010)
# axle
S.box("oak", (-AXLE, AXLE), (WHEEL_Y - .10, WHEEL_Y + .10), (R - .095, R + .095), (1, 0, 0), .018, .014)
S.box("cast", (-BEAM - .06, BEAM + .06), (WHEEL_Y - .125, WHEEL_Y + .125), (R - .12, LOW + .10), (1, 0, 0), .014, .008)
for s in (-1, 1):
    S.rod("iron", (s * (AXLE - .03), WHEEL_Y, R), (s * WHEEL_OUT, WHEEL_Y, R), .062, .008); S.rod("cast", (s * (AXLE - .05), WHEEL_Y, R), (s * (WHEEL_IN - .012), WHEEL_Y, R), .143, .012)
    nails([(s * (BEAM + .06), WHEEL_Y + a, z) for a in (-.075, .075) for z in (R + .07, LOW + .05)], (s, 0, 0), .018)
# tail: cheeks that carry the winch, foot on the ground
for s in (-1, 1):
    plate("cast", sorted((s * CHEEK, s * (CHEEK + .045))), CHEEKS, bevel=.010); y, z = WINCH
    S.rod("iron", (s * (CHEEK - .01), y, z), (s * (CHEEK + .060), y, z), .085, .010)
    nails([(s * (CHEEK + .045), a, b) for a, b in ((1.13, .84), (1.13, .62), (1.40, .60), (1.62, .60), (1.62, .86))], (s, 0, 0), .020)
    plate("cast", sorted((s * .075, s * .118)), LEG, (0, 0, 1), .008); nails([(s * .118, 1.60, .42), (s * .118, 1.62, .16)], (s, 0, 0), .018)
S.box("cast", (-.095, .095), (1.50, 1.56), (.02, .56), (0, 0, 1), .008, .006)
S.box("cast", (-.20, .20), (1.40, 1.80), (0, .035), (1, 0, 0), .008, .006); nails([(x, y, .035) for x in (-.155, .155) for y in (1.445, 1.755)], (0, 0, 1), .020)
S.box("cast", (-CHEEK, CHEEK), (1.60, 1.70), (TOP + .02, TOP + .15), (1, 0, 0), .012, .006); S.box("cast", (-BEAM - .016, BEAM + .016), (TAIL - .05, TAIL + .016), (LOW - .012, TOP + .02), (1, 0, 0), .010, .005); nails([(x, TAIL + .016, z) for x in (-.13, .13) for z in (LOW + .06, TOP - .05)], (0, 1, 0), .018); S.rod("iron", (-CHEEK, 1.12, TOP + .06), (CHEEK, 1.12, TOP + .06), .030, .006)

# ---------------------------------------------------------------- winch
S.group("winch"); y, z = WINCH                                                                    # drum with two gear wheels: the roller of the Ore Mine (art/concepts/common/ore-mine/character.py, hoist) at .66; crank of the Ballista
S.rod("iron", (-GEAR_X - .122, y, z), (CRANK_X + .02, y, z), .042, .008); S.rod("oak", (-CHEEK + .012, y, z), (CHEEK - .012, y, z), .100, .008)
S.winding("rope", (-CHEEK + .04, y, z), (CHEEK - .04, y, z), .100, .017, 8)
for s in (-1, 1):
    plate("cast", sorted((s * GEAR_X, s * (GEAR_X + .062))), [(y + a, z + b) for a, b in gear(TEETH, GEAR_R)], bevel=.007)
    S.rod("iron", (s * (GEAR_X - .012), y, z), (s * (GEAR_X + .100), y, z), .080, .012)
    for k in range(5): a = 2 * math.pi * k / 5 + .3; S.stud("worn", (s * (GEAR_X + .062), y + .145 * math.cos(a), z + .145 * math.sin(a)), (s, 0, 0), .022, .7)
S.rod("iron", (CRANK_X - .052, y, z), (CRANK_X + .052, y, z), .062, .010); a, b = V((CRANK_X, y, z)), V((CRANK_X, y + .10, z - .30))
S.tube("iron", [a, a.lerp(b, .5), b], [.036, .030, .034], 20); S.rod("iron", b - V((.050, 0, 0)), b + V((.052, 0, 0)), .048, .010)
S.rod("iron", b + V((.03, 0, 0)), b + V((.27, 0, 0)), .036, .010); S.rod("cast", b + V((.25, 0, 0)), b + V((.285, 0, 0)), .046, .010)

# ---------------------------------------------------------------- wheel: narrower than the drum of the Ballista, tread of iron, wood, iron
keep = dict(S.M); muddy, S.Nodes.low = S.Nodes.low, lambda n, top: 0                                                # a wheel turns: no mud on one side of it only
S.M.update(tyre=S.iron("tyre", (.019, .019, .020, 1), (.060, .059, .060, 1), .22), cast=S.iron("tread", (.024, .021, .020, 1), (.075, .064, .058, 1), .45), oak=S.wood("spoke", (.032, .018, .010, 1), (.150, .086, .046, 1), (.27, .17, .10, 1), mud=0),
           iron=S.iron("hub", (.055, .056, .06, 1), (.16, .16, .163, 1), .5), worn=S.iron("rivet", (.13, .13, .13, 1), (.30, .295, .285, 1), .25)); S.Nodes.low = muddy
S.group("wheel"); w, o = WHEEL_IN, WHEEL_OUT; at = lambda x: V((x, WHEEL_Y, R)); side = V((1, 0, 0))
third = (o - w) / 3
for a, b, m, r in ((w, w + third - .004, "cast", R), (w + third + .004, o - third - .004, "oak", R - .010), (o - third + .004, o, "cast", R)):
    S.lathe(m, at(0), side, [(a, r - .11), (a, r - .010), (a + .010, r), (b - .010, r), (b, r - .010), (b, r - .11)], 112, open_=True)
S.rod("tar", at(w + .050), at(o - .075), R - .025, .004)
random.seed(9)
for face, k in [(f, k) for f in (o - .030, w + .070) for k in range(PLANKS)]:                         # the disc: planks from hub to tyre, on both faces
    a, b = (2 * math.pi * (k + e) / PLANKS for e in (.018, .982)); r0, r1 = .10, R - .060; x = face + random.uniform(-.006, .006)
    ring = [(r0, a), (r1, a), (r1 + .008, (a + b) / 2), (r1, b), (r0, b)]; v = [(q, WHEEL_Y + r * math.cos(t), R + r * math.sin(t)) for q in (x - .05, x) for r, t in ring]; n = 5; m = (a + b) / 2
    S.finish(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], "oak", (0, math.cos(m), math.sin(m)), bevel=.006, uneven=.006)
for x, d in ((o, 1), (w, -1)):
    S.lathe("tyre", at(x), side * d, [(-.03, R - .075), (.006, R - .075), (.012, R - .068), (.012, R - .012), (.004, R - .004), (-.03, R - .004)], 112, open_=True)
nails([(o + .010, WHEEL_Y + (R - .040) * math.sin(a), R + (R - .040) * math.cos(a)) for a in [2 * math.pi * k / 16 for k in range(16)]], (1, 0, 0), .017, .8)
for k in range(20):                                                                               # nails round both iron bands of the tread, each pointing out of the wheel
    a = 2 * math.pi * (k + .5) / 20; out_ = V((0, math.sin(a), math.cos(a))); nails([at(x) + out_ * (R - .001) for x in (w + third * .5, o - third * .5)], out_, .017, .42)
S.lathe("cast", at(o - .02), side, [(0, .172), (.030, .172), (.040, .160), (.040, .118), (0, .110)], 72, open_=True); S.rod("oak", at(o - .03), at(o + .035), .125, .012)
S.rod("iron", at(o - .03), at(o + .110), .072, .014); S.rod("oak", at(o + .100), at(o + .116), .050, .004)
S.rod("cast", at(w - .012), at(w + .03), .150, .010)

# ---------------------------------------------------------------- bow
S.M.update(keep); S.group("bow"); limb = spline(LIMB, 12)
half = [V(p[:3]) for p in limb]; thick = [p[3] for p in limb]; mirror = lambda p: V((-p.x, p.y, p.z))
S.box("oak", (-.235, .235), (BOW_Y - GRIP, BOW_Y + GRIP), (BOW_Z - GRIP, BOW_Z + GRIP), (1, 0, 0), .014, 0)                       # square grip in the clamp
for m in (lambda p: p, mirror):
    pts = [m(p) for p in half]; k0 = next(i for i, p in enumerate(half) if p.x > .19); S.tube("horn", pts[k0:], thick[k0:], 40)                                  # each horn starts inside the grip
    bound = [i for i, p in enumerate(half) if BOUND[0] <= p.x <= BOUND[1]]
    wound("rope", [pts[i] for i in bound], [thick[i] for i in bound], .021)
    d = (pts[-1] - pts[-3]).normalized(); q = pts[-1]
    S.lathe("ivory", m(KNOB), d, [(BALL * -math.cos(f), max(.001, BALL * math.sin(f))) for f in [math.pi * k / 24 for k in range(25)]], 48)
    for k, r in ((-.030, .022), (.002, .016)): S.lathe("horn", q + d * k, d, [(-r, .05)] + [(-r * math.cos(f), .062 + r * math.sin(f)) for f in [math.pi * j / 8 for j in range(9)]] + [(r, .05)], 40, open_=True)
    a, b = m(TIP), m(RING); S.rope("rope", [a.lerp(b, k / 40) for k in range(41)], STRING)
    t = (b - a).normalized()
    for c in (a, b): S.winding("rope", c + t * (.01 if c is a else -.09), c + t * (.09 if c is a else -.01), STRING + .002, .011, 4)

# ---------------------------------------------------------------- seat
S.group("seat")
grid = [[V(p) for p in r] for r in seat_shell(24, 5)]; N, PANELS = len(grid), 4                     # padded panels with a seam between them
def inward(i, j):
    a, b = grid[min(i + 1, N - 1)][j] - grid[max(i - 1, 0)][j], grid[i][min(j + 1, 8)] - grid[i][max(j - 1, 0)]; return b.cross(a).normalized()
face = 1 if inward(N // 4, 4).z > 0 else -1; pad = lambda i: .020 * abs(math.sin(math.pi * PANELS * i / (N - 1))) ** .55
soft = [[grid[i][j] + inward(i, j) * face * (pad(i) - .008) * (1 if 1 < j < 7 else .35) for j in range(9)] for i in range(N)]; sheet("seat", soft, .035)
for k in range(1, PANELS):                                                                        # stitches over the seams
    i = round(k * (N - 1) / PANELS); row = [V(p) for p in spline([tuple(grid[i][j] + inward(i, j) * face * .013) for j in range(1, 8)], 5)]; way = (grid[i + 1][4] - grid[i - 1][4]).normalized()
    for q in row[1:-1]: S.tube("hide", [q - way * .015, q + inward(i, 4) * face * .004, q + way * .015], .0045, 6)
rim = [V(p) for p in seat_rim(12, 5)]; k = len(rim) - 5; rim = rim[k:-1] + rim[:k]                  # rolled edge, a loop from the middle of the front lip
for _ in range(3): rim = [(rim[i - 1] + p * 2 + rim[(i + 1) % len(rim)]) / 4 for i, p in enumerate(rim)]
rim = rim + rim[:3]                                                                               # it runs on over its own start, so no joint shows
S.tube("seat", rim, [.026] * (len(rim) - 3) + [.025, .021, .012], 16, caps=False)
S.box("cast", (-GROOVE + .012, GROOVE - .012), (SEAT_Y - .24, SEAT_Y + .24), (FLOOR + .006, SEAT_Z - .02), (0, 1, 0), .010, .006)       # runner in the groove
S.box("oak", (-.215, .215), (SEAT_Y - .22, SEAT_Y + .24), (TOP + RAIL + .004, SEAT_Z + .004), (0, 1, 0), .010, .008)
random.seed(3)
cl = [[V(p) for p in r] for r in cloth_sheet(29, 9)]; cl = [[V(q) for q in c] for c in zip(*[spline([tuple(r[j]) for r in cl], 5) for j in range(29)])]; n = len(cl)
hang = lambda i: max(0, i - 20) / (n - 21)
for i, r in enumerate(cl):                                                                        # worn edges: sides that wander, a torn end
    for j, p in enumerate(r):
        e = 1 if j in (0, 28) else .5 if j in (1, 27) else 0; p.x += e * .012 * noise.noise(V((j, p.z * 14, 3))); p.y += .006 * noise.noise(p * 9) * hang(i)
        if i == n - 1: p.z -= .020 * abs(noise.noise(V((j * .9, 1, 7)))) + (.016 if j % 5 == 2 else 0)
sheet("cloth", cl, .010)
off = lambda p, d: p + V((0, .94, -.12)) * d
for j0, j1 in ((0, 3), (25, 28)): sheet("hide", [[off(p, .008) for p in r[j0:j1 + 1]] for r in cl[14:]], .007)       # leather hem down both sides and along the end
sheet("hide", [[off(p, .0085) for p in r] for r in cl[-6:-2]], .007)
S.tube("hide", [off(r[14], .006) for r in cl[12:-1]], .006, 8)
for i in range(16, n - 5, 2): S.tube("rope", [off(cl[i][13], .006), off(cl[i][14] + V((0, 0, .004)), .013), off(cl[i][15], .006)], .0035, 6)            # stitched seam in the middle
for j in (1, 27): nails([off(cl[i][j].lerp(cl[i][j + (1 if j == 1 else -1)], .6), .011) for i in range(17, n - 2, 3)], (0, 1, -.1), .011, .7)
nails([off(cl[-4][j], .011) for j in range(5, 26, 4)], (0, 1, -.1), .011, .7)
S.tube("tar", [V((-.30, BACK_TOP[0] + .012, BACK_TOP[1] + .020)), V((.30, BACK_TOP[0] + .012, BACK_TOP[1] + .020))], .026, 16)                    # bar the cloth hangs over
for s in (-1, 1):
    p = V((s * RING.x, RING.y, RING.z)); S.lathe("iron", p - V((s * .012, 0, 0)), (0, 0, 1), [(-.012, .026), (-.012, .046), (.012, .046), (.012, .026)], 32, open_=True)
    S.rod("iron", p - V((s * .10, 0, 0)), p - V((s * .03, 0, 0)), .020, .006)
    for i in (14, 22, 31, 40):                                                                     # nails on the side wall, seated on its surface
        c = grid[i][1 if s < 0 else 7]; d = inward(i, 1 if s < 0 else 7) * -face; nails([c + d * .020], d, .017)
a, b = V((0, SEAT_Y + .27, TOW_Z)), V((0, WINCH[0] - .07, WINCH[1] - .085))                                                            # tow rope from the winch, with its hook
S.rope("rope", [a.lerp(b, k / 20) + V((0, 0, -.015 * math.sin(math.pi * k / 20))) for k in range(21)], .020)
S.rod("iron", a - V((0, .06, 0)), a + V((0, .05, 0)), .032, .008); S.winding("rope", a + V((0, .04, 0)), a + V((0, .11, 0)), .024, .012, 3)

# turned pieces and bars: every face looks out, or the bake would get its normals inside out
import bmesh
for o_ in scene.objects:
    if o_.type == "MESH" and not any(m.type == "SOLIDIFY" for m in o_.modifiers): bm = bmesh.new(); bm.from_mesh(o_.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o_.data); bm.free()
# ends of round bars: the photo lies flat on them
for o_ in scene.objects:
    if o_.type == "MESH":
        me = o_.data; layer = me.uv_layers[0].data
        for p in me.polygons:
            if len(p.vertices) > 8:
                u = p.normal.orthogonal().normalized(); v = p.normal.cross(u)
                for i in p.loop_indices: c = me.vertices[me.loops[i].vertex_index].co; layer[i].uv = (c.dot(u), c.dot(v))

# ---------------------------------------------------------------- picture
for o_ in [o_ for o_ in scene.objects if o_.type == "MESH" and o_["group"] == "wheel"]:                 # the right wheel: the left one turned half round, never mirrored
    c = o_.copy(); scene.collection.objects.link(c); c["group"] = "wheel_r"; c.matrix_world = Matrix.Translation((0, 2 * WHEEL_Y, 0)) @ Matrix.Rotation(math.pi, 4, "Z") @ o_.matrix_world
world = bpy.data.worlds.new("w"); scene.world = world; world.use_nodes = True; bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.80, .81, .83, 1); bg.inputs[1].default_value = .75
TURNS = {"front": (0, 0), "left": (0, 90), "back": (0, 180), "right": (0, 270), "corner": (38, 38), "rear": (38, 218), "top": (90, 90)}
lights = []
for angle, high, size, power in ((-.75, .85, 5, 420), (.8, .6, 6, 260), (.1, 1.3, 7, 240)):
    l = bpy.data.lights.new("soft", "AREA"); l.size, l.energy = size, power; q = bpy.data.objects.new("soft", l); scene.collection.objects.link(q); lights.append((q, angle, high))
cam = bpy.data.cameras.new("cam"); cam.type = "ORTHO"; eye = bpy.data.objects.new("cam", cam); scene.collection.objects.link(eye); scene.camera = eye
SHOW = {"all": None, "body": {"body", "winch", "bow", "seat", "wheel", "wheel_r"}, "frame": {"body"}}


def aim(part, view):
    want = SHOW.get(part, {part}); shown = [o for o in scene.objects if o.type == "MESH" and (want is None or o["group"] in want)]
    for o in scene.objects:
        if o.type == "MESH": o.hide_render = o not in shown
    deps = bpy.context.evaluated_depsgraph_get(); pts = [o.matrix_world @ V(c) for o in shown for c in o.evaluated_get(deps).bound_box]
    lo, hi = (V([f(p[i] for p in pts) for i in range(3)]) for f in (min, max)); mid = (lo + hi) / 2; wide = max(hi - lo) / .88
    pitch, turn = (math.radians(a) for a in TURNS[view])
    def place(o, a, h, d):
        a += turn; spot = V((math.sin(a) * math.cos(h), -math.cos(a) * math.cos(h), math.sin(h))); up = V((-1, 0, 0)) if view == "top" and o is eye else None
        o.location = mid + spot * d; o.rotation_euler = (-spot).to_track_quat("-Z", "Y").to_euler()
    for q, a, h in lights: place(q, a, h, 6)
    place(eye, 0, pitch, 20); cam.ortho_scale = wide * (1.02 if view in ("corner", "rear") else 1)


scene.render.engine = "CYCLES"; prefs = bpy.context.preferences.addons["cycles"].preferences
for kind in ("HIP", "OPTIX", "CUDA"):
    try:
        prefs.compute_device_type = kind; prefs.get_devices()
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices: d.use = d.type == kind
            scene.cycles.device = "GPU"; break
    except TypeError: continue
print("DEVICE", scene.cycles.device); scene.cycles.samples = SAMPLES; scene.cycles.use_denoising = True; scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = PIXELS; scene.view_settings.view_transform = "Standard"
for picture in VIEW.split(","):
    part, view = picture.split(":"); aim(part, view); scene.render.filepath = f"{OUT}/{part}-{view}.png"; bpy.ops.render.render(write_still=True)
