"""Sides and construction stages of the Dwarf Eyrie, sides of its levels 2 and 3 (T439), from the approved solids.

    blender -b --factory-startup -t 10 -P stages.py -- <what> <pictures,...> <out_dir> <warlords-media> <parts> [scale 0..1]

<what>: 1 foundation, 2 half built, 3 finished (level 1), level-2, level-3. <parts> has a folder p1, p2, p3 for each
level with the pieces ../character/eyrie.py builds (render_all.sh makes them). A piece is there or not and
nothing moves, so all pictures match. Stages follow WBC2 (BAE0z.RLE): the crag with its roots and the four stones
come first, whole; then the nest begins as a pad of straw. Carpentry and ladders come from the Armory, crane and Smiths
from the Tower. Metres, front -Y, `left` is the building's own left (+X).

Pictures: front, left, back, right   finished building and levels straight on, stages 1 and 2 from 30 degrees above
                                     with their timber; one scale for all, no crane, stock and people
          high, rear                 game angle, front and back, with the crane (stages)
          game                       the whole site on the meadow of the concept (stages)
          flat-front, flat-left ...  stages straight on without timber, for check_sides.py
`game` goes alone; the others can share one run, each hides what it does not show.
"""
import importlib.util
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
WHAT, NAMES, OUT, MEDIA, PARTS, *rest = sys.argv[sys.argv.index("--") + 1:]
VIEWS, K = NAMES.split(","), float(rest[0]) if rest else 1.0
LEVEL = int(WHAT[-1]) if WHAT.startswith("level") else 1
STAGE = 3 if WHAT.startswith("level") else int(WHAT)
UP, HOME = Vector((0, 0, 1)), Vector((0, .6, 0))
SCALE, MIDDLE = 12.4, 5.35     # of the sides: metres across the picture, height of its middle
SMITH = 1.6                    # the match draws buildings 0.625 times as large (T420): a dwarf of 2.24 m here
CRANE = Matrix.Scale(-1, 4, Vector((1, 0, 0))) @ Matrix.Translation((.45, 0, 0)) @ Matrix.Scale(1.30, 4)


def borrow(name, path, *args):
    """Load a script that reads its command line when it is imported."""
    sys.argv = [str(path), "--", *map(str, args)]
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    module = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


if STAGE < 3:
    A = borrow("armory_stages", HERE.parents[1] / "armory/stages/stages.py", STAGE, NAMES, OUT, MEDIA, K)
    S, T = A.S, A.T
    bar, pole = S.bar, S.pole


# ---------------------------------------------------------------- the building
def load(*files):
    """The pieces of eyrie.py; the name says which part each one is."""
    for file in files:
        with bpy.data.libraries.load(f"{PARTS}/p{LEVEL}/{file}.blend") as (there, here):
            here.objects = there.objects
        for o in here.objects:
            o["part"] = "waits" if file == "stock" else "body"
            bpy.context.collection.objects.link(o)


def building():
    load("rock", "stones", "nests", *(["stock"] if STAGE < 3 else []))
    if STAGE == 3:
        return
    for o in list(bpy.data.objects):
        if o.name.startswith("nest-egg"):
            o["part"] = "waits"
        elif o.name.startswith("nest"):
            bpy.data.objects.remove(o)
        elif o.name.startswith("cushion"):
            if STAGE == 2:
                o["part"] = "body"
            else:
                bpy.data.objects.remove(o)
    o = bpy.data.objects["crag"]
    global ROCK
    ROCK = BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])


def top(x, y):
    """Height of the crag there."""
    return ROCK.ray_cast(Vector((x, y, 20)), -UP)[0].z


def face(a, b):
    """First point of the crag on the way from a to b."""
    a, b = Vector(a), Vector(b)
    return ROCK.ray_cast(a, (b - a).normalized())[0]


def copy(name, at, turn=0.0, tilt=0.0, size=1.0, part="stock"):
    """One more of a piece from eyrie.py: a sheaf, a bed of straw, a slab."""
    made = []
    for source in [o for o in bpy.data.objects if o["part"] == "waits" and (o.name == name or o.name.startswith(name + "-"))]:
        o = bpy.data.objects.new("copy", source.data)
        o["part"] = part
        o.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(tilt, 4, "Y") @ Matrix.Scale(size, 4)
        bpy.context.collection.objects.link(o)
        made.append(o)
    assert made, name
    return made


# ---------------------------------------------------------------- timber
def bay(x0, x1, y0, y1, deck, out):
    """A bay of scaffold beside the crag; `out` -1 or 1: the side away from it, which has the rail. The ladder is at its back."""
    far = x0 if out < 0 else x1
    for x in (x0, x1):
        for y in (y0, y1):
            pole("post", (x, y, 0), (x, y, deck + (1.10 if x == far else -.05) + random.uniform(0, .12)), .085, r2=.065)
            for z in (deck * .5, deck - .16):
                S.lashing((x, y, z), UP, .125)
        for z in (deck * .5, deck - .10):
            pole("post", (x, y0 - .22, z), (x, y1 + .22, z), .055)
    for y in (y0, y1):
        for z in (deck * .5, deck - .20):
            pole("post", (x0 - .22, y, z), (x1 + .22, y, z), .055)
        pole("post", (x0, y, .4), (x1, y, deck * .5 - .1), .042)
        pole("post", (x1, y, deck * .5 + .15), (x0, y, deck - .3), .042)
    pole("post", (far, y0 - .2, deck + .95), (far, y1 + .2, deck + .95), .05)
    pole("post", (far, y0, .4), (far, y1, deck * .5 - .1), .042)
    pole("post", (far, y1, deck * .5 + .15), (far, y0, deck - .3), .042)
    n = round((x1 - x0 + .3) / .27)
    for i in range(n):
        x, e = x0 - .02 + (x1 - x0 + .04) * i / (n - 1), random.uniform(-.06, .06)
        bar("cap", (x, y0 - .24 + e, deck), (x, y1 + .24 + e, deck), .25, .055, (1, 0, 0))
    x = (x0 + x1) / 2
    A.ladder((x, y1 + .30 + deck * .20, 0), (x, y1 + .14, deck + .9), (1, 0, 0))


def over(a, b, wide=.45):
    """Height at which planks from a to b clear the rock, which is the height of their deck."""
    a, b = Vector((*a, 0)), Vector((*b, 0))
    side, found = (b - a).cross(UP).normalized(), []
    for k in range(60):
        for w in (-wide, 0, wide):
            p = a.lerp(b, k / 59) + side * w
            hit = ROCK.ray_cast(Vector((p.x, p.y, 20)), -UP)[0]
            found.append(hit.z if hit else 0)
    return max(found) + .02


def gangway(a, b, z, wide=.40):
    """Two planks from a deck, level, to the rock."""
    a, b = Vector((*a, z)), Vector((*b, z))
    d = (b - a).normalized()
    side = d.cross(UP)
    for s in (-.5, .5):
        bar("cap", a + side * s * (wide + .03), b + side * s * (wide + .03) + d * random.uniform(-.1, .1), wide, .08, side)


def shore(foot, at):
    """A raking prop that holds the newest beds until they have settled, on a sole plate, with a wedge pad at the rock."""
    foot = Vector(foot)
    hit = face(foot, at)
    d = (hit - foot).normalized()
    bar("post", foot, hit + d * .10, .19, .19, d.cross(UP))
    bar("post", foot - d.cross(UP).normalized() * .45 + UP * .05, foot + d.cross(UP).normalized() * .45 + UP * .05, .30, .12, (d.x, d.y, 0))
    bar("cap", hit - d * .06 - UP * .42, hit - d * .06 + UP * .42, .30, .10, d.cross(UP))


DECKS = {}  # height of the bays, for the Smiths on them


def works():
    if STAGE == 1:  # the crag has just been piled up: props under the overhanging beds, one low bay, a ladder to the top
        way = (-3.7, 1.6), (-2.0, 1.6)
        deck = DECKS["left"] = over(*way)
        bay(-4.25, -2.95, 1.05, 2.75, deck - .05, -1)
        gangway(*way, deck + .04)
        x, y = -1.55, .95
        A.ladder((x - .15, y, top(x - .15, y) - .02), (x + .55, y, top(.4, y) + .75), (0, 1, 0))
        for foot, at in (((4.1, 2.2, .08), (1.4, 1.3, 3.5)), ((4.15, 3.0, .08), (1.4, 2.0, 3.3)), ((3.6, -1.1, .08), (1.2, .3, 2.7))):
            shore(foot, at)
    else:  # two high bays on both sides of the neck, where the ring of the nest will be wound
        for name, way, x0, x1, out in (("left", ((-3.6, 1.95), (-.85, 1.80)), -4.25, -2.95, -1), ("right", ((3.7, 1.95), (1.45, 1.55)), 3.05, 4.35, 1)):
            deck = DECKS[name] = over(*way)
            bay(x0, x1, 1.45, 3.0, deck - .05, out)
            gangway(*way, deck + .04)


def crane():
    """The crane of the Tower; it lifts a slab, later a bundle of straw, in place of its tub of clay."""
    before, stage = set(bpy.data.objects), S.STAGE
    S.STAGE = 2  # load high up at both stages
    S.crane()
    S.STAGE = stage
    new = [o for o in bpy.data.objects if o not in before]
    tub = next(o for o in new if o.name.startswith("heap"))
    mid = sum((v.co for v in tub.data.vertices), Vector()) / len(tub.data.vertices)
    for o in new:
        c = sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
        if (c - mid).xy.length < .6 and c.z < mid.z + .12 or o is tub:
            bpy.data.objects.remove(o)
        else:
            o.matrix_world = CRANE @ o.matrix_world
    at = CRANE @ Vector((mid.x, mid.y, 6.35))
    T.PART = "crane"
    if STAGE == 1:
        copy("slab-0", at - UP * .02, .3, part="crane")
    else:
        for k in range(3):
            copy("sheaf", at + S.polar(120 * k, .26, -.62), k * 2.0, part="crane")
        S.ring(at + UP * .02, UP, .46, .030, "rope", 40)
    for d in (0, 90, 180, 270):  # sling
        q = [at + S.polar(d, r, z) for r, z in ((.46, -.02), (.44, .55), (0, 1.27))]
        if STAGE == 1:
            pole("rope", q[0], q[1], .024, 8)
        pole("rope", q[1] if STAGE == 1 else at + S.polar(d, .46, .02), q[2], .024, 8)


# ---------------------------------------------------------------- stock and people
def timbers(x, y, wide, high, long, w, h, mat):
    """Timbers along x in a straight pile, on two sleepers."""
    for j in range(wide):
        for k in range(high):
            e = random.uniform(-.07, .07)
            bar(mat, (x - long / 2 + e, y + j * (w + .04), .17 + h * (k + .5)), (x + long / 2 + e, y + j * (w + .04), .17 + h * (k + .5)), h * .96, w, UP, rough=.010)
    for f in (-.32, .32):
        bar("post", (x + long * f, y - w, .08), (x + long * f, y + wide * (w + .04), .08), .15, .16)


def sheaves(x, y, nx, ny):
    for i in range(nx):
        for j in range(ny):
            copy("sheaf", (x + i * 1.02 + random.uniform(-.04, .04), y + j * 1.0 + random.uniform(-.04, .04), 0), random.uniform(0, 6.28), size=random.uniform(.96, 1.06))


def tray(x, y, eggs):
    """A wooden tray with straw; the eggs are those of the nest."""
    long = 1.12 * len(eggs) + .1
    bar("cap", (x - long / 2, y, .12), (x + long / 2, y, .12), .06, 1.16)
    for s in (-1, 1):
        bar("cap", (x - long / 2, y + s * .60, .30), (x + long / 2, y + s * .60, .30), .44, .06)
        bar("cap", (x + s * long / 2, y - .62, .30), (x + s * long / 2, y + .62, .30), .44, .06, UP)
        bar("post", (x + s * long * .32, y - .72, .05), (x + s * long * .32, y + .72, .05), .10, .16)
    for i, egg in enumerate(eggs):
        cx = x + (i - (len(eggs) - 1) / 2) * 1.12
        copy("litter", (cx, y, .15), i * math.pi / 2, size=1.08)
        o = bpy.data.objects[egg]
        points = [o.matrix_world @ v.co for v in o.data.vertices]
        mid = sum(points, Vector()) / len(points)
        o["part"] = "stock"
        o.matrix_world = Matrix.Translation((cx, y, .24 - min(p.z for p in points))) @ Matrix.Translation((-mid.x, -mid.y, 0)) @ o.matrix_world


def stock():
    """What waits for its turn, in straight rows."""
    T.PART = "stock"
    if STAGE == 1:
        for i in range(6):  # slabs of the crag for the next bed
            x, y = -2.4 + (i % 3) * 1.75, -8.4 + (i // 3) * 1.45
            copy(f"slab-{i + 1}", (x, y, .16), random.uniform(-.06, .06))
        for x in (-2.4, -.65, 1.1):
            for s in (-.4, .4):
                bar("post", (x + s, -9.0, .08), (x + s, -6.4, .08), .16, .18)
        timbers(5.6, -7.6, 4, 2, 4.0, .30, .26, "post")
        timbers(10.2, -4.4, 5, 3, 3.2, .42, .10, "cap")
        sheaves(8.2, 0.2, 4, 2)
    else:
        tray(-2.6, -7.6, ["nest-egg-1", "nest-egg-2", "nest-egg-3"])
        tray(1.6, -7.6, ["nest-egg-4", "nest-egg-5", "nest-egg-6"])
        sheaves(7.6, -.8, 4, 3)
        timbers(10.2, -5.2, 4, 2, 3.2, .42, .10, "cap")
        timbers(6.0, -7.4, 3, 1, 3.4, .30, .26, "post")


def job(x, y, z, to, frame, clip="Attack"):
    """A Smith at x, y who looks at `to`."""
    return x, y, z, math.degrees(math.atan2(to[0] - x, y - to[1])), clip, frame


def crew():
    """Everyone has a job."""
    walk = (*(CRANE @ Vector((7.5, .7, 0))).xy, .17, 270, "Walk", 8)
    on = lambda x, y, to, frame: job(x, y, min(top(x + a, y + b) for a in (-.2, 0, .2) for b in (-.2, 0, .2)) + .04, to, frame)  # noqa: E731
    if STAGE == 1:
        return [walk, on(1.15, 1.0, (-.2, .3), 11), job(-3.6, 1.6, DECKS["left"] + .08, (-1, 1.2), 14), job(-2.4, -5.2, 0, (-2.4, -7.0), 10), job(1.3, -5.2, 0, (1.1, -7.0), 16),
                job(5.4, -5.0, 0, (5.4, -6.6), 9), job(5.0, -2.3, 0, (3.6, -1.1), 12), job(6.7, .8, 0, (8.2, .8), 8, "Walk")]
    return [walk, on(1.25, .75, (-.3, .6), 11), job(-3.9, 2.1, DECKS["left"] + .08, (-1, 1.4), 14), job(3.7, 2.1, DECKS["right"] + .08, (1, 1.4), 10), job(-2.8, -5.5, 0, (-2.6, -7.6), 16),
            job(6.0, -5.0, 0, (6.0, -6.6), 9), job(5.9, .2, 0, (7.6, .2), 12), job(3.0, -5.3, 0, (6.6, -1.0), 8, "Walk")]


# ---------------------------------------------------------------- the pictures
def studio():
    """Light of the concept (../character/eyrie.py)."""
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device, s.cycles.samples = "CPU", max(16, int(40 * K))
    s.cycles.use_denoising, s.cycles.adaptive_threshold, s.cycles.max_bounces = True, .03, 6
    s.view_settings.view_transform = "Standard"
    s.render.film_transparent = True
    s.world = bpy.data.worlds.new("w")
    s.world.use_nodes = True
    sky = next(n for n in s.world.node_tree.nodes if n.type == "BACKGROUND")
    sun, cam = bpy.data.lights.new("sun", "SUN"), bpy.data.cameras.new("cam")
    so, co = bpy.data.objects.new("sun", sun), bpy.data.objects.new("cam", cam)
    for o in (so, co):
        bpy.context.collection.objects.link(o)
    s.camera = co
    return s, sky, sun, so, cam, co


def sizes():
    for name in ("SIZE", "BODY"):
        low, high = Vector((99, 99, 99)), Vector((-99, -99, -99))
        for o in bpy.data.objects:
            if o.type == "MESH" and o["part"] in ("body", "works")[:2 if name == "SIZE" else 1]:
                for v in o.data.vertices:
                    p = o.matrix_world @ v.co
                    low, high = Vector(map(min, low, p)), Vector(map(max, high, p))
        print(name, WHAT, *(round(v, 2) for v in (*low, *high)))


def main():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    building()
    random.seed(439)
    assert VIEWS == ["game"] or "game" not in VIEWS
    if STAGE < 3:
        T.PART = "works"
        works()
        bpy.context.view_layer.update()
        if any(v in ("game", "high", "rear") for v in VIEWS):
            crane()
        if VIEWS == ["game"]:
            stock()
        bpy.context.view_layer.update()
    s, sky, sun, so, cam, co = studio()
    if VIEWS != ["game"]:
        sizes()

    def shot(name, pitch, turn, target, dist, size):
        p, t = math.radians(pitch), math.radians(turn)
        co.location = Vector(target) + dist * Vector((math.sin(t) * math.cos(p), -math.cos(t) * math.cos(p), math.sin(p)))
        co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = (int(v * K) for v in size)
        s.render.filepath = f"{OUT}/{name}.png"
        bpy.ops.render.render(write_still=True)

    waits = [o for o in bpy.data.objects if o.type == "MESH" and o["part"] == "waits"]
    for o in waits:
        o.hide_render = True
    if VIEWS == ["game"]:
        sys.path.insert(0, str(HERE.parents[1] / "armory/solid"))
        import field
        S.JOBS = {STAGE: crew()}
        S.people()
        for i in range(len(S.JOBS[STAGE])):
            bpy.data.objects[f"smith{i}"].scale = (SMITH,) * 3
        field.battlefield((11.5, 15.0), (-2.0, -5.0), (-15.0, -14.5))
        s.render.film_transparent = False
        s.cycles.samples = max(16, int(64 * K))
        sky.inputs[0].default_value, sky.inputs[1].default_value = (.80, .88, 1, 1), .80
        sun.energy, sun.angle, sun.color = 2.6, math.radians(9), (1, .97, .93)
        so.rotation_euler = (math.radians(46), 0, math.radians(-42))
        cam.type, cam.angle = "PERSP", math.radians(54)
        shot("game", 38, 0, (0, 3.0, 0), 20 / math.tan(math.radians(27)), (2048, 1152))
        return
    sky.inputs[0].default_value, sky.inputs[1].default_value = (1, 1, 1, 1), .85
    sun.energy, sun.angle = 2.8, math.radians(18)
    cam.type = "ORTHO"
    for view in VIEWS:
        for o in bpy.data.objects:
            if o.type == "MESH" and o not in waits:
                o.hide_render = o["part"] == "crane" and view not in ("high", "rear") or o["part"] == "works" and view.startswith("flat")
        turn = {"front": 0, "left": 90, "back": 180, "right": 270, "high": 0, "rear": 180}[view.split("-")[-1]]
        so.rotation_euler = (math.radians(44), 0, math.radians(-30 + turn))
        if view in ("high", "rear"):
            cam.ortho_scale = 19.5
            shot(view, 38, turn, (-3.4, 0, 4.6), 60, (2048, 1536))
        else:
            flat = STAGE == 3 or view.startswith("flat")
            cam.ortho_scale = SCALE
            shot(view, 0 if flat else 30, turn, (0, 0, MIDDLE if flat else 3.0), 60, (2048, 2048))


if __name__ == "__main__":
    main()
