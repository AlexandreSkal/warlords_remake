"""Level 3 of the Ore Mine as a Blender solid (T385), out of the very code of level 1.

    blender -b --factory-startup -t 10 -P build_level.py -- <3|2> <views> <out_dir> [scale 0..1] [dwarf.glb or -] [stage] [samples]

views as in character.py: front, high, back, game, and side-front, side-left, side-back, side-right.
WBC2 draws pyramid, hoist, vat, tunnel, track and tubes the same at every level, so they run from
character.py itself; only what a larger level adds is written here. Numbers in brackets are the
parts of "Level 3" in wbc2-details.md. Coordinates as in character.py: front -Y, before K.
stage, as in character.py: 1 the ruin, 2 half restored, 3 finished; stages_level.py takes the mine apart (T390).
Level 2 is only a draft, to check that level 3 is told apart from it; it has no slot in the Hub yet.
"""
import sys
from pathlib import Path

at = sys.argv.index("--") + 1
LEVEL = int(sys.argv.pop(at))
SOURCE = (Path(__file__).resolve().parent / "character.py").read_text()


def run(start, end, swap=()):
    """Run character.py from `start` up to `end`, some of its text replaced."""
    text = SOURCE[SOURCE.index(start):]
    text = text[:text.index(end)] if end else text
    for old, new in swap:
        assert old in text, old
        text = text.replace(old, new)
    exec(compile(text, "character.py", "exec"), globals())


# carts: (x, y, degrees the tongue turns from the front to the right, on the rails)
S = {2: dict(hood=2.75, mouth=.86, carts=[(-3.1, -4.8, -38, False), (2.65, -5.55, 33, False)], bench=False),
     3: dict(hood=4.35, mouth=.64, carts=[(-3.1, -4.8, -38, False), (0, -4.95, 0, True), (2.65, -5.55, 33, False)], bench=True)}[LEVEL]

run("import math", "pyramid(), cap()", [
    ("(-7.6, -.8), (-6.6, -4.4), (-2.4, -6.6), (1.4, -5.9), (4.6, -4.6), (6.8, -2.2), (8.4, 1.2), (-6.0, 2.6)",
     "(-8.0, -1.0), (-6.9, -4.9), (-2.6, -7.7), (.7, -7.5), (5.4, -5.6), (7.3, -2.4), (8.8, 1.4), (-6.4, 2.6)"),
    ("def crucible():", "def crucible(x0=2.55, rocks=True):"),
    ("    x0, y0 = 2.55, 5.55\n", "    y0 = 5.55\n"),
    ('    group("rocks")\n', '    if not rocks:\n        return\n    group("rocks")\n'),
    ("(s * 1.95, -3.55, 0)", "(2.42 + s * .42, -3.50 - s * .04, 0)"),  # both kegs right of the tunnel
    ('    group("cart")\n    c, low, high = -4.35, .62, 1.27\n', '\n\ndef wagon():\n    group("cart")\n    c, low, high = -4.35, .62, 1.27\n'),
])


def fire():
    """Flames: yellow at the foot, red and torn at the tip; `edge` runs from foot to tip."""
    g = Graph("fire")
    t = g.edge
    c = g.mix(g.step(t, .10, .55), (1.0, .62, .16), (1.0, .27, .025))
    c = g.mix(g.step(t, .55, 1.0), c, (.75, .07, .008))
    light, clear, both, face = (g.new(k) for k in ("ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeLayerWeight"))
    g.put(light.inputs["Color"], c)
    light.inputs["Strength"].default_value = 1.9
    solid = g.mul(g.step(face.outputs["Facing"], .92, .45), g.step(g.add(t, g.mul(g.noise(5, 4), .7)), 1.35, .85))
    g.put(both.inputs[0], solid)
    g.links.new(clear.outputs[0], both.inputs[1])
    g.links.new(light.outputs[0], both.inputs[2])
    g.links.new(both.outputs[0], next(n for n in g.nodes if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
    return g.mat


M["fire"] = fire()
M["hood"] = metal("hood", (.330, .322, .290), (.580, .565, .505), .62)
M["bench"] = wood("bench", (.040, .031, .023), (.100, .078, .056))
M["leg"] = wood("leg", (.105, .060, .026), (.240, .140, .060))


def flames(name, x, y, z, wide, high, count):
    """A bed of embers and some licking tongues of fire, the middle one the highest."""
    group(name)
    for i in range(count):
        a, d = i * 2.4, wide * .62 * math.sqrt(i / count)
        h = high * (1 - .55 * i / count) * rnd.uniform(.85, 1.1)
        r, seed, seg, rows = wide * rnd.uniform(.42, .56), rnd.uniform(0, 50), 20, 18
        verts, edge = [], []
        for j in range(rows + 1):
            t = j / rows
            rr = r * (math.sin(math.pi * min(1, .28 + .72 * t)) ** .9) * (1 - .35 * t)
            sway = Vector((noise.noise((t * 2.2, seed, 0)), noise.noise((t * 2.2, seed, 9)), 0)) * .5 * t * wide
            for k in range(seg):
                q = math.tau * k / seg
                f = 1 + .35 * noise.noise((math.cos(q) * 1.2, math.sin(q) * 1.2, t * 3 + seed))
                verts.append((x + d * math.cos(a) + sway.x + rr * f * math.cos(q), y + d * math.sin(a) + sway.y + rr * f * math.sin(q), z + h * t))
                edge.append(t)
        faces = [(j * seg + k, j * seg + (k + 1) % seg, (j + 1) * seg + (k + 1) % seg, (j + 1) * seg + k) for j in range(rows) for k in range(seg)]
        link("fire", verts, faces, "fire", edge=edge)


def chimney():
    """[1] The grey cap of level 1 opened: a thick stone frame round a square hole, fire in it."""
    hx, hy = .74, .47
    out = lambda z: [v + .06 for v in half(CAP + z)]
    tall = TOP - CAP
    for s in (-1, 1):
        for name, i in (("a", 0), ("b", 1)):  # front and back: two slabs each
            size = (out(0)[0] - .01, out(0)[1] - hy, tall + rnd.uniform(-.02, .02))
            group(f"cap-{'fb'[s > 0]}{name}")
            block(size, lambda x, y, z: (out(z)[0] * ((i - 1) + .008 + .984 * x / size[0]), s * (hy + (out(z)[1] - hy) * y / size[1]), CAP + z), "cap", r=.05, rough=.020, step=.10)
        size = (out(0)[0] - hx, 2 * hy - .02, tall + rnd.uniform(-.02, .02))
        group(f"cap-{'lr'[s > 0]}")
        block(size, lambda x, y, z: (s * (hx + (out(z)[0] - hx) * x / size[0]), -hy + .01 + y, CAP + z), "cap", r=.05, rough=.020, step=.10)
    group("chimney-embers")
    v = [(-hx - .1, -hy - .1, CAP + .10), (hx + .1, -hy - .1, CAP + .10), (hx + .1, hy + .1, CAP + .10), (-hx - .1, hy + .1, CAP + .10)]
    link("molten", v, [(0, 1, 2, 3)], "molten")
    flames("chimney-fire", 0, 0, CAP + .08, .46, 1.35, 6)


def hood(x0, side):
    """[2] A tall iron hood on eight short props over the crucible; the fire shows below and above it."""
    y0, low, high, r0, r1, t = 5.55, 1.62, S["hood"], 1.06, S["mouth"], .055
    r = lambda z: r0 + (r1 - r0) * (z - low) / (high - low)
    group(f"hood-{side}")
    n = 10
    line = [(r(low + (high - low) * i / n), low + (high - low) * i / n) for i in range(n + 1)]
    lathe("hood", [(r0 - t, low), *line, (r1 - t, high), *((a - t, z) for a, z in reversed(line[:-1]))], (x0, y0, 0), seg=96, wobble=.018)
    for z, w, thick in ((low, .13, .035), (high - .11, .11, .03)):  # bands at the foot and the mouth
        lathe("iron", [(r(z), z), (r(z) + thick, z), (r(z + w) + thick, z + w), (r(z + w), z + w)], (x0, y0, 0), seg=96)
    for i in range(14):
        a = math.tau * i / 14
        d = Vector((math.cos(a), math.sin(a), 0))
        c = Vector((x0, y0, low + .065)) + d * (r(low) + .02)
        lathe("dark", [(.045, 0), (.04, .025), (.02, .04), (0, .042)], c, d, 10)
    for i in range(8):
        a = math.tau * (i + .5) / 8
        d = Vector((math.cos(a), math.sin(a), 0))
        group(f"prop-{side}{i}")
        rod("iron", Vector((x0, y0, 1.12)) + d * .88, Vector((x0, y0, low + .25)) + d * .93, .052, 14)
    flames(f"hood-fire-{side}", x0, y0, high - .85, r1 * .72, 1.45, 5)
    flames(f"tub-fire-{side}", x0, y0, 1.06, .55, .75, 5)


def bench():
    """[3] The casting bench: a long top of dark grooved boards between two rails on four posts."""
    d = Vector((1, -1, 0)).normalized()  # away from the right crucible, as in WBC2
    side = Vector((1, 1, 0)).normalized()
    start = Vector((2.55, 5.55, 0)) + d * 2.05
    long, wide, top = 2.45, 1.30, 1.18
    put = lambda u, v, z: start + d * u + side * v + Vector((0, 0, z))
    group("bench-top")
    for i in range(5):
        v = -wide / 2 + wide * (i + .5) / 5
        beam("bench", put(.02, v, top - .05), put(long - .02, v, top - .05), wide / 5 - .012, .12, side, r=.02, rough=.008)
    for s in (-1, 1):
        group(f"bench-rail{s}")
        beam("leg", put(-.12, s * (wide / 2 + .07), top + .02), put(long + .12, s * (wide / 2 + .07), top + .02), .13, .24, side, r=.02, rough=.008)
        for u in (.16, long - .16):
            group(f"bench-leg{s}{u:.0f}")
            beam("leg", put(u, s * (wide / 2 + .19), 0), put(u, s * (wide / 2 + .19), top + .24), .16, .18, side, r=.02, rough=.008)
    for u in (.16, long - .16):
        group(f"bench-cross{u:.0f}")
        beam("leg", put(u, -wide / 2 - .15, .42), put(u, wide / 2 + .15, .42), .13, .15, d, r=.02, rough=.008)
        beam("leg", put(u, -wide / 2 - .15, top - .20), put(u, wide / 2 + .15, top - .20), .13, .15, d, r=.02, rough=.008)


def carts():
    """[4] The cart of level 1 with a tongue, in a fan before the tunnel."""
    for i, (x, y, turn, rails) in enumerate(S["carts"]):
        old = set(scene.objects)
        wagon()
        group("tongue")
        beam("wood", (0, -5.35, .66), (0, -6.45, .50), .15, .14, r=.02, rough=.006)
        rod("dark", (-.27, -6.42, .50), (.27, -6.42, .50), .075, 16)
        rod("dark", (0, -5.62, .52), (0, -5.62, .74), .10, 14)
        m = Matrix.Translation((x, y, 0 if rails else -.30)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Translation((0, 4.35, 0))
        for o in set(scene.objects) - old:
            o["group"] += f"-{i + 1}"
            o.matrix_basis = m @ o.matrix_basis


pyramid(), chimney(), gate(), stacks(), hoist(), crucible(), crucible(-2.55, False), cart(), carts()
hood(2.55, "r"), hood(-2.55, "l")
group("rocks")
for x, y, r in ((-3.35, 4.25, .25), (-3.8, 4.7, .22), (-4.05, 5.3, .26), (-3.95, 6.0, .22), (-3.6, 6.6, .27)):
    lump("rock", (x, y, r * .62), r)
if S["bench"]:
    bench()
group("all")
if STAGE < 3:
    assert LEVEL == 3, "level 2 has no stages yet"
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import stages_level
    stages_level.take_apart(STAGE, SimpleNamespace(**globals()))

# Same pixels per metre and ground line as level 1, on a larger picture. The camera of `game` is that of level 1.
run("mine = [o for o", None, [
    ("(d - 5.2) / 3.2", "(d - 6.4) / 3.2"),
    ("cam.ortho_scale = 12.2", "cam.ortho_scale = 14.4"),
    ("(0, .1, 4.6), 40, (2048, 2048)", "(0, 0, 5.7), 40, (2418, 2418)"),
    ("cam.ortho_scale = 11.0 if STAGE == 3 else 15.0", "cam.ortho_scale = 15.0"),
    ("(.6, .6, 2.3) if STAGE == 3 else (0, 0, 1.7)", "(.3, .3, 2.1)"),
    ("(1350, 1140)", "(1841, 1555)"),
])
