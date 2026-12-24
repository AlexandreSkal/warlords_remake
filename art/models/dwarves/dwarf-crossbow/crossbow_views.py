"""Side, back and check-front pictures of the crossbow, built from its front picture (T198).

The image generator refuses side views of weapons, so a plain solid is built with
the outline measured on concept/crossbow gear-crossbow.png (1254 px drawing) and
the wood and iron of that picture. Drawing template only, not a game model.
  blender -b --factory-startup --python crossbow_views.py -- <front 1254 px.png> <out folder> [view ...]
Views: check-front, left, back (all without a name). The right side is the left one mirrored. SIZE=700 for a quick look.
One unit = 100 px. Front (top face of the stock) looks to -Y, stirrup up.
"""
import math, os, sys
import bpy, bmesh
import numpy as np

front, out, *views = sys.argv[sys.argv.index('--') + 1:]
CX, CY, K = 626.5, 627, 0.01
P = lambda x, y, d: ((x - CX) * K, d * K, (CY - y) * K)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
src = bpy.data.images.load(front)
W, H = src.size
px = np.array(src.pixels[:], dtype=np.float32).reshape(H, W, 4)[::-1]


def patch(name, x0, y0, x1, y1):
    """Crop of the front picture, mirrored both ways so that it tiles."""
    a = px[y0:y1, x0:x1]
    a = np.concatenate([a, a[:, ::-1]], 1)
    a = np.concatenate([a, a[::-1]], 0)
    im = bpy.data.images.new(name, a.shape[1], a.shape[0])
    im.pixels = a[::-1].ravel()
    im.pack()
    return im


def material(name, im, rough, spec, tint):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    bsdf = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Specular IOR Level'].default_value = spec
    co = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (100 / im.size[0], 100 / im.size[0], 100 / im.size[1])
    t = n.new('ShaderNodeTexImage')
    t.image, t.projection, t.projection_blend = im, 'BOX', 0.15
    l.new(co.outputs['Object'], mp.inputs['Vector'])
    l.new(mp.outputs['Vector'], t.inputs['Vector'])
    col = t.outputs['Color']
    mix = n.new('ShaderNodeMixRGB')
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Fac'].default_value = 1
    mix.inputs['Color2'].default_value = (*tint, 1)
    l.new(col, mix.inputs['Color1'])
    col = mix.outputs['Color']
    l.new(col, bsdf.inputs['Base Color'])
    return m


WOOD = material('wood', patch('wood', 648, 595, 692, 780), 0.7, 0.25, (0.92, 0.82, 0.68))
IRON = material('iron', patch('iron', 580, 235, 676, 275), 0.38, 0.9, (0.52, 0.47, 0.42))
ROPE = material('rope', patch('rope', 300, 418, 520, 432), 0.9, 0.1, (0.8, 0.75, 0.68))


def add(name, bm, mat, bevel=0.0, smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    me.materials.append(mat)
    if bevel:
        b = ob.modifiers.new('b', 'BEVEL')
        b.width, b.segments, b.angle_limit = bevel * K, 3, math.radians(40)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
        ob.modifiers.new('n', 'WEIGHTED_NORMAL')
    return ob


def prism(name, pts, d0, d1, mat, bevel):
    bm = bmesh.new()
    a = [bm.verts.new(P(x, y, d0)) for x, y in pts]
    b = [bm.verts.new(P(x, y, d1)) for x, y in pts]
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((a[i], b[i], b[j], a[j]))
    return add(name, bm, mat, bevel)


def tube(name, pts, r, mat, cyclic=False):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = '3D', r * K, 6, True
    s = cu.splines.new('POLY')
    s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts):
        p.co = (*P(*q), 1)
    s.use_cyclic_u = cyclic
    ob = bpy.data.objects.new(name, cu)
    cu.materials.append(mat)
    scene.collection.objects.link(ob)


def smooth(pts, n=6):
    """Catmull-Rom through the traced points."""
    q, res = [pts[0]] + pts + [pts[-1]], []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n):
            t = i / n
            res.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t
                                    + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return res + [pts[-1]]


def dome(name, x, y, d, r, squash, mat):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=r * K)
    for v in bm.verts:
        v.co.y *= squash
        v.co += type(v.co)(P(x, y, d))
    add(name, bm, mat)


# Stock: half width measured on the front, underside depth is ours.
rows = [(150, 81), (300, 80.5), (500, 76), (740, 72), (930, 70.5), (1000, 75), (1052, 81),
        (1100, 92), (1148, 106), (1172, 110), (1208, 110)]
under = lambda y: 62 + 98 * (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (y - 880) / 270)))
bm, last, c = bmesh.new(), None, 15
fine = [(138 + i, 76) for i in (0, 1, 3, 6, 9)]
for (y0, w0), (y1, w1) in zip(rows, rows[1:]):
    n = max(1, int((y1 - y0) / 12))
    fine += [(y0 + (y1 - y0) * i / n, w0 + (w1 - w0) * i / n) for i in range(n)]
for y, w in fine + [(1208 + i, 110 - i * i / 24) for i in (0, 4, 8, 11, 13, 14)]:
    m = min(y - 138, 1222 - y)  # rounded ends
    e = 14 - math.sqrt(196 - (14 - m) ** 2) if m < 14 else 0
    t, b = -65 + e, under(y) - e
    ring = [bm.verts.new(P(CX + sx, y, d)) for sx, d in
            [(-w + c, t), (w - c, t), (w, t + c), (w, b - c), (w - c, b), (-w + c, b), (-w, b - c), (-w, t + c)]]
    if last:
        for i in range(8):
            bm.faces.new((last[i], last[(i + 1) % 8], ring[(i + 1) % 8], ring[i]))
    else:
        bm.faces.new(ring)
    last = ring
bm.faces.new(last[::-1])
add('stock', bm, WOOD, smooth=False)

# Iron bow, traced on the front; it lies in the upper half of the stock.
outer = [(545, 160), (490, 170), (432, 188), (381, 212), (344, 236), (313, 260), (288, 284), (267, 308),
         (249, 332), (233, 356), (219, 380), (208, 405)]
inner = [(238, 405), (260, 380), (282, 356), (308, 332), (339, 308), (380, 284), (443, 260), (545, 248)]
flip = lambda p: (2 * CX - p[0], p[1])
outer, inner = smooth(outer), smooth(inner)
prism('bow', outer[::-1] + [flip(p) for p in outer] + [flip(p) for p in inner] + inner[::-1], -62, -4, IRON, 12)
for s in (-1, 1):
    bm = bmesh.new()  # string knobs
    bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=34 * K, radius2=34 * K, depth=36 * K)
    for v in bm.verts:
        x, y, z = v.co
        v.co = type(v.co)((z, y * 1.05, x)) + type(v.co)(P(CX + s * 415, 419, -40))
    add('knob', bm, IRON, 7)
tube('string', [(215, 428, -75), (1038, 428, -75)], 9, ROPE)

prism('plate', [(570, 122), (684, 122), (684, 316), (570, 316)], -78, -60, IRON, 5)
prism('strap', [(570, 150), (684, 150), (684, 316), (570, 316)], 58, 74, IRON, 5)
for x in (596, 658):
    for y in (153, 220, 288):
        dome('rivet', x, y, -78, 12, 0.7, IRON)
    for y in (185, 281):
        dome('rivet', x, y, 74, 12, 0.7, IRON)
dome('nut', CX, 812, -66, 24, 0.6, IRON)

# Foot stirrup: one bar bent as on the front, fixed at the sides of the stock.
arc = lambda x, y, a0: [(x + 32 * math.cos(math.radians(a)), y - 32 * math.sin(math.radians(a)), 0)
                        for a in range(a0, a0 - 91, -15)]
tube('stirrup', [(556, 165, 0), (538, 140, 0)] + arc(568, 68, 180) + arc(685, 68, 90) + [(715, 140, 0), (697, 165, 0)], 12.5, IRON)

# Long trigger lever under the stock.
tube('trigger', [(CX, *q) for q in smooth([(690, 56), (712, 84), (740, 94), (840, 100), (920, 116), (990, 144), (1020, 163)])], 12, IRON)
prism('trigger seat', [(596, 660), (657, 660), (657, 735), (596, 735)], 55, 70, IRON, 5)

# Flat light, plain white background.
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
world = bpy.data.worlds.new('w')
scene.world = world
world.use_nodes = True
next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND').inputs['Color'].default_value = (0.4, 0.4, 0.4, 1)
scene.render.film_transparent = True
scene.render.image_settings.color_mode = 'RGBA'
scene.render.resolution_x = scene.render.resolution_y = int(os.environ.get('SIZE', 2048))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
cam.data.type, cam.data.ortho_scale = 'ORTHO', 1254 * K
scene.collection.objects.link(cam)
scene.camera = cam
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy, sun.data.angle = 3.0, math.radians(25)
sun.parent, sun.rotation_euler = cam, (math.radians(-38), math.radians(-28), 0)  # from the upper left of the picture
scene.collection.objects.link(sun)
for name, a in (('check-front', 0), ('left', 90), ('back', 180)):
    if views and name not in views:
        continue
    r = math.radians(a)
    cam.location = (30 * math.sin(r), -30 * math.cos(r), 0)
    cam.rotation_euler = (math.pi / 2, 0, r)
    scene.render.filepath = f'{out}/{name}.png'
    bpy.ops.render.render(write_still=True)
