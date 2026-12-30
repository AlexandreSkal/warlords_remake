"""Carved stone behind the panels (T548): our own dwarves as worn reliefs in a gothic wall.

blender -b -P relief.py -- <scene> <out.png> <folder with the Poly Haven textures> [scale] [samples]
A scene of another civilization has its look in front: humans-lion/sheet, humans-rose/sheet, humans-cloth/sheet (T607);
orcs-sun/sheet, orcs-skull/sheet, orcs-palisade/sheet (T693), which are in relief_orcs.py and need no folder of textures: give -.
Scenes: sheet, game-sheet (as wide as in the match, without the bag; T554), frieze, well, hero, army, slab, frame, plaque. One unit is 100 px of the 1920x1080 mock-up; y goes down as on screen.
"""
import bmesh, bpy, math, os, sys
import numpy as np
from mathutils import Matrix

SCENE, OUT, TEX, *REST = sys.argv[sys.argv.index('--') + 1:]
LOOK, SCENE = SCENE.split('/') if '/' in SCENE else ('dwarves', SCENE)
RACE, _, MOTIF = LOOK.partition('-')
HUMANS = RACE == 'humans'
SCALE = float(REST[0]) if REST else 2
SAMPLES = int(REST[1]) if len(REST) > 1 else 64
MEDIA = os.path.expanduser('~/Projects/warlords-media/art/')
CLIP = {'king': ('dwarves/dwarf-lord/animation/idle-lean/v001/IdleLean.glb', .5), 'squire': ('humans/squire/animation/idle/v001/Idle.glb', .3)}
TALL = {'king': 1.4, 'squire': 1.75}
SIZE = {'sheet': (1208, 772), 'game-sheet': (860, 772), 'frieze': (558, 74), 'well': (534, 150), 'hero': (430, 224), 'army': (370, 200), 'slab': (558, 640), 'frame': (160, 160), 'plaque': (300, 46)}
w, h = SIZE[SCENE]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
put = scene.collection.objects.link
X, Z = lambda x: (x - w / 2) / 100, lambda y: (h / 2 - y) / 100


def material(name, texture=None, tint=(.30, .285, .26), size=4.0, bump=.6, dark=1.0, metal=None, own=None):
    """Stone from a texture without most of its colour, darker in the recesses; or worn metal."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    n, link = t.nodes, t.links.new
    bsdf = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
    pos = n.new('ShaderNodeNewGeometry')
    scale = n.new('ShaderNodeVectorMath'); scale.operation = 'SCALE'; scale.inputs['Scale'].default_value = 1 / size
    apart, flat = n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeCombineXYZ')  # the picture is laid on from the front
    link(pos.outputs['Position'], apart.inputs[0]); link(apart.outputs[0], flat.inputs[0]); link(apart.outputs[2], flat.inputs[1])
    link(flat.outputs[0], scale.inputs[0])

    def picture(kind, colour):
        x = n.new('ShaderNodeTexImage')
        x.image = bpy.data.images.load(f'{TEX}/{texture}-{kind}.jpg', check_existing=True)
        x.image.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'
        link(scale.outputs[0], x.inputs[0])
        return x

    ao = n.new('ShaderNodeAmbientOcclusion'); ao.samples = 8; ao.inputs['Distance'].default_value = .22
    deep = n.new('ShaderNodeMapRange'); deep.inputs[1].default_value = .25; deep.inputs[2].default_value = .95; deep.inputs[3].default_value = .12
    link(ao.outputs['AO'], deep.inputs[0])
    if metal is None:
        grey = n.new('ShaderNodeHueSaturation'); grey.inputs['Saturation'].default_value = .32
        link(picture('Diffuse', True).outputs[0], grey.inputs['Color'])
        base = n.new('ShaderNodeMix'); base.data_type = 'RGBA'; base.blend_type = 'MULTIPLY'; base.inputs[0].default_value = 1
        link(grey.outputs[0], base.inputs[6]); base.inputs[7].default_value = [c * 2.2 * dark for c in tint] + [1]
        colour = base.outputs[2]
        bsdf.inputs['Roughness'].default_value = .85
    else:
        ramp = n.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = .34, .66
        ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = [*metal[0], 1], [*metal[1], 1]
        link(picture('Diffuse', True).outputs[0], ramp.inputs[0])
        colour = ramp.outputs[0]
        bsdf.inputs['Metallic'].default_value, bsdf.inputs['Roughness'].default_value = .75, .48
    soot = n.new('ShaderNodeMix'); soot.data_type = 'RGBA'; soot.blend_type = 'MULTIPLY'; soot.inputs[0].default_value = 1
    link(colour, soot.inputs[6]); link(deep.outputs[0], soot.inputs[7])
    link(soot.outputs[2], bsdf.inputs['Base Color'])
    high = n.new('ShaderNodeBump'); high.inputs['Strength'].default_value = bump; high.inputs['Distance'].default_value = .05
    link(picture('Displacement', False).outputs[0], high.inputs['Height'])
    if own:  # the folds, hair and face of the unit's own normal map
        x, folds = n.new('ShaderNodeTexImage'), n.new('ShaderNodeNormalMap')
        x.image, folds.inputs['Strength'].default_value = own, 1.4
        link(x.outputs[0], folds.inputs['Color']); link(folds.outputs[0], high.inputs['Normal'])
    link(high.outputs[0], bsdf.inputs['Normal'])
    return m


PALE = dict(tint=(.50, .455, .375)) if HUMANS else {}  # the plastered limestone of the Palace
WALL = lambda dark=1.0: material('wall', 'large_sandstone_blocks_01', size=4.4, bump=.7, dark=dark, **PALE)
CARVED = lambda dark=1.0, own=None: material('carved', 'cracked_concrete_wall', tint=(.46, .42, .35) if HUMANS else (.25, .235, .21), size=2.2, bump=.35, dark=dark, own=own)
GOLD = lambda: material('gold', 'cracked_concrete_wall', size=1.2, bump=.9, metal=((.085, .075, .06), (.56, .37, .12)))
BRASS = lambda: material('gold', 'cracked_concrete_wall', size=2.5, bump=.25, metal=((.42, .29, .11), (.66, .47, .19)))
IRON = lambda: material('iron', 'cracked_concrete_wall', size=.9, bump=.6, metal=((.06, .053, .045), (.20, .17, .13)))


def curve(name, splines, mat, depth=0, y=0, bevel=0, fill=False, closed=True):
    c = bpy.data.curves.new(name, 'CURVE')
    c.dimensions, c.fill_mode = ('2D', 'BOTH') if fill else ('3D', 'FULL')
    c.extrude, c.bevel_depth, c.bevel_resolution = depth, bevel, 3
    for points in splines:
        s = c.splines.new('POLY'); s.points.add(len(points) - 1); s.use_cyclic_u = closed
        for p, (x, z) in zip(s.points, points):
            p.co = (x, z, 0, 1)
    c.materials.append(mat)
    o = bpy.data.objects.new(name, c)
    o.matrix_world = Matrix.Translation((0, y, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    put(o)
    return o


def arch(cx, top, bottom, wide, n=14):
    """Outline of a pointed arch, in screen px: two arcs that meet at the top."""
    r, half = wide, wide / 2
    spring = top + r * math.sin(math.acos(.5))
    left = [(cx + half - r * math.cos(a), spring - r * math.sin(a)) for a in [math.acos(.5) * i / n for i in range(n + 1)]]
    right = [(2 * cx - x, y) for x, y in reversed(left[:-1])]
    return [(X(x), Z(y)) for x, y in [(cx - half, bottom), *left, *right, (cx + half, bottom)]]


def wall(holes, back, front=0, mat=None):
    """A slab with arches cut out, their moulding, and the plain stone at the back of them."""
    mat = mat or WALL()
    m = .6
    curve('wall', [[(X(0) - m, Z(h) - m), (X(w) + m, Z(h) - m), (X(w) + m, Z(0) + m), (X(0) - m, Z(0) + m)], *holes], mat, depth=.12, y=front, bevel=.02, fill=True)
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, back, 0), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(mat)


def mould(outline, mat, size=.05, y=-.13):
    curve('mould', [outline], mat, bevel=size, y=y, closed=False)


def figure(who, x, foot, tall, y, dark=1.0, flip=False, flat=.42, turn=0):
    """One of our dwarves in its pose, pressed flat against the wall."""
    path, moment = CLIP[who]
    old, acts = set(bpy.data.objects), set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=MEDIA + path)
    new = [o for o in bpy.data.objects if o not in old]
    end = max([a.frame_range[1] for a in bpy.data.actions if a not in acts] or [1])
    scene.frame_set(int(end * moment))
    graph = bpy.context.evaluated_depsgraph_get()
    s = tall / 100 / TALL[who]
    # its normal map is the picture that feeds a normal map node
    own = next((link.from_node.image for m in bpy.data.materials if m.node_tree and m.name not in ('wall', 'carved', 'gold')
                for link in m.node_tree.links if link.to_node.type == 'NORMAL_MAP' and link.from_node.type == 'TEX_IMAGE'
                and any(slot.material == m for o in new for slot in o.material_slots)), None)
    mat = CARVED(dark, own)
    for o in [o for o in new if o.type == 'MESH' and not o.name.startswith('Icosphere')]:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(graph), preserve_all_data_layers=True, depsgraph=graph)
        me.transform(Matrix.Translation((X(x), y, Z(foot))) @ Matrix.Diagonal((-s if flip else s, s * flat, s, 1)) @ Matrix.Rotation(turn, 4, 'Z') @ o.matrix_world)
        if flip:
            me.flip_normals()
        me.materials.clear(); me.materials.append(mat)
        me.polygons.foreach_set('material_index', [0] * len(me.polygons))
        b = bmesh.new(); b.from_mesh(me)
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0004); b.to_mesh(me); b.free()
        me.shade_smooth()
        f = bpy.data.objects.new(who, me); put(f)
        sub = f.modifiers.new('s', 'SUBSURF'); sub.levels = sub.render_levels = 1
    for o in new:
        bpy.data.objects.remove(o)


def halo(x, y, r, depth, mat, rays=28):
    ring = lambda q: [(X(x + q * math.cos(a)), Z(y + q * math.sin(a))) for a in [math.tau * i / 72 for i in range(72)]]
    curve('disc', [ring(r)], mat, depth=.01, y=depth, fill=True)
    curve('ring', [ring(r)], mat, bevel=.022 * r / 60, y=depth - .02)
    curve('ring', [ring(r * .8)], mat, bevel=.010 * r / 60, y=depth - .02)
    beams = []
    for i in range(rays):
        a, d, far = math.tau * i / rays, math.pi / rays * .5, r * (1.42 if i % 2 else 1.22)
        beams.append([(X(x + q * math.cos(b)), Z(y + q * math.sin(b))) for q, b in ((r * 1.05, a - d), (far, a), (r * 1.05, a + d))])
    curve('rays', beams, mat, depth=.012, y=depth, fill=True)


def portal(x, top, bottom, wide, sun):
    """A gate cut deeper in three steps, with the sun of worn gold at its end."""
    stone, gold = CARVED(), GOLD()
    steps = [arch(x, top + 13 * i, bottom, wide - 26 * i, 12) for i in range(3)]
    for i, o in enumerate(steps):
        wall([o], .3 + .14 * i if i == 2 else 9, .14 * i)
        mould(o, stone, .03, .14 * i - .13)
    halo(x, sun, wide * .2, .5, gold, 28)


def round_arch(cx, top, bottom, wide, n=24):
    """Outline of a round arch, in screen px."""
    half = wide / 2
    bow = [(cx - half * math.cos(math.pi * i / n), top + half - half * math.sin(math.pi * i / n)) for i in range(n + 1)]
    return [(X(x), Z(y)) for x, y in [(cx - half, bottom), *bow, (cx + half, bottom)]]


def lion(x, y, tall, depth, mat, relief=.09, flip=False):
    """The rearing lion of the banners, swollen out of the wall."""
    picture = bpy.data.images.load(f'{TEX}/lion.png', check_existing=True)
    a = np.empty(picture.size[0] * picture.size[1] * 4, np.float32); picture.pixels.foreach_get(a)
    a = a.reshape(picture.size[1], picture.size[0], 4)[1::3, 1::3, 0]
    if flip:
        a = a[:, ::-1]
    flat = a
    for _ in range(5):  # soft edges first, then a swollen middle
        flat = sum(np.roll(flat, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9
    deep = a
    for _ in range(60):
        deep = sum(np.roll(deep, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9
    n, m = a.shape
    high = flat * (.45 + .55 * np.clip(deep, 0, 1) ** 2) * relief * tall / 100
    step = tall / n / 100
    points = [(X(x) + (j - m / 2) * step, depth - high[i, j], Z(y) + (i - n / 2) * step) for i in range(n) for j in range(m)]
    keep = flat > .3
    faces = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1) if keep[i, j]]
    me = bpy.data.meshes.new('lion'); me.from_pydata(points, [], faces); me.materials.append(mat); me.shade_smooth()
    put(bpy.data.objects.new('lion', me))


def plain(name, colour, rough=.9, bump=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes
    b = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = [*colour, 1], rough
    if bump:  # the threads of a cloth
        noise, high = n.new('ShaderNodeTexNoise'), n.new('ShaderNodeBump')
        noise.inputs['Scale'].default_value = 24; high.inputs['Strength'].default_value = bump
        m.node_tree.links.new(noise.outputs[0], high.inputs['Height']); m.node_tree.links.new(high.outputs[0], b.inputs['Normal'])
    return m


BLUE = lambda: plain('cloth', (.030, .085, .235), bump=.25)


def column(x, top, bottom, r, y, stone, gold):
    """A round shaft with a gilded head and a foot, as at the gate of the Palace."""
    def turned(profile, mat):
        n, k = 32, len(profile)
        points = [(X(x) + q / 100 * math.cos(math.tau * i / n), y + q / 100 * math.sin(math.tau * i / n), Z(v)) for v, q in profile for i in range(n)]
        me = bpy.data.meshes.new('column')
        me.from_pydata(points, [], [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(k - 1) for i in range(n)])
        me.materials.append(mat); me.shade_smooth(); put(bpy.data.objects.new('column', me))
    turned([(top + r * 1.6, r), (bottom, r * 1.08)], stone)
    turned([(top, 0), (top, r * 1.7), (top + r * .5, r * 1.7), (top + r * .7, r * 1.35), (top + r * 1.5, r * 1.02), (top + r * 1.6, r * 1.2), (top + r * 1.9, r * 1.2), (top + r * 2, r)], gold)


def rose(x, y, r, depth, stone, gold):
    """The round window of the Cathedral: twelve petals of blue glass round a small one."""
    ring = lambda a, b, q: [(X(a + q * math.cos(t)), Z(b + q * math.sin(t))) for t in [math.tau * i / 40 for i in range(40)]]
    glass = plain('glass', (.035, .10, .27), .18)
    curve('glass', [ring(x, y, r)], glass, depth=.005, y=depth + .10, fill=True)
    holes = [ring(x, y, r * .2)]
    for i in range(12):
        t = math.tau * i / 12
        holes.append([(X(x + q * math.cos(b)), Z(y + q * math.sin(b))) for q, b in
                      [(r * .30, t), (r * .62, t - .17), (r * .76, t - .19), (r * .85, t - .12), (r * .88, t), (r * .85, t + .12), (r * .76, t + .19), (r * .62, t + .17)]])
    curve('tracery', [ring(x, y, r), *holes], stone, depth=.05, y=depth, bevel=.012, fill=True)
    for q in (r, r * .24):
        curve('ring', [ring(x, y, q)], gold, bevel=.03 * r / 70, y=depth - .05)


def cloth(x, top, wide, tall, depth, gold):
    """A blue banner that hangs in soft folds, with a gilded lion."""
    n, m, me = 60, 40, bpy.data.meshes.new('cloth')
    spot = lambda i, j: (X(x) + (j / m - .5) * wide / 100, depth - .03 * math.sin(j / m * math.pi * 5 + i * .03) * (.35 + .65 * i / n) - .02,
                         Z(top + i / n * (tall - (.18 * tall * abs(j / m - .5) * 2))))
    me.from_pydata([spot(i, j) for i in range(n + 1) for j in range(m + 1)], [],
                   [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)])
    me.materials.append(BLUE()); me.shade_smooth(); put(bpy.data.objects.new('cloth', me))
    curve('hem', [[(p[0], p[2]) for p in [spot(i, 0) for i in range(n + 1)] + [spot(n, j) for j in range(m + 1)] + [spot(i, m) for i in range(n, -1, -1)]]], gold, bevel=.014 * wide / 100, y=depth - .05, closed=False)
    curve('rod', [[(X(x - wide * .56), Z(top)), (X(x + wide * .56), Z(top))]], gold, bevel=.035 * wide / 100, y=depth - .05, closed=False)
    lion(x, top + tall * .42, wide * .72, depth - .07, gold, .05)


def gate(x, top, bottom, wide, high):
    """The motif of the Humans: a round gate between two columns, with the lion, the window or the banner in it."""
    stone, gold = CARVED(), GOLD()
    inner = round_arch(x, top + 12, bottom, wide - 24)
    wall([round_arch(x, top, bottom, wide)], 9, 0)
    wall([inner], .30, .13)
    mould(round_arch(x, top, bottom, wide), stone, .045 * wide / 150)
    mould(inner, gold, .018 * wide / 150, .0)
    for side in (-1, 1):
        column(x + side * wide * .56, top + wide * .46, bottom, wide * .05, -.12, stone, gold)
    if MOTIF == 'lion':
        lion(x, high, wide * .68, .29, gold, .11)
    elif MOTIF == 'rose':
        rose(x, high - wide * .04, wide * .36, .24, stone, gold)
    else:
        cloth(x, top + wide * .2, wide * .52, bottom - top - wide * .16 if bottom - top < wide * 1.5 else wide * 1.15, .22, gold)


def light(kind, energy, rotation, colour, angle=.2):
    d = bpy.data.lights.new(kind, 'SUN'); d.energy, d.angle, d.color = energy, angle, colour
    o = bpy.data.objects.new(kind, d); o.rotation_euler = rotation; put(o)


if RACE == 'orcs':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import relief_orcs
    relief_orcs.draw(MOTIF, SCENE, w, h)
elif HUMANS and SCENE in ('sheet', 'game-sheet'):
    stone, gold = CARVED(), GOLD()
    middle, guards = (577, ((157, False), (1022, True))) if SCENE == 'sheet' else (587, ((163, False),))
    holes = [round_arch(middle, 22, 800, 330), *(round_arch(x, 90, 748, 224) for x, _ in guards)]
    wall(holes, .34)
    for i, o in enumerate(holes):
        mould(o, stone, .06); mould(o, gold, .018, -.19)
    for x in (middle - 182, middle + 182):
        column(x, 176, 800, 13, -.12, stone, gold)
    if MOTIF == 'lion':
        lion(middle, 190, 262, .33, gold, .09)
    elif MOTIF == 'rose':
        rose(middle, 178, 128, .24, stone, gold)
    else:
        cloth(middle, 60, 236, 560, .30, gold)
    for x, flip in guards:
        figure('squire', x, 742, 560, .20, .95, flip)
elif HUMANS and SCENE == 'frieze':  # round arches between small columns, the lion behind the title
    stone, gold = CARVED(), GOLD()
    step = 558 / 9
    holes = [round_arch(step * (i + .5), 12, 90, step * .74) for i in range(9) if abs(i - 4) > 1] + [round_arch(279, -36, 90, step * 2.6)]
    wall(holes, .3)
    for o in holes:
        mould(o, stone, .018)
    for i in (0, 1, 2, 3, 6, 7, 8, 9):
        column(step * i, 26, 90, 4, -.12, stone, gold)
    if MOTIF == 'rose':
        rose(279, 40, 44, .2, stone, gold)
    else:
        if MOTIF == 'cloth':
            curve('field', [[(X(a), Z(b)) for a, b in ((204, -4), (354, -4), (354, 90), (204, 90))]], BLUE(), depth=.005, y=.27, fill=True)
        lion(279, 36, 74, .26, gold, .1)
elif HUMANS and SCENE in ('well', 'hero', 'army'):
    x, top, wide, high = {'well': (440, 8, 150, 82), 'hero': (346, 10, 150, 88), 'army': (292, 10, 136, 80)}[SCENE]
    gate(x, top, h + 40, wide, high)
elif HUMANS and SCENE == 'frame':
    iron, gold = IRON(), BRASS()
    box = lambda i: [(X(i), Z(i)), (X(w - i), Z(i)), (X(w - i), Z(h - i)), (X(i), Z(h - i))]
    ring = lambda a, b, q: [(X(a + q * math.cos(t)), Z(b + q * math.sin(t))) for t in [math.tau * i / 40 for i in range(40)]]
    curve('body', [box(0), box(12)], iron, depth=.03, fill=True, bevel=.012)
    curve('out', [box(2.5)], gold, bevel=.016, y=-.05)
    curve('line', [box(10)], gold, bevel=.020, y=-.05)
    for a in (13, w - 13):
        for b in (13, h - 13):  # a round boss with four leaves on each corner
            curve('boss', [ring(a, b, 12)], iron, depth=.05, y=-.04, bevel=.014, fill=True)
            curve('rim', [ring(a, b, 11)], gold, bevel=.018, y=-.11)
            for i in range(4):
                t = math.tau * i / 4
                curve('leaf', [ring(a + 4.6 * math.cos(t), b + 4.6 * math.sin(t), 2.6)], gold, depth=.02, y=-.11, bevel=.012, fill=True)
elif SCENE in ('sheet', 'game-sheet'):
    stone, gold = CARVED(), GOLD()
    # The hero stands in the tall niche; a king watches at each side, behind the numbers and the bag
    middle, kings = (577, ((157, True), (1022, False))) if SCENE == 'sheet' else (587, ((163, True),))
    holes = [arch(middle, 16, 800, 330), *(arch(x, 60, 740, 236) for x, _ in kings)]
    wall(holes, .34)
    for o in holes:
        mould(o, stone, .06); mould([(x * 1, z) for x, z in o], stone, .025, -.2)
    halo(middle, 150, 104, .30, gold, 40)
    for x, flip in kings:
        halo(x, 200, 78, .26, gold)
        figure('king', x + (10 if flip else -10), 735, 560, .22, .9, flip)
elif SCENE == 'frieze':  # a row of empty arches; the sun comes up behind the title
    stone, gold = CARVED(), GOLD()
    step = 558 / 9
    holes = [arch(step * (i + .5), 5, 90, step * .82, 8) for i in range(9) if abs(i - 4) > 1] + [arch(279, -34, 90, step * 2.7, 16)]
    wall(holes, .3)
    for o in holes:
        mould(o, stone, .018)
    halo(279, 66, 46, .2, gold, 36)
elif SCENE in ('well', 'hero', 'army'):  # the portal with the sun, at the right, away from the words
    x, top, wide, sun = {'well': (440, 6, 150, 60), 'hero': (346, 8, 150, 78), 'army': (292, 8, 136, 74)}[SCENE]
    portal(x, top, h + 40, wide, sun)
elif SCENE == 'slab':
    wall([], .3)
elif SCENE == 'frame':
    iron, gold = IRON(), BRASS()
    box = lambda i: [(X(i), Z(i)), (X(w - i), Z(i)), (X(w - i), Z(h - i)), (X(i), Z(h - i))]
    curve('body', [box(0), box(13)], iron, depth=.03, fill=True, bevel=.012)
    curve('out', [box(3)], iron, bevel=.028, y=-.05)
    curve('line', [box(11)], gold, bevel=.017, y=-.05)
    for sx in (0, 1):
        for sz in (0, 1):
            q = lambda points: [(X(w - x if sx else x), Z(h - y if sz else y)) for x, y in points]
            curve('corner', [q([(0, 0), (40, 0), (34, 9), (25, 13), (22, 19), (30, 30), (19, 22), (13, 25), (9, 34), (0, 40)])], iron, depth=.05, y=-.03, bevel=.014, fill=True)
            curve('leaf', [q([(5, 34), (8, 21), (14, 14), (21, 8), (34, 5)])], gold, bevel=.012, y=-.1, closed=False)
            curve('stem', [q([(6, 6), (22, 22)])], gold, bevel=.014, y=-.1, closed=False)
elif SCENE == 'plaque':
    iron, gold = IRON(), BRASS()
    shape = lambda i: [(X(x), Z(y)) for x, y in [(i * 1.6, 23), (18 + i * .4, 5 + i), (282 - i * .4, 5 + i), (300 - i * 1.6, 23), (282 - i * .4, 41 - i), (18 + i * .4, 41 - i)]]
    curve('back', [shape(1)], iron, depth=.05, bevel=.02, fill=True)
    curve('plate', [shape(5)], gold, depth=.03, y=-.07, bevel=.012, fill=True)
    curve('edge', [shape(4)], gold, bevel=.014, y=-.09)

light('key', 3.2, (math.radians(38), math.radians(-34), 0), (1, .93, .82), .12)
light('fill', .55, (math.radians(70), math.radians(35), 0), (.72, .82, 1), 1.2)
world = bpy.data.worlds.new('w'); scene.world = world; world.use_nodes = True
back = next(x for x in world.node_tree.nodes if x.type == 'BACKGROUND')
back.inputs[0].default_value, back.inputs[1].default_value = (.6, .62, .66, 1), .32
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(w, h) / 100
eye = bpy.data.objects.new('c', c); eye.location = (0, -10, 0); eye.rotation_euler = (math.pi / 2, 0, 0); put(eye); scene.camera = eye
r = scene.render
r.engine = 'CYCLES'
r.threads_mode, r.threads = 'FIXED', 14
scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.max_bounces = SAMPLES, True, 3
r.resolution_x, r.resolution_y = int(w * SCALE), int(h * SCALE)
r.film_transparent = SCENE in ('frame', 'plaque')
r.image_settings.file_format, r.image_settings.color_mode = 'PNG', 'RGBA'
scene.view_settings.view_transform = 'Standard'
try:  # the graphics card when Blender can use it
    p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'HIP'; p.get_devices()
    for d in p.devices:
        d.use = d.type == 'HIP'
    if any(d.use for d in p.devices):
        scene.cycles.device = 'GPU'
except (TypeError, KeyError) as error:
    print('CPU:', error)
r.filepath = os.path.abspath(OUT)
bpy.ops.render.render(write_still=True)
print('DONE', SCENE, scene.cycles.device)
