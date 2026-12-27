"""Carved stone behind the panels (T548): our own dwarves as worn reliefs in a gothic wall.

blender -b -P relief.py -- <scene> <out.png> <folder with the Poly Haven textures> [scale] [samples]
Scenes: sheet, frieze, well, hero, slab, frame, plaque. One unit is 100 px of the 1920x1080 mock-up; y goes down as on screen.
"""
import bmesh, bpy, math, os, sys
from mathutils import Matrix

SCENE, OUT, TEX, *REST = sys.argv[sys.argv.index('--') + 1:]
SCALE = float(REST[0]) if REST else 2
SAMPLES = int(REST[1]) if len(REST) > 1 else 64
MEDIA = os.path.expanduser('~/Projects/warlords-media/art/dwarves/')
CLIP = {'king': ('dwarf-lord/animation/idle-lean/v001/IdleLean.glb', .5), 'lord': ('dwarf-lord/animation/idle/v001/Idle.glb', .1),
        'rune': ('runelord/animation/idle/v002/Idle.glb', .1), 'mourner': ('runelord/animation/idle-rune/v002/IdleRune.glb', .5),
        'smith': ('dwarven-smith/animation/attack/v001/Attack.glb', .3)}
SIZE = {'sheet': (1208, 772), 'frieze': (558, 74), 'well': (534, 150), 'hero': (430, 224), 'slab': (558, 640), 'frame': (160, 160), 'plaque': (300, 46)}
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


WALL = lambda dark=1.0: material('wall', 'large_sandstone_blocks_01', size=4.4, bump=.7, dark=dark)
CARVED = lambda dark=1.0, own=None: material('carved', 'cracked_concrete_wall', tint=(.25, .235, .21), size=2.2, bump=.35, dark=dark, own=own)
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
    s = tall / 100 / 1.4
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


def light(kind, energy, rotation, colour, angle=.2):
    d = bpy.data.lights.new(kind, 'SUN'); d.energy, d.angle, d.color = energy, angle, colour
    o = bpy.data.objects.new(kind, d); o.rotation_euler = rotation; put(o)


if SCENE == 'sheet':
    stone, gold = CARVED(), GOLD()
    # The hero stands in the tall niche (x 577); a king watches at each side, behind the numbers and the bag
    holes = [arch(577, 16, 800, 330), arch(157, 60, 740, 236), arch(1022, 60, 740, 236)]
    wall(holes, .34)
    for o in holes:
        mould(o, stone, .06); mould([(x * 1, z) for x, z in o], stone, .025, -.2)
    halo(577, 150, 104, .30, gold, 40)
    for x, flip in ((157, True), (1022, False)):
        halo(x, 200, 78, .26, gold)
        figure('king', x + (10 if flip else -10), 735, 560, .22, .9, flip)
elif SCENE == 'frieze':
    stone, gold = CARVED(1.5), GOLD()
    step = 558 / 9
    holes = [arch(step * (i + .5), 5, 90, step * .82, 8) for i in range(9)]
    wall(holes, .2)
    for i, o in enumerate(holes):
        mould(o, gold if i == 4 else stone, .018)
        if i != 4:
            figure(['lord', 'king', 'rune', 'smith'][i if i < 4 else 8 - i], step * (i + .5), 76, 52, .12, 1.7, i < 4)
elif SCENE == 'well':
    stone, gold = CARVED(), GOLD()
    holes = [arch(x, 8, 170, 92, 10) for x in (300, 392, 484)]
    wall(holes, .24)
    for o in holes:
        mould(o, stone, .025)
    halo(392, 46, 20, .2, gold, 20)
    for who, x, flip in (('smith', 300, True), ('king', 386, False), ('rune', 484, False)):
        figure(who, x, 152, 108, .14, 1, flip)
elif SCENE == 'hero':
    stone, gold = CARVED(), GOLD()
    holes = [arch(352, 8, 260, 128, 12), arch(232, 30, 260, 96, 10)]
    wall(holes, .26)
    for o in holes:
        mould(o, stone, .032)
    halo(352, 74, 32, .22, gold, 24)
    figure('rune', 352, 226, 172, .16, 1, True)
    figure('mourner', 238, 226, 132, .16)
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
