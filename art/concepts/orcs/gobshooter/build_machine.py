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
S.materials(TEX, (.028, .115, .39, 1))


def horn(name):
    """Pale horn: long dark streaks, brown toward the tips."""
    n = S.Nodes(name); uv = n.add("ShaderNodeMapping", {"Vector": n.add("ShaderNodeUVMap"), "Scale": (1.6, 9, 1)})
    long = n.add("ShaderNodeTexNoise", {"Vector": uv, "Scale": 2.2, "Detail": 6}); broad = n.noise(3.2, 4)
    c = n.mix(n.ramp(long, .30, .66), (.22, .13, .058, 1), (.58, .42, .225, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(broad, .50, .64), .82), c, (.085, .048, .026, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.06), .3, .9), .7), c, (.06, .035, .018, 1))
    return n.finish(c, .55, 0, long, .35, .01)


def ivory(name):
    n = S.Nodes(name); fine = n.noise(9, 7)
    c = n.mix(n.ramp(n.noise(3, 4), .3, .7), (.36, .25, .125, 1), (.58, .43, .25, 1))
    c = n.mix(n.math("MULTIPLY", n.ramp(fine, .57, .66), .8), c, (.13, .08, .04, 1))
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
    c = n.mix(n.math("MULTIPLY", n.ramp(n.crease(.05), .4, .95), .6), c, (.008, .015, .04, 1))
    return n.finish(c, .9, 0, n.math("ADD", fine, broad), .6, .012)


S.M.update(horn=horn("horn"), ivory=ivory("ivory"), seat=leather("seat", (.115, .032, .012, 1), (.36, .115, .032, 1), (.56, .25, .10, 1)),
           hide=leather("hide", (.10, .035, .014, 1), (.23, .085, .034, 1), (.36, .17, .08, 1)), cloth=cloth("cloth", (.030, .100, .30, 1)))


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
    for y in LOZENGES:                                                                            # lozenge plates on both sides
        w, h = .185, .150; c = (TOP + LOW) / 2 - .035
        plate("cast", sorted((s * (BEAM - .01), s * (BEAM + .022))), [(y - w, c + .008), (y - .035, c + h), (y + .035, c + h - .006), (y + w, c), (y + .03, c - h), (y - .03, c - h + .008)], bevel=.008)
        nails([(s * (BEAM + .022), y + a, c + b) for a, b in ((-.125, 0), (.125, 0), (0, .098), (0, -.098))], (s, 0, 0), .021)
S.box("tar", (-GROOVE, GROOVE), (NOSE + .02, TAIL), (LOW + .01, FLOOR), (0, 1, 0), .004, .010)                    # floor of the groove
# nose: block and clamp that hold the bow
S.box("cast", (-BEAM - .035, BEAM + .035), (NOSE - .035, NOSE + .20), (LOW - .035, TOP - .02), (1, 0, 0), .016, .010)
S.box("cast", (-BEAM - .05, BEAM + .05), (NOSE - .06, NOSE + .015), (LOW + .03, LOW + .12), (1, 0, 0), .012, .006)
for s in (-1, 1):
    S.box("iron", sorted((s * .115, s * .190)), (NOSE - .065, NOSE - .025), (LOW - .06, BOW_Z + .03), (0, 0, 1), .010, .005)          # straps up the front and over the bow
    S.box("iron", sorted((s * .112, s * .193)), (NOSE - .065, BOW_Y + .125), (BOW_Z + .090, BOW_Z + .122), (0, 1, 0), .010, .005)
    S.box("iron", sorted((s * .115, s * .190)), (NOSE - .065, NOSE - .028), (BOW_Z, BOW_Z + .115), (0, 0, 1), .008, .004)
    S.box("iron", sorted((s * .115, s * .190)), (BOW_Y + .092, BOW_Y + .125), (TOP, BOW_Z + .115), (0, 0, 1), .008, .004)
    nails([(s * .152, NOSE - .066, z) for z in (LOW + .02, LOW + .17, TOP - .06, BOW_Z + .06)], (0, -1, 0), .020)
    nails([(s * .152, y, BOW_Z + .122) for y in (BOW_Y - .055, BOW_Y + .055)], (0, 0, 1), .018)
S.rod("iron", (-.10, NOSE - .10, TOP - .10), (.10, NOSE - .10, TOP - .10), .042, .010); S.stud("cast", (0, NOSE - .085, TOP - .24), (0, -1, 0), .062, .8)
S.rod("cast", (0, NOSE - .02, TOP - .10), (0, NOSE - .11, TOP - .10), .055, .010)
# axle
S.box("oak", (-AXLE, AXLE), (WHEEL_Y - .10, WHEEL_Y + .10), (R - .095, R + .095), (1, 0, 0), .018, .014)
S.box("cast", (-BEAM - .06, BEAM + .06), (WHEEL_Y - .125, WHEEL_Y + .125), (R - .12, LOW + .10), (1, 0, 0), .014, .008)
for s in (-1, 1):
    S.rod("iron", (s * (AXLE - .03), WHEEL_Y, R), (s * WHEEL_OUT, WHEEL_Y, R), .062, .008); S.rod("cast", (s * (AXLE - .05), WHEEL_Y, R), (s * (WHEEL_IN - .012), WHEEL_Y, R), .115, .012)
    nails([(s * (BEAM + .06), WHEEL_Y + a, z) for a in (-.075, .075) for z in (R + .07, LOW + .05)], (s, 0, 0), .018)
# tail: cheeks that carry the winch, foot on the ground
for s in (-1, 1):
    plate("cast", sorted((s * CHEEK, s * (CHEEK + .045))), CHEEKS, bevel=.010); y, z = WINCH
    S.rod("iron", (s * (CHEEK - .01), y, z), (s * (CHEEK + .060), y, z), .085, .010)
    nails([(s * (CHEEK + .045), a, b) for a, b in ((1.13, .84), (1.13, .62), (1.40, .60), (1.62, .60), (1.62, .86))], (s, 0, 0), .020)
    plate("cast", sorted((s * .075, s * .118)), LEG, (0, 0, 1), .008); nails([(s * .118, 1.60, .42), (s * .118, 1.62, .16)], (s, 0, 0), .018)
S.box("cast", (-.095, .095), (1.50, 1.56), (.02, .56), (0, 0, 1), .008, .006)
S.box("cast", (-.20, .20), (1.40, 1.80), (0, .035), (1, 0, 0), .008, .006); nails([(x, y, .035) for x in (-.155, .155) for y in (1.445, 1.755)], (0, 0, 1), .020)
S.box("cast", (-CHEEK, CHEEK), (1.60, 1.70), (TOP + .02, TOP + .30), (1, 0, 0), .012, .006); S.rod("iron", (-CHEEK, 1.12, TOP + .06), (CHEEK, 1.12, TOP + .06), .030, .006)

# ---------------------------------------------------------------- winch
S.group("winch"); y, z = WINCH                                                                    # drum with two gear wheels: the roller of the Ore Mine (art/concepts/common/ore-mine/character.py, hoist) at .66; crank of the Ballista
S.rod("iron", (-GEAR_X - .10, y, z), (CRANK_X + .02, y, z), .042, .008); S.rod("oak", (-CHEEK + .012, y, z), (CHEEK - .012, y, z), .100, .008)
S.winding("rope", (-CHEEK + .04, y, z), (CHEEK - .04, y, z), .100, .017, 8)
for s in (-1, 1):
    plate("cast", sorted((s * GEAR_X, s * (GEAR_X + .062))), [(y + a, z + b) for a, b in gear(TEETH, GEAR_R)], bevel=.007)
    S.rod("iron", (s * (GEAR_X - .012), y, z), (s * (GEAR_X + .100), y, z), .080, .012)
    for k in range(5): a = 2 * math.pi * k / 5 + .3; S.stud("worn", (s * (GEAR_X + .062), y + .145 * math.cos(a), z + .145 * math.sin(a)), (s, 0, 0), .022, .7)
S.rod("iron", (CRANK_X - .045, y, z), (CRANK_X + .035, y, z), .060, .010); a, b = V((CRANK_X, y, z)), V((CRANK_X, y + .10, z - .30))
S.tube("iron", [a, a.lerp(b, .5), b], [.036, .030, .034], 20); S.rod("iron", b - V((.035, 0, 0)), b + V((.045, 0, 0)), .046, .010)
S.rod("iron", b + V((.03, 0, 0)), b + V((.27, 0, 0)), .036, .010); S.rod("cast", b + V((.25, 0, 0)), b + V((.285, 0, 0)), .046, .010)

# ---------------------------------------------------------------- wheel: narrower than the drum of the Ballista, tread of iron, wood, iron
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
    S.lathe("cast", at(x), side * d, [(-.03, R - .075), (.006, R - .075), (.012, R - .068), (.012, R - .012), (.004, R - .004), (-.03, R - .004)], 112, open_=True)
nails([(o + .010, WHEEL_Y + (R - .040) * math.sin(a), R + (R - .040) * math.cos(a)) for a in [2 * math.pi * k / 16 for k in range(16)]], (1, 0, 0), .017, .8)
nails([(x, WHEEL_Y + R * math.sin(a), R + R * math.cos(a)) for x in (w + third / 2, o - third / 2) for a in [2 * math.pi * (k + .5) / 16 for k in range(16)]], (0, 0, 1), .001)
S.lathe("cast", at(o - .02), side, [(0, .172), (.030, .172), (.040, .160), (.040, .118), (0, .110)], 72, open_=True); S.rod("oak", at(o - .03), at(o + .035), .125, .012)
S.rod("iron", at(o - .03), at(o + .110), .072, .014); S.rod("oak", at(o + .100), at(o + .116), .050, .004)
S.rod("cast", at(w - .012), at(w + .03), .150, .010)

# ---------------------------------------------------------------- bow
S.group("bow"); limb = spline(LIMB, 12)
half = [V(p[:3]) for p in limb]; thick = [p[3] for p in limb]; mirror = lambda p: V((-p.x, p.y, p.z))
S.box("oak", (-.235, .235), (BOW_Y - .088, BOW_Y + .088), (BOW_Z - .088, BOW_Z + .088), (1, 0, 0), .014, .010)                       # square grip in the clamp
S.tube("horn", [mirror(p) for p in half[:0:-1]] + half, thick[:0:-1] + thick, 40)
for m in (lambda p: p, mirror):
    pts = [m(p) for p in half]; bound = [i for i, p in enumerate(half) if BOUND[0] <= p.x <= BOUND[1]]
    wound("rope", [pts[i] for i in bound], [thick[i] for i in bound], .021)
    d = (pts[-1] - pts[-3]).normalized(); q = pts[-1]
    S.lathe("ivory", m(KNOB), d, [(BALL * -math.cos(f), max(.001, BALL * math.sin(f))) for f in [math.pi * k / 24 for k in range(25)]], 48)
    for k, r in ((-.030, .022), (.002, .016)): S.lathe("horn", q + d * k, d, [(-r, .05)] + [(-r * math.cos(f), .062 + r * math.sin(f)) for f in [math.pi * j / 8 for j in range(9)]] + [(r, .05)], 40, open_=True)
    a, b = m(TIP), m(RING); S.rope("rope", [a.lerp(b, k / 40) for k in range(41)], STRING)
    t = (b - a).normalized()
    for c in (a, b): S.winding("rope", c + t * (.01 if c is a else -.09), c + t * (.09 if c is a else -.01), STRING + .002, .011, 4)

# ---------------------------------------------------------------- seat
S.group("seat")
grid = seat_shell(5, 5); sheet("seat", grid, .035)
rim = [V(p) for p in seat_rim(5, 5)]; S.tube("seat", rim, .027, 14, caps=True)
S.box("cast", (-GROOVE + .012, GROOVE - .012), (SEAT_Y - .24, SEAT_Y + .24), (FLOOR + .006, SEAT_Z - .02), (0, 1, 0), .010, .006)       # runner in the groove
S.box("oak", (-.215, .215), (SEAT_Y - .22, SEAT_Y + .24), (TOP + RAIL + .004, SEAT_Z - .008), (0, 1, 0), .010, .008)
random.seed(3)
cl = cloth_sheet(7, 9); sheet("cloth", cl, .012)
for j in (0, 6): nails([V(cl[i][j]) + V((-.022 if j else .022, .004, 0)) for i in (4, 6, 7)], (0, 1, .1), .017, .7)
S.tube("tar", [V((-.30, BACK_TOP[0] + .012, BACK_TOP[1] + .020)), V((.30, BACK_TOP[0] + .012, BACK_TOP[1] + .020))], .026, 16)                    # bar the cloth hangs over
for s in (-1, 1):
    p = V((s * RING.x, RING.y, RING.z)); S.lathe("iron", p - V((s * .012, 0, 0)), (0, 0, 1), [(-.012, .026), (-.012, .046), (.012, .046), (.012, .026)], 32, open_=True)
    S.rod("iron", p - V((s * .10, 0, 0)), p - V((s * .03, 0, 0)), .020, .006)
    nails([(s * .288, SEAT_Y + a, SEAT_Z + b) for a, b in ((-.17, .075), (.02, .12), (.14, .21), (.23, .34))], (s, 0, 0), .017)
a, b = V((0, SEAT_Y + .27, TOW_Z)), V((0, WINCH[0] - .07, WINCH[1] - .085))                                                            # tow rope from the winch, with its hook
S.rope("rope", [a.lerp(b, k / 20) + V((0, 0, -.015 * math.sin(math.pi * k / 20))) for k in range(21)], .020)
S.rod("iron", a - V((0, .06, 0)), a + V((0, .05, 0)), .032, .008); S.winding("rope", a + V((0, .04, 0)), a + V((0, .11, 0)), .024, .012, 3)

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
