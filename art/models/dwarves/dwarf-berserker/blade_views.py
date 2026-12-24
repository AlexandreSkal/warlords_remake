"""Outer side, inner side and check-front of the forearm blade, built from its front picture (T222).

The image generator refuses the side with the spikes, so a plain solid is built with the
outline measured on concept/blade gear-blade.png (1254 px drawing) and the iron of that
picture. Depth is ours: an open guard round the outside of the forearm that closes into a
wedge below the fist. Drawing template only, not a game model.
  blender -b --factory-startup --python blade_views.py -- <front 1254 px.png> <out folder> [view ...]
Views: check-front, left (spikes), right (inner side), check-3q.
One unit = 100 px. Front looks to -Y, spikes to +X. SIZE=700 for a quick look.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector

front, out, *views = sys.argv[sys.argv.index('--') + 1:]
C, K = 627, 0.01
P = lambda x, y, d: Vector(((x - C) * K, d * K, (C - y) * K))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
src = bpy.data.images.load(front)
W, H = src.size
px = np.array(src.pixels[:], dtype=np.float32).reshape(H, W, 4)[::-1]


def material(name, box, tint, rough=0.5):
    """Iron from a crop of the front picture, mirrored both ways so that it tiles."""
    x0, y0, x1, y1 = box
    a = px[y0:y1, x0:x1]
    a = np.concatenate([a, a[:, ::-1]], 1)
    a = np.concatenate([a, a[::-1]], 0)
    im = bpy.data.images.new(name, a.shape[1], a.shape[0])
    im.pixels = a[::-1].ravel()
    im.pack()
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    bsdf = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Specular IOR Level'].default_value = 0.6
    co, mp = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (100 / im.size[0], 100 / im.size[0], 100 / im.size[1])
    t, mix = n.new('ShaderNodeTexImage'), n.new('ShaderNodeMixRGB')
    t.image, t.projection, t.projection_blend = im, 'BOX', 0.2
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Fac'].default_value = 1
    mix.inputs['Color2'].default_value = (*tint, 1)
    l.new(co.outputs['Object'], mp.inputs['Vector'])
    l.new(mp.outputs['Vector'], t.inputs['Vector'])
    l.new(t.outputs['Color'], mix.inputs['Color1'])
    col = mix.outputs['Color']

    def node(kind, **inputs):
        x = n.new('ShaderNode' + kind)
        for key, value in inputs.items():
            x.inputs[key].default_value = value
        return x

    def layer(col, fac, color, blend='MIX'):
        x = node('MixRGB', Color2=(*color, 1))
        x.blend_type = blend
        l.new(col, x.inputs['Color1'])
        l.new(fac, x.inputs['Fac'])
        return x.outputs['Color']

    def ramp(value, lo, hi, top):
        x = node('MapRange', **{'From Min': lo, 'From Max': hi, 'To Max': top})
        l.new(value, x.inputs['Value'])
        return x.outputs['Result']

    def noise(scale, detail=6):
        x = node('TexNoise', Scale=scale, Detail=detail)
        l.new(co.outputs['Object'], x.inputs['Vector'])
        return next(o for o in x.outputs if o.type == 'VALUE')

    # Soot clouds, rust stains and rubbed edges, as on the front picture.
    col = layer(col, ramp(noise(1.1), 0.45, 0.7, 0.55), (0.012, 0.012, 0.014))
    col = layer(col, ramp(noise(2.3, 10), 0.54, 0.72, 0.6), (0.115, 0.062, 0.036))
    bev, geo, dot = node('Bevel', Radius=0.05), n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    l.new(bev.outputs['Normal'], dot.inputs[0])
    l.new(geo.outputs['Normal'], dot.inputs[1])
    rub = n.new('ShaderNodeMath')
    rub.operation = 'MULTIPLY'
    l.new(ramp(dot.outputs['Value'], 0.995, 0.93, 1), rub.inputs[0])
    l.new(ramp(noise(5), 0.35, 0.6, 0.8), rub.inputs[1])
    col = layer(col, rub.outputs['Value'], (0.27, 0.22, 0.175))
    bump = node('Bump', Strength=0.25, Distance=0.05)
    l.new(noise(3.5, 3), bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    l.new(col, bsdf.inputs['Base Color'])
    return m


IRON = material('iron', (610, 440, 690, 680), (1.0, 0.97, 0.94))
RIM = material('rim', (610, 440, 690, 680), (2.4, 1.75, 1.3))
EDGE = material('edge', (561, 600, 584, 690), (1.15, 1.08, 1.0), 0.45)


def add(name, bm, mats):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    for m in mats:
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    return ob


def along(pts, n):
    """n points at even steps of length on a traced line."""
    q, fine = [pts[0]] + pts + [pts[-1]], []
    for a, b, c, d in zip(*(np.array(q[i:], float) for i in range(4))):  # Catmull-Rom through the traced points
        fine += [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                 for t in np.arange(0, 1, 0.125)]
    p = np.array(fine + [pts[-1]])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    t = np.linspace(0, s[-1], n)
    return np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]


N = 90
inner = along([(449, 163), (481, 230), (506, 290), (526, 350), (542, 410), (553, 470), (560, 560), (560, 620),
               (554, 710), (542, 800), (525, 890), (503, 980), (479, 1070), (452, 1160), (438, 1218)], N)
outer = along([(680, 33), (697, 80), (712, 135), (728, 210), (737, 290), (744, 380), (748, 470), (748, 590), (744, 650),
               (729, 740), (706, 830), (675, 920), (633, 1010), (575, 1100), (489, 1190), (442, 1222)], N)
half = lambda y: float(np.interp(y, (163, 300, 420, 540, 700, 900, 1100, 1218), (108, 98, 82, 62, 36, 25, 14, 2)))
step = lambda a, b, y: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (y - a) / (b - a))))

# Each ring runs over the front face, round the back, along the other face and back through the channel.
bm, rings = bmesh.new(), []
for a, b in zip(inner, outer):
    y = a[1]
    t, wall = half(y), 17
    shut = step(300, 490, y)              # 0 open guard, 1 solid blade
    lip = t + (1.2 - t) * step(380, 640, y)  # half thickness at the inner edge
    ring = [(0, lip), (0.18, max(lip, t * 0.96)), (0.45, t)]
    ring += [(0.45 + 0.55 * math.sin(math.radians(q)), t * math.cos(math.radians(q))) for q in range(15, 91, 15)]
    ring += [(u, -d) for u, d in ring[-2::-1]]
    t2, deep = max(lip - wall, lip * 0.3), 1 - shut
    cut = [(0.004, t2), (0.45 * deep + 0.004, t2)]
    cut += [((0.45 + 0.4 * math.sin(math.radians(q))) * deep + 0.004, t2 * math.cos(math.radians(q))) for q in (30, 60, 90)]
    ring += [(u, -d) for u, d in cut] + [(u, d) for u, d in cut[-2::-1]]
    rings.append([bm.verts.new(P(*(a + (b - a) * u), -d)) for u, d in ring])
n, face = len(rings[0]), 17
for i, (r0, r1) in enumerate(zip(rings, rings[1:])):
    for j in range(n):
        f = bm.faces.new((r0[j], r0[(j + 1) % n], r1[(j + 1) % n], r1[j]))
        if j in (face - 1, n - 1):
            f.material_index = 1 if inner[i][1] < 470 else 2
        elif j in (0, face - 2) and inner[i][1] > 455 or j >= face and inner[i][1] > 470:
            f.material_index = 2
bm.faces.new(rings[-1])
r, m = rings[0], n - face  # upper rim between the outer and the inner wall
for j in range(face - 1):
    k = lambda q: r[(n - 1 - round(q * (m - 1) / (face - 1)))]
    v = list(dict.fromkeys((r[j], r[j + 1], k(j + 1), k(j))))
    if len(v) > 2:
        bm.faces.new(v).material_index = 1
ob = add('blade', bm, [IRON, RIM, EDGE])
split = ob.modifiers.new('e', 'EDGE_SPLIT')
split.split_angle = math.radians(38)


def lathe(name, base, axis, profile, mat):
    """Round piece: profile of (distance along the axis, radius) in px."""
    axis = Vector(axis).normalized()
    s = axis.orthogonal().normalized()
    t, bm, last = axis.cross(s), bmesh.new(), None
    for d, rad in profile:
        ring = [bm.verts.new(base + (axis * d + (s * math.cos(a) + t * math.sin(a)) * max(rad, 0.3)) * K)
                for a in np.linspace(0, 2 * math.pi, 49)[:-1]]
        if last:
            for i in range(48):
                bm.faces.new((last[i], last[(i + 1) % 48], ring[(i + 1) % 48], ring[i]))
        last = ring
    bm.faces.new(last)
    add(name, bm, [mat])


for x, y, tip in ((730, 197, 88), (744, 366, 88), (752, 537, 80)):
    a = (1, 0, 0.12)
    lathe('collar', P(x - 14, y, 0), a, [(0, 50), (2, 60), (8, 63), (16, 63), (22, 60), (25, 52)], RIM)
    lathe('spike', P(x, y, 0), a, [(0, 47), (tip * 0.7, 21)], IRON)
    lathe('tip', P(x, y, 0), a, [(tip * 0.7, 21), (tip - 12, 10), (tip - 5, 7), (tip - 1, 3), (tip, 0)], RIM)
for x, y, depth, turn in ((510, 162, 105, 0), (664, 80, 72, 0.9)):
    for s in (-1, 1):
        lathe('rivet', P(x, y, s * depth), (turn, s, 0),
              [(20 * math.sin(q), 20 * math.cos(q)) for q in np.linspace(0, math.pi / 2, 8)], RIM)

# Flat light, white background.
scene.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
for kind in ('OPTIX', 'CUDA', 'HIP'):
    try:
        prefs.compute_device_type = kind
    except TypeError:
        continue
    prefs.get_devices()
    if any(d.type == kind for d in prefs.devices):
        for d in prefs.devices:
            d.use = d.type == kind
        scene.cycles.device = 'GPU'
        break
scene.cycles.samples, scene.cycles.use_denoising = 32, True
scene.view_settings.view_transform = 'Standard'
world = scene.world = bpy.data.worlds.new('w')
world.use_nodes = True
next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND').inputs['Color'].default_value = (0.55, 0.55, 0.55, 1)
scene.render.film_transparent = True
scene.render.image_settings.color_mode = 'RGBA'
scene.render.resolution_x = scene.render.resolution_y = int(os.environ.get('SIZE', 2048))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
cam.data.type, cam.data.ortho_scale = 'ORTHO', 1254 * K
scene.collection.objects.link(cam)
scene.camera = cam
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy, sun.data.angle = 2.6, math.radians(25)
sun.parent, sun.rotation_euler = cam, (math.radians(-38), math.radians(-28), 0)
scene.collection.objects.link(sun)
for name, a in (('check-front', 0), ('left', 90), ('right', -90), ('check-3q', -50)):
    if views and name not in views:
        continue
    a = math.radians(a)
    cam.location = (30 * math.sin(a), -30 * math.cos(a), 0)
    cam.rotation_euler = (math.pi / 2, 0, a)
    scene.render.filepath = f'{out}/{name}.png'
    bpy.ops.render.render(write_still=True)
