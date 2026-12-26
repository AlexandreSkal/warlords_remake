"""The Dwarf Eyrie, Original (WBC2), levels 1 to 3, as one Blender solid, from option A (T428).

    blender -b --factory-startup -P eyrie.py -- build <level 1|2|3> <folder> <rock|nests|stones|stock>
    blender -b --factory-startup -t 8 -P eyrie.py -- <front|high|back|game> <level> <out.png> <warlords-media> <folder of the parts> [scale of the picture, 1]

Metres, front -Y, right +X, ground 0; places and cameras of ../scale/blockout.py. Numbers in brackets
are the parts of ../wbc2-details.md. Every part has its own seed, so what two levels share is the
same piece in both: the next stages can move from one level to the next. The meadow, dwarves and noise
come from the Armory (field.py), the broken stone from the Quarry. render_level.sh runs it all.
"""
import ast
import math
import random
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ART = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ART / "dwarves/armory/solid"))
import field  # noqa: E402
from field import add, fbm, grid_faces, hashed, material, mix, node, noise, smooth  # noqa: E402,F401

SHOT, LEVEL, OUT, *REST = sys.argv[sys.argv.index("--") + 1:]
LEVEL = int(LEVEL)
HOME = np.array([0, .6, 0])  # the axis of the rock in the plot
VOXEL = float(REST[1]) if SHOT == "build" and len(REST) > 1 else .024  # .045 for a quick look
RAISE = 1.6  # [21] how much higher crag and nest stand from level 2 on
UP = np.array([0, 0, 1.0])
BLUE = np.array([.021, .083, .30])  # looks like 2F5FA8 in daylight
mine = None  # the borrowed code calls the parent of all parts so


def borrow(*names):
    """Functions of the Quarry that only need the names of this file."""
    tree = ast.parse((ART / "common/quarry/character.py").read_text())
    found = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert len(found) == len(names), names
    exec(compile(ast.Module(found, []), "quarry/character.py", "exec"), globals())


from field import blend, bump  # noqa: E402,F401
borrow("broken", "eased", "on_ground", "solid", "ball", "block", "rock_material")


def shared_out(work):
    """The same result, a large list of points worked out in pieces at the same time."""
    def out(p, *args, **kw):
        if p.ndim != 2 or len(p) < 60000:
            return work(p, *args, **kw)
        done = list(POOL.map(lambda q: work(q, *args, **kw), np.array_split(p, 24)))
        return tuple(map(np.concatenate, zip(*done))) if isinstance(done[0], tuple) else np.concatenate(done)
    return out


POOL = ThreadPoolExecutor(6)
broken, fbm = shared_out(broken), shared_out(fbm)  # noqa: F821
_balls, SCAR = {}, np.array([.20, .165, .13])


def stone_colour(p, up, seed, tone=1.0):
    """Dark grey-brown rock, warmer and lighter where dust lies; for the crag and for `block`."""
    c = mix(np.broadcast_to([.112, .083, .059], (len(p), 3)), [.074, .059, .048], smooth(.42, .62, fbm(p * .9, 3, seed + 80)) * .8)
    c = c * tone * (.60 + .80 * fbm(p * 2.4, 4, seed + 81))[:, None]
    return mix(c, [.215, .172, .128], smooth(.35, .95, up) * smooth(.36, .62, fbm(p * 3.2, 4, seed + 82)) * .55)


# ---------- the crag ----------
def hull(points):
    """Closed convex shape of some points, as vertices and triangles."""
    import bmesh
    b = bmesh.new()
    for p in points:
        b.verts.new(p)
    out = bmesh.ops.convex_hull(b, input=b.verts)
    bmesh.ops.delete(b, geom=[g for g in out["geom_interior"] + out["geom_unused"] if isinstance(g, bmesh.types.BMVert)], context="VERTS")
    bmesh.ops.triangulate(b, faces=b.faces)
    b.normal_update()
    b.verts.index_update()
    v, f = np.array([p.co for p in b.verts]), np.array([[p.index for p in t.verts] for t in b.faces])
    b.free()
    return v, f


def slab(p, size, turn=0, lean=0, roll=0, seed=0, blunt=30):
    """A thick plate of natural rock: six uneven faces, edges knocked off. `size`: whole length, depth, height."""
    g = np.random.default_rng(seed + 4280)
    d, f = ball(5)
    n = np.concatenate([np.eye(3), -np.eye(3)]) + g.normal(scale=.13, size=(6, 3))
    side = g.normal(size=(7, 3)) * [1, 1, .45]
    n = np.concatenate([n, side])
    n /= np.linalg.norm(n, axis=1)[:, None]
    h = np.concatenate([g.uniform(.90, 1.0, 6), g.uniform(1.0, 1.25, 7)])
    k = np.maximum(d @ n.T / h, 1e-3)
    v = d / (np.log(np.exp(k * blunt).sum(1)) / blunt)[:, None] * np.asarray(size) / 2 * 1.06
    m = np.array(Matrix.Rotation(math.radians(turn), 3, "Z") @ Matrix.Rotation(math.radians(roll), 3, "Y") @ Matrix.Rotation(math.radians(lean), 3, "X"))
    return v @ m.T + HOME + p, f


def tooth(foot, r, apex, seed, wide=1.0):
    """[22] A tall wedge with flat three-cornered faces that leans on the crag."""
    g = np.random.default_rng(seed + 77)
    foot, apex = np.array([*foot, 0.0]), np.array(apex, float)
    pts = [apex + [s * .20, q * .16, g.uniform(-.25, 0) - .12] for s in (-1, 1) for q in (-1, 1)]
    start = g.uniform(0, 1.0)
    for z, k, many in ((-.4, 1.0, 6), (apex[2] * .36, .93, 5)):
        at = foot + (apex - foot) * [.25, .25, 0] * (z > 0) + [0, 0, z]
        for i in range(many):
            a = start + (i + g.uniform(-.22, .22)) * 2 * math.pi / many + z
            pts.append(at + np.array([math.cos(a) * wide, math.sin(a), 0]) * r * k * g.uniform(.86, 1.08) + UP * g.uniform(-.35, .35) * (z > 0))
    v, f = hull([HOME + p for p in pts])
    return v, f


def crag(name, parts, bedding, seed, tone=.82):
    """One rock out of overlapping parts. `bedding` 1: thin tilted beds like folds; 0: large plain faces."""
    verts, faces, n = [], [], 0
    for v, f in parts:
        verts.append(v)
        faces.append(f + n)
        n += len(v)
    v, nor, f = solid(name, np.concatenate(verts), np.concatenate(faces), VOXEL)
    keep = (v[f][:, :, 2] > -.15).any(1)
    used, f = np.unique(f[keep], return_inverse=True)
    v, nor, f = v[used], nor[used], f.reshape(-1, 3)
    soft = np.stack([eased(nor[:, i], f, 5) for i in range(3)], -1)
    nor = soft / np.maximum(np.linalg.norm(soft, axis=1), 1e-6)[:, None]
    bed = v + np.stack([fbm(v * .8, 3, seed + s) - .5 for s in (1, 2, 3)], -1) * .28
    bed = np.stack([bed[:, 0] * .42, bed[:, 1] * .42, (bed[:, 2] + bed[:, 0] * .24 + bed[:, 1] * .08) * 1.9], -1)
    h1, k1, t1 = broken(bed, .80, seed + 11)
    h2, k2, t2 = broken(bed * [1.5, 1.5, 1.2], .36, seed + 21)
    g1, j1, s1 = broken(v, 1.15, seed + 31)
    g2, j2, s2 = broken(v, .42, seed + 41)
    h3, k3, t3 = broken(v, .16, seed + 51)
    beds = h1 * .070 + h2 * .042 - k1 * .045 - k2 * .012
    plain = g1 * .085 + g2 * .040 - j1 * .045 - j2 * .012
    v = v + nor * eased(plain + (beds - plain) * bedding + h3 * .016 + (fbm(v * 9, 4, seed) - .5) * .026, f, 1)[:, None]
    even = np.stack([eased(v[:, i], f, max(3, round(14 * (.024 / VOXEL) ** 2))) for i in range(3)], -1)
    hollow = ((even - v) * nor).sum(1)  # above 0 in a crack, below on an edge
    c = stone_colour(v, nor[:, 2], seed, tone)
    c = c * (.76 + (.24 * t1 + .20 * t2) * bedding + (.26 * s1 + .18 * s2) * (1 - bedding) + .08 * t3)[:, None]
    c = c * (1 - .72 * smooth(.004, .040, hollow))[:, None]
    c = mix(c, c * 1.7 + .014, smooth(.005, .030, -hollow) * .85)
    streak = smooth(.52, .70, fbm(np.stack([v[:, 0] * 5, v[:, 1] * 5, v[:, 2] * .5], -1), 3, seed + 61))
    c = c * (1 - .28 * streak * smooth(.6, .2, np.abs(nor[:, 2])))[:, None]  # rain
    c = mix(c, [.105, .080, .058], smooth(.45, 0, v[:, 2] + (fbm(v * 2.3, 3, 62) - .5) * .5) * .55)  # mud at the foot
    f = on_ground(v, f)
    add(name, v, f, ROCK, c)


# the crag of level 1 [7 to 10, 12]: place, whole size, turn, lean, roll (above 0: down to the right)
FOOT_SLABS = (
    ((-.05, .10, .55), (5.1, 4.2, 1.9), 6, 0, 4), ((.55, -.45, 1.10), (4.7, 3.7, 1.15), -5, 5, 13),
    ((1.55, -.10, .75), (2.7, 3.9, 1.7), 10, 0, -4), ((-.75, -.10, 1.75), (4.5, 3.9, .95), 4, 3, 15),
    ((2.05, .25, 2.05), (2.0, 2.9, 1.75), 20, 0, 6))
SHOULDERS = (
    ((-.05, .00, 2.50), (5.4, 4.0, .95), -6, 3, 13), ((-.75, .10, 3.10), (4.4, 3.6, .85), 7, 2, 11),
    ((1.15, .15, 3.05), (3.1, 3.3, 1.45), -14, -2, 14), ((-.80, .25, 3.72), (3.7, 3.0, .66), -4, 0, 8),
    ((1.05, .05, 3.85), (3.0, 3.0, .75), 12, 3, -5))
NECK = (
    ((.45, .10, 4.45), (3.5, 2.9, .90), 8, -2, 5), ((.50, .15, 5.05), (3.3, 2.7, 1.1), -10, 2, -4),
    ((.35, .15, 5.75), (2.9, 2.6, .9), 15, 0, 3))
SPLINTER = ((2.32, .10, 4.95), (.42, .85, 1.75), 10, 0, 6)


def rock():
    if LEVEL == 1:
        parts = [slab(*s, seed=i) for i, s in enumerate(FOOT_SLABS)]
        parts += [slab(*s, seed=20 + i) for i, s in enumerate((*SHOULDERS, *NECK, SPLINTER))]
        parts.append(slab((.35, .25, 2.3), (4.5, 3.3, 4.2), 0, 0, 0, 39))  # no daylight between the beds
        d, f = ball(5)
        parts.append((d * [.40, .34, .40] + HOME + [2.02, -2.28, 1.42], f))  # [12] round boss
        crag("crag", parts, 1, 100)
        return
    parts = [slab((p[0], p[1], p[2] + RAISE), (size[0] * k, size[1], size[2]), *rest, seed=25 + i) for i, ((p, size, *rest), k) in enumerate(zip(NECK, (.80, .86, 1)))]  # [23] the neck of level 1
    parts += [slab(*s, seed=40 + i) for i, s in enumerate((
        ((.25, .15, 5.25), (3.5, 3.0, 1.0), 6, 0, -9), ((.35, .10, 4.45), (3.7, 3.2, 1.1), -8, 3, -6), ((.2, .2, 3.4), (3.8, 3.3, 1.5), 12, 0, 5),
        ((.1, .2, 1.4), (4.2, 3.4, 3.0), 0, 0, 0), ((2.05, -.45, 5.75), (.42, .80, 2.1), 10, 0, 5)))]  # the last: [24] the splinter
    crag("crag", parts, .8, 100)
    teeth = (((.30, -1.62), 1.12, (.35, -1.30, 3.10)), ((1.55, -1.25), 1.28, (1.45, -1.15, 4.45)),
             ((-2.25, .10), 1.40, (-1.45, .15, 6.00)), ((2.10, .20), 1.42, (1.85, .25, 5.75)), ((-1.45, 1.55), 1.35, (-.95, 1.20, 5.40)),
             ((.25, 1.85), 1.25, (.25, 1.55, 4.60)), ((1.70, 1.50), 1.30, (1.35, 1.25, 5.80)))
    crag("teeth", [tooth(*t, seed=i + 1) for i, t in enumerate(teeth)], 0, 200)
    crag("point", [tooth((-1.32, -1.62), 1.22, (-1.12, -1.50, 5.25), 0)], 0, 210, 1.2)  # the lighter one at the front left
    if LEVEL == 3:
        hood()


def boulders():
    if LEVEL == 1:  # [13] left to right; half sizes
        for p, size, turn in (((-2.82, -.75, .62), (.40, .38, .80), (.08, .14, .3)), ((-1.98, -1.85, .45), (.46, .38, .62), (.1, -.2, .7)),
                              ((-.62, -2.22, .55), (.84, .42, .64), (-.10, .10, -.10)), ((1.45, -2.42, .24), (.92, .48, .32), (.05, -.12, .18))):
            block(HOME + p, size, turn, 1.45, 0, mine)
    else:  # [25]
        block(HOME + [-2.95, -1.05, .42], (.86, .55, .50), (.10, .16, .30), 1.15, 0, mine)
        block(HOME + [2.98, -.95, .60], (.80, .62, .72), (-.10, -.14, -.25), 1.75, 0, mine)
        block(HOME + [-.10, -2.78, .52], (.66, .56, .66), (.25, .35, .5), 1.45, 0, mine)
    g = random.Random(428)
    for _ in range(46):  # chips
        a, k = g.uniform(0, 6.283), g.uniform(.98, 1.22)
        r = g.choice((.04, .05, .07, .10))
        block(HOME + [3.0 * k * math.cos(a), 2.5 * k * math.sin(a), r * .3], (r, r * .8, r * .6), [g.uniform(-.4, .4), 0, g.uniform(0, 6)], 1.2, 0, mine)


# ---------- strands: straw and roots ----------
def strands(name, mat, lines, radii, colours, sides=4, keep=None, across=None):
    """Round strands: lines (many, points, 3), radii (many, points), colours (many, points, 3), in one mesh."""
    lines = np.asarray(lines)
    m, n, _ = lines.shape
    t = np.gradient(lines, axis=1)
    t /= np.maximum(np.linalg.norm(t, axis=2), 1e-9)[..., None]
    a = np.cross(t, np.array([1.0, .37, .11]) if across is None else across)
    a /= np.maximum(np.linalg.norm(a, axis=2), 1e-9)[..., None]
    b = np.cross(t, a)
    turn = np.arange(sides) * 2 * np.pi / sides
    v = lines[:, :, None] + np.asarray(radii)[:, :, None, None] * (a[:, :, None] * np.cos(turn)[:, None] + b[:, :, None] * np.sin(turn)[:, None])
    i = np.arange(m)[:, None, None] * n * sides + np.arange(n - 1)[None, :, None] * sides
    j, k = np.arange(sides)[None, None], (np.arange(sides)[None, None] + 1) % sides
    f = np.stack([i + j, i + k, i + sides + k, i + sides + j], -1)
    if keep is not None:
        f = f[keep[:, :-1] & keep[:, 1:]]
    return add(name, v.reshape(-1, 3), f.reshape(-1, 4), mat, np.repeat(np.asarray(colours)[:, :, None], sides, 2).reshape(-1, 3))


def nest(name, centre, R, r, eggs, bald, seed, large=0):
    """[1 to 6] A thick ring of combed straw with eggs on end in its hole. `bald`: heading, height on the ring, half sizes, in degrees."""
    g = np.random.default_rng(seed)
    centre = HOME + centre

    def ring(a, t, k):
        rr = r * k * (1 + .045 * (fbm(np.stack([np.cos(a) * 9, np.sin(a) * 9, t * .4], -1), 2, seed) - .5) * 2 + .05 * (noise(np.stack([np.cos(a) * 1.4, np.sin(a) * 1.4, t * 0], -1), seed + 1) - .5))
        return centre + np.stack([(R + rr * np.cos(t)) * np.cos(a), (R + rr * np.cos(t)) * np.sin(a), .95 * rr * np.sin(t)], -1)

    def bare(a, t):
        out = np.zeros_like(a)
        wild = fbm(np.stack([np.cos(a) * 5, np.sin(a) * 5, t * 2.5], -1), 3, seed + 7) - .5
        for a0, t0, wa, wt in np.radians(bald):
            d = np.hypot((np.angle(np.exp(1j * (a - a0)))) / wa, np.angle(np.exp(1j * (t - t0))) / wt)
            out = np.maximum(out, smooth(1.06, .94, d + wild * 1.3))
        return out

    # the ring under the straw; bare rock where the straw is gone [5]
    rows, cols = 220, 900
    t, a = np.meshgrid(np.linspace(0, 2 * np.pi, rows), np.linspace(0, 2 * np.pi, cols, endpoint=False), indexing="ij")
    b = bare(a, t)
    p = ring(a, t, .955)
    h, k, tone = broken(p.reshape(-1, 3), .30, seed + 9)
    h, k, tone = (q.reshape(rows, cols) for q in (h, k, tone))
    p = p + (b * (.035 + h * .05 - k * .02))[..., None] * ((p - centre) / np.linalg.norm(p - centre, axis=2)[..., None])
    c = np.array([.20, .095, .030]) * (.5 + fbm(np.stack([np.cos(a) * 40, np.sin(a) * 40, t], -1), 2, seed + 3))[..., None]
    c = mix(c, stone_colour(p.reshape(-1, 3), np.zeros(rows * cols), seed).reshape(rows, cols, 3) * (.7 + .5 * tone)[..., None] * (1 - .5 * k)[..., None] * 1.1, b)
    add(name + "-ring", p.reshape(-1, 3), grid_faces(rows, cols), STRAW, c.reshape(-1, 3))
    # bottom of the hole
    q, u = np.meshgrid(np.linspace(.02, 1, 40), np.linspace(0, 2 * np.pi, 160, endpoint=False), indexing="ij")
    low = centre + np.stack([q * R * np.cos(u), q * R * np.sin(u), -.42 * r + .25 * r * q ** 2], -1)
    add(name + "-bottom", low.reshape(-1, 3), grid_faces(40, 160), STRAW, (np.array([.10, .048, .018]) * (.5 + fbm(low * 8, 3, seed))[..., None]).reshape(-1, 3))
    # the straw [3, 4]
    many, n = int(6400 * R), 26
    a0 = g.uniform(0, 2 * np.pi, many)
    start = np.radians(np.where(g.random(many) < .55, g.uniform(125, 185, many), g.uniform(0, 130, many)))
    length = np.radians(g.uniform(80, 230, many))
    t = np.maximum(start[:, None] - length[:, None] * np.linspace(0, 1, n), math.radians(-105))
    sway = (noise(np.stack([np.cos(a0) * 5, np.sin(a0) * 5, a0 * 0], -1), seed + 5) - .5) * .10 + g.normal(scale=.022, size=many)
    a = a0[:, None] + sway[:, None] * (t - 1.2) + g.normal(scale=.010, size=many)[:, None] * np.sin(t * 2 + a0[:, None] * 9)
    out = g.uniform(.955, 1.012, many)[:, None] + np.where(g.random(many) < .02, .035, 0)[:, None] * np.linspace(-1, 1, n) ** 2
    lines = ring(a, t, out)
    pale, gold, brown = np.array([.74, .475, .20]), np.array([.52, .275, .085]), np.array([.25, .115, .035])
    pick = np.clip(g.random(many) * .75 + .5 * (fbm(np.stack([np.cos(a0) * 11, np.sin(a0) * 11, a0 * 0], -1), 3, seed + 6) - .5) + .12, 0, 1)
    c = np.where(pick[:, None] < .5, mix(brown[None], gold, pick * 2), mix(gold[None], pale, pick * 2 - 1))[:, None] * np.ones((1, n, 1))
    c = c * (.86 + .28 * noise(lines * 2.2, seed + 8))[..., None]
    c = mix(c, c * [.42, .34, .28], smooth(1.7, 2.7, t))  # deep in the hole
    c = mix(c, c * [.55, .47, .40], smooth(-.35, -1.3, t))  # wet and dirty below
    thick = g.uniform(.007, .0135, many)[:, None] * np.sin(np.linspace(.35, 2.8, n)) ** .5
    strands(name + "-straw", STRAW, lines, thick, c, keep=bare(a, t) < .5, across=np.stack([-np.sin(a), np.cos(a), 0 * a], -1))
    for i, (x, y, z, lean, roll) in enumerate(eggs):
        egg(f"{name}-egg-{i + 1}", centre + [x, y, z], lean, roll, seed + 30 + i, i == large)


def egg(name, at, lean, roll, seed, large):
    """[1, 2] A smooth white egg, point up, with a few clear blue spots."""
    g = np.random.default_rng(seed)
    d, f = ball(6)
    p = d * [.45, .45, .63]
    p[:, :2] *= (1 - .17 * d[:, 2] - .05 * d[:, 2] ** 2)[:, None]
    wild = (fbm(d * 9, 3, seed) - .5)
    spot = np.zeros(len(d))
    marks = [(g.normal(size=3), g.uniform(.040, .085)) for _ in range(24)]
    for _ in range(5):  # dashes
        s = g.normal(size=3)
        w = np.cross(s, g.normal(size=3))
        marks += [(s / np.linalg.norm(s) + w / np.linalg.norm(w) * k * .08, .060) for k in (-1, 0, 1)]
    if large:  # the larger one of the front left egg, towards the camera
        marks += [((.05 + .10 * math.cos(k), -.80, .45 + .13 * math.sin(k)), .062) for k in (-.4, .4, 1.2, 2.0, 2.8)]
    for s, w in marks:
        s = np.asarray(s) / np.linalg.norm(s)
        spot = np.maximum(spot, smooth(w * 1.12, w * .88, np.arccos(np.clip(d @ s, -1, 1)) + wild * w * .9))
    c = np.array([.60, .585, .54]) * (.90 + .16 * fbm(d * 3, 4, seed + 1))[:, None]
    c = mix(c, [.47, .43, .36], smooth(-.25, -.85, d[:, 2] + wild * .5) * .6)  # dirt from the nest
    c = mix(c, [.060, .17, .48], spot * .95)
    m = np.array(Matrix.Rotation(math.radians(roll), 3, "Y") @ Matrix.Rotation(math.radians(lean), 3, "X") @ Matrix.Rotation(g.uniform(-.3, .3), 3, "Z"))
    add(name, p @ m.T + at, f, SHELL, c)


SIX = ((-.52, -.56, .42, 8, -9), (.38, -.60, .42, 8, 7), (-.06, .02, .60, 0, 0), (-.80, .22, .50, -4, -10), (.76, .20, .52, -2, 9), (.10, .72, .74, -6, 3))
FIVE = ((.02, -.58, .42, 10, 12), (-.02, .08, .62, 0, -3), (-.66, -.12, .44, 2, -14), (.66, .05, .46, 0, 14), (-.10, .62, .78, -6, -2))


def nests():
    z = 6.2 + (0 if LEVEL == 1 else RAISE)
    nest("nest", (-.37, 0, z), 1.80, .80, SIX, ((-57, -18, 17, 21), (-118, -36, 9, 13), (-141, -26, 8, 14), (176, -20, 7, 22)), 500)
    if LEVEL == 3:
        nest("nest-2", SECOND, 1.46, .66, FIVE, ((-125, -30, 10, 20), (-100, -38, 7, 16), (-72, -32, 11, 24), (-46, -38, 9, 14)), 600)


# ---------- level 3 ----------
SECOND = np.array([2.72, -1.72, 6.36])


def hood():
    """[27] A shell of overlapping rough plates behind the first nest, bent over it; [30] the ledge under the second nest."""
    top = 6.2 + RAISE
    parts = [slab((.55, 1.95, 4.9), (3.2, 1.7, 3.6), 8, -6, 0, 60), slab((1.75, 1.75, 6.2), (1.9, 1.6, 3.6), 30, 0, 0, 61), slab((.2, 2.75, 6.7), (3.0, 1.1, 3.0), -4, 4, 0, 62)]
    for i, (deg, r, z, high, wide, tilt) in enumerate((
            (118, 3.05, .60, 2.0, 1.2, 6), (97, 2.98, .75, 3.2, 1.6, 8), (74, 2.98, .95, 3.4, 1.7, 9), (50, 2.98, .65, 3.2, 1.6, 9), (28, 3.02, .05, 2.6, 1.4, 6),
            (100, 2.62, 1.85, 1.3, 1.5, 34), (76, 2.55, 2.10, 1.3, 1.7, 36), (52, 2.62, 1.75, 1.3, 1.6, 34))):
        a = math.radians(deg)
        parts.append(slab((-.37 + r * math.cos(a), r * math.sin(a), top + z), (wide, .75, high), deg - 90, tilt, 5 * (-1) ** i, 70 + i))
    crag("hood", parts, 0, 300, 1.02)
    x, y, z = SECOND
    crag("ledge", [slab((1.75, -.80, z - 1.15), (2.6, 2.0, 1.0), -32, 0, -12, 90), slab((x - .25, y + .2, z - .68), (2.1, 1.8, .62), -20, 0, -4, 91),
                   slab((1.35, -.50, z - 1.9), (1.8, 1.7, 1.4), -20, 0, -20, 92)], .6, 320)


# ---------- roots ----------
def roots():
    """[11] Tufts from the cracks: way they look (degrees, -90 the front), place across it, height, width, length."""
    front = -90
    if LEVEL == 1:
        tufts = ((front, -.42, 5.22, .62, .95), (front, 1.42, 5.22, .60, 1.05), (front, .72, 4.28, .66, 1.0), (front, -.18, 3.62, 1.25, 1.45), (front, -1.55, 3.55, .48, .85),
                 (front, -2.18, 3.22, .85, 1.45), (front, -1.05, 2.60, .40, .55), (180, .65, 3.30, .65, 1.05), (-50, 1.05, 4.10, .95, 1.5))
    elif LEVEL == 2:
        tufts = ((front, -.55, 6.75, .50, .80), (front, .82, 6.10, .75, .95), (front, -1.42, 5.95, .45, .85), (front, .42, 4.75, .55, .80), (front, -.30, 4.55, .60, .75), (-55, 1.35, 5.05, .75, 1.35))
    else:
        tufts = ((front, -.45, 6.75, .50, .80), (front, -1.42, 5.95, .45, .85))
    rocks = [o for o in bpy.data.objects if o.name in ("crag", "teeth", "point", "ledge")]
    verts, faces, n = [], [], 0
    for o in rocks:
        verts += [v.co.copy() for v in o.data.vertices]
        faces += [tuple(n + i for i in p.vertices) for p in o.data.polygons]
        n = len(verts)
    tree = BVHTree.FromPolygons(verts, faces)
    lines, radii, colours = [], [], []
    pts = 22
    for k, (deg, across, z, wide, long) in enumerate(tufts):
        g = random.Random(900 + k)
        a = math.radians(deg)
        out, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))

        def reach(s, h):
            """How far out the rock stands there."""
            hit = tree.ray_cast(Vector(HOME) + out * 12 + side * s + Vector((0, 0, h)), -out, 13)
            return 12 - hit[3] if hit[0] else None

        def root(s0, h0, d0, s1, down, r, start=0):
            line, d = [], d0
            w1, w2 = g.uniform(0, 6), g.uniform(3, 7)
            for i in range(pts):
                t = i / (pts - 1)
                s = s0 + (s1 - s0) * t ** .75 + .035 * math.sin(w1 + w2 * t * 2) * t
                h = h0 - down * (t * .9 + .1 * t * t)
                hit = reach(s, h)
                d = max(d - .012, hit + r + .012 if hit is not None else -9) if i else d
                line.append(Vector(HOME) + out * (d + .02 * math.sin(w2 + 5 * t) * t) + side * s + Vector((0, 0, h)))
            tone = g.uniform(.65, 1.35)
            lines.append([tuple(q) for q in line])
            radii.append([r * (1 - .78 * i / (pts - 1)) for i in range(pts)])
            colours.append([[.225 * tone * (1.05 - .3 * i / pts), .088 * tone * (1 - .3 * i / pts), .030 * tone] for i in range(pts)])
            return line

        for i in range(int(16 + 24 * wide)):
            s0 = across + g.uniform(-.09, .09) * wide * 1.4
            h0 = z + g.uniform(-.03, .05)
            d0 = max([reach(s0, h0 - q * long) or 0 for q in (0, .08, .16, .25)]) - .04
            u = g.uniform(-1, 1)
            line = root(s0, h0, d0, across + u * wide / 2, long * (1 - .42 * abs(u)) * g.uniform(.72, 1.05), g.uniform(.013, .026))
            for _ in range(2):  # finer ones branch off
                q = line[g.randint(5, 14)] - Vector(HOME)
                s = q.dot(side)
                root(s, q.z, q.dot(out), s + g.uniform(-.16, .16), long * g.uniform(.2, .42), .008)
    strands("roots", ROOT, lines, radii, colours, 6)


# ---------- what only the construction shows (T439, ../stages/stages.py) ----------
def straw_colour(g, many, n, low=.12):
    pale, gold, brown = np.array([.74, .475, .20]), np.array([.52, .275, .085]), np.array([.25, .115, .035])
    pick = np.clip(g.random(many) * .85 + low, 0, 1)[:, None]
    return np.where(pick < .5, mix(brown[None], gold, pick[:, 0] * 2), mix(gold[None], pale, pick[:, 0] * 2 - 1))[:, None] * np.ones((1, n, 1))


def cushion():
    """The start of the nest, as in the second WBC2 stage: a round pad of straw, combed from its middle over the edge."""
    g, many, n = np.random.default_rng(439), 9000, 24
    at, R, high = HOME + [-.37, 0, 6.02], 1.22, .80

    def dome(a, t, k):
        wide = R * k * (1 + .05 * (noise(np.stack([np.cos(a) * 1.6, np.sin(a) * 1.6, t * 0], -1), 440) - .5) * 2)
        s, c = np.sin(t), np.cos(t)
        z = np.sign(c) * np.abs(c) ** .8 * high * k - .20 * np.exp(-(t / .30) ** 2)
        return at + np.stack([wide * s ** .85 * np.cos(a), wide * s ** .85 * np.sin(a), z], -1)

    t, a = np.meshgrid(np.linspace(0, 2.2, 80), np.linspace(0, 2 * np.pi, 300, endpoint=False), indexing="ij")
    p = dome(a, t, .955)
    c = np.array([.20, .095, .030]) * (.5 + fbm(np.stack([np.cos(a) * 30, np.sin(a) * 30, t], -1), 2, 441))[..., None]
    add("cushion-body", p.reshape(-1, 3), grid_faces(80, 300), STRAW, c.reshape(-1, 3))
    a0, start = g.uniform(0, 2 * np.pi, many), np.where(g.random(many) < .4, g.uniform(.02, .25, many), g.uniform(.2, 1.3, many))
    t = np.minimum(start[:, None] + g.uniform(.9, 1.9, many)[:, None] * np.linspace(0, 1, n), 2.15)
    a = a0[:, None] + g.normal(scale=.05, size=many)[:, None] * (t - .6)
    lines = dome(a, t, g.uniform(.955, 1.02, many)[:, None])
    c = straw_colour(g, many, n) * (.86 + .28 * noise(lines * 2.2, 442))[..., None]
    c = mix(c, c * [.55, .47, .40], np.maximum(smooth(1.5, 2.1, t), smooth(.35, .05, t)))
    strands("cushion-straw", STRAW, lines, g.uniform(.007, .0135, many)[:, None] * np.sin(np.linspace(.35, 2.8, n)) ** .5, c)


def sheaf():
    """A sheaf of straw, 1.3 m, standing on the origin; the same straw as the nest."""
    g, many, n = np.random.default_rng(443), 1500, 14
    a, k = g.uniform(0, 2 * np.pi, many), np.sqrt(g.uniform(.12, 1, many))
    h = np.linspace(0, 1, n)[None]
    high = g.uniform(1.12, 1.36, many)[:, None]
    wide = k[:, None] * (.17 + .62 * np.abs(h - .48) ** 1.7 + .10 * h)
    twist = a[:, None] + .35 * (h - .5)
    lines = np.stack([wide * np.cos(twist), wide * np.sin(twist), h * high], -1)
    lines += (noise(lines * 4 + a[:, None, None] * 3, 444) - .5)[..., None] * .03
    lines[..., 2] = np.maximum(lines[..., 2], .01)
    c = straw_colour(g, many, n) * (.55 + .5 * k)[:, None, None]
    strands("sheaf-straw", STRAW, lines, np.full((many, n), .0095) * np.linspace(1.1, .7, n), c)
    turn = np.linspace(0, 2 * np.pi, 60)
    ties = [np.stack([.185 * np.cos(turn), .185 * np.sin(turn), .60 + z + turn * 0], -1) for z in (-.03, 0, .03)]
    strands("sheaf-tie", STRAW, ties, np.full((3, 60), .020), np.ones((3, 60, 1)) * [.30, .15, .05], 6)


def litter():
    """A bed of loose straw, 1 x 1 m, for the eggs that wait on the ground."""
    g, many, n = np.random.default_rng(445), 2200, 8
    mid, a, long = g.uniform(-.5, .5, (many, 2)), g.uniform(0, np.pi, many), g.uniform(.12, .32, many)
    s = np.linspace(-1, 1, n)[None] * long[:, None]
    x, y = (np.clip(mid[:, i, None] + s * f(a)[:, None], -.5, .5) for i, f in enumerate((np.cos, np.sin)))
    z = g.uniform(0, .20, many)[:, None] + g.normal(scale=.10, size=many)[:, None] * s
    lines = np.stack([x, y, np.maximum(z, .005)], -1)
    strands("litter", STRAW, lines, np.full((many, n), .0095), straw_colour(g, many, n) * (.45 + 2.5 * np.clip(z, 0, .22))[..., None])


def slabs():
    """Blocks of the same rock for the top of the crag, each standing on the origin."""
    for i in range(7):
        g = random.Random(4390 + i)
        block((0, 0, .26), (g.uniform(.62, .74), g.uniform(.42, .50), g.uniform(.28, .34)), (0, 0, 0), 1.0, 0, None).name = f"slab-{i}"


# ---------- the four standing stones ----------
def standing_stones():
    """[14, 15] Three like eggs with a point, the front left one square with a pyramid top; a stripe painted round each."""
    for i, (x, y, r, high, turn, square) in enumerate(((-4.45, -.6, .56, 1.35, .3, 0), (-1.85, -3.4, .60, 1.75, .62, 1), (2.2, -3.3, .54, 1.45, 1.1, 0), (4.45, 0, .50, 1.55, 2.0, 0))):
        rows, cols = 300, 420
        k, a = np.meshgrid(np.linspace(0, 1, rows), np.linspace(0, 2 * np.pi, cols, endpoint=False), indexing="ij")
        if square:
            z = np.where(k < .78, k / .78 * .70, .70 + (k - .78) / .22 * .30)
            wide = np.where(z < .70, .94 + .06 * z, .982 * (1 - z) / .30 + .02)
            flat = (np.abs(np.cos(a)) ** 9 + np.abs(np.sin(a)) ** 9) ** (-1 / 9) * .93
        else:
            z = k
            wide = np.where(z < .42, .86 + .14 * np.sin(z / .42 * np.pi / 2), np.maximum(1 - (np.maximum(z - .42, 0) / .58) ** 2.1, 0) ** .82)
            flat = 1 + .05 * np.cos(3 * a + i) + .03 * np.cos(5 * a)
        q = np.stack([np.cos(a) * r * wide * flat, np.sin(a) * r * wide * flat, z * high], -1).reshape(-1, 3)
        h1, k1, t1 = broken(q + i * 9, .42, 700 + i)
        h2, k2, t2 = broken(q + i * 9, .15, 720 + i)
        rough = h1 * .040 + h2 * .012 + (fbm(q * 5, 5, 740 + i) - .5) * .085
        d = q * [1, 1, .35] - [0, 0, .12]
        p = q + d / np.maximum(np.linalg.norm(d, axis=1), .05)[:, None] * rough[:, None]
        c = stone_colour(q + i * 5, smooth(.6, 1, q[:, 2] / high) * .8, 760 + i, 1.5) * (.78 + .24 * t1 + .16 * t2)[:, None] * (1 - .12 * k1)[:, None]
        edge = np.abs(q[:, 2] / high - .60 + (fbm(q * 4, 2, 780) - .5) * .03) * high
        worn = smooth(.70, .62, fbm(q * 7, 4, 790 + i) + .05 * t2)
        c = mix(c, BLUE * (.75 + .5 * fbm(q * 5, 3, 795))[:, None], smooth(.112, .098, edge) * (.12 + .88 * worn))
        c = mix(c, [.105, .080, .058], smooth(.30, 0, q[:, 2] + (fbm(q * 3, 3, 62) - .5) * .3) * .6)
        cs, sn = math.cos(turn), math.sin(turn)
        p = p @ np.array([[cs, -sn, 0], [sn, cs, 0], [0, 0, 1]]).T
        p[:, 2] = np.maximum(p[:, 2], 0)
        add(f"stone-{i + 1}", p + HOME + [x, y, 0], grid_faces(rows, cols), ROCK, c)


def painted(name, rough, strength, scale):
    """Colour from the points, a fine grain on top."""
    m, t, b = material(name, rough)
    t.links.new(node(t, "ShaderNodeVertexColor", layer_name="col").outputs[0], b.inputs["Base Color"])
    n = node(t, "ShaderNodeTexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, 5
    t.links.new(node(t, "ShaderNodeTexCoord").outputs["Object"], n.inputs[0])
    bump(t, b, n.outputs[0], strength, .01)
    return m


if SHOT == "build":
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    ROCK, STRAW = rock_material("rock", 6, .26), painted("straw", .68, .15, 30)
    SHELL, ROOT = painted("shell", .42, .10, 22), painted("root", .85, .4, 40)
    for part in {"rock": (rock, boulders, roots), "nests": (nests,), "stones": (standing_stones,), "stock": (cushion, sheaf, litter, slabs)}[REST[0]]:  # apart, so that they are made at the same time
        start = time.time()
        part()
        print("time", part.__name__, round(time.time() - start, 1))
    for o in bpy.data.objects:
        v = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", v)
        if len(v) > 9000:
            v = v.reshape(-1, 3)
            print("part", o.name, len(o.data.polygons), v.min(0).round(2), v.max(0).round(2))
    bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/{REST[0]}.blend")
    sys.exit()


# ---------- the pictures ----------
MEDIA, PARTS, K = REST[0], REST[1], float(REST[2]) if len(REST) > 2 else 1.0
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
for part in ("rock", "nests", "stones"):
    with bpy.data.libraries.load(f"{PARTS}/{part}.blend") as (there, here):
        here.objects = there.objects
    for o in here.objects:
        bpy.context.collection.objects.link(o)
SPOTS = [(-3.0, -6.0), (.3, -6.0), (3.4, -6.6), (6.4, -4.0), (7.0, 0), (-6.2, -3.6), (5.4, 4.2)]  # as in the scale guide


def eagle(at, wide=2.6):
    """The approved Eagle, gliding past the left of the nest; 2.6 m from tip to tip."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(sorted((Path(MEDIA) / "art/dwarves/aaeg/animation/walk").glob("v*/*.glb"))[-1]))
    new = [o for o in bpy.data.objects if o not in before]
    rig = next(o for o in new if o.type == "ARMATURE")
    lo, hi = rig.animation_data.action.frame_range
    deps, best = None, None
    for i in range(12):  # the moment with the widest wings
        bpy.context.scene.frame_set(int(lo + (hi - lo) * i / 12))
        deps = bpy.context.evaluated_depsgraph_get()
        meshes = []
        for o in new:
            if o.type == "MESH" and not o.hide_render and len(o.data.polygons) > 100:
                mesh = bpy.data.meshes.new_from_object(o.evaluated_get(deps), depsgraph=deps)
                mesh.transform(o.evaluated_get(deps).matrix_world)
                meshes.append(mesh)
        x = [v.co.x for m in meshes for v in m.vertices]
        if best is None or max(x) - min(x) > best[0]:
            best = max(x) - min(x), meshes
    for o in new:
        bpy.data.objects.remove(o)
    points = [v.co for m in best[1] for v in m.vertices]
    mid = sum(points, Vector()) / len(points)
    k = wide / best[0]
    turn = Matrix.Translation(at) @ Matrix.Rotation(.35, 4, "Z") @ Matrix.Rotation(.45, 4, "X") @ Matrix.Rotation(.30, 4, "Y") @ Matrix.Scale(k, 4) @ Matrix.Translation(-mid)
    for m in best[1]:
        m.transform(turn)
        bpy.context.collection.objects.link(bpy.data.objects.new("eagle", m))


s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.device = "CPU"
s.cycles.use_denoising, s.cycles.adaptive_threshold, s.cycles.max_bounces = True, .03, 6
s.view_settings.view_transform = "Standard"
world = bpy.data.worlds.new("w")
s.world = world
world.use_nodes = True
sky = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
sun = bpy.data.lights.new("sun", "SUN")
so = bpy.data.objects.new("sun", sun)
cam = bpy.data.cameras.new("cam")
co = bpy.data.objects.new("cam", cam)
for o in (so, co):
    bpy.context.collection.objects.link(o)
s.camera = co


def shot(pitch, back, target, dist, size):
    p, side = math.radians(pitch), 1 if back else -1
    co.location = Vector(target) + Vector((0, side * dist * math.cos(p), dist * math.sin(p)))
    co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = (int(v * K) for v in size)
    s.render.filepath = OUT
    bpy.ops.render.render(write_still=True)


if SHOT == "game":  # camera of scale/guide-game.png, light of the Workshop
    s.cycles.samples = 64
    field.battlefield((4.6, 7.4), (-2.0, -5.0), (-15.0, -14.5))
    field.dwarves(MEDIA, SPOTS, None, (2.4, .3, -.5, -1.3, 1.3, 1.9, 2.4))
    eagle((-6.2, 1.0, 6.0))
    sky.inputs[0].default_value, sky.inputs[1].default_value = (.80, .88, 1, 1), .80
    sun.energy, sun.angle, sun.color = 2.6, math.radians(9), (1, .97, .93)
    so.rotation_euler = (math.radians(46), 0, math.radians(-42))
    cam.angle = math.radians(54)
    shot(38, False, (0, 3.0, 0), 20 / math.tan(math.radians(27)), (2048, 1152))
else:
    s.cycles.samples = 72
    s.render.film_transparent = True
    sky.inputs[0].default_value, sky.inputs[1].default_value = (1, 1, 1, 1), .85
    sun.energy, sun.angle = 2.8, math.radians(18)
    so.rotation_euler = (math.radians(44), 0, math.radians(-30) + (math.pi if SHOT == "back" else 0))
    TALL = (1080, 1230, 1420)[LEVEL - 1]
    cam.type, cam.ortho_scale = "ORTHO", 12.6 * max(1, TALL / 1280)  # one scale for all levels
    shot(0 if SHOT == "front" else 38, SHOT == "back", (0, -.2, (3.75, 4.4, 5.3)[LEVEL - 1]), 60, (1280, TALL))
