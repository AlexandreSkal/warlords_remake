"""High detail and light flail of the Minotaur (T304), both from the solid of ../flail_views.py.

blender -b -P make_flail.py -- <out dir>

views/flail was rendered from that solid, so it is the exact high detail model: joined, one
picture set baked (flail-high.glb), 1 long and centred. The light one has planned faces with
the same sizes and takes its detail with the bake.py of the Dwarf Infantry (T165).
Axes: front +X, up +Z. Writes flail-high.glb, flail-light.glb, flail-light.blend, prints STATS.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
here = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(here, '..'), os.path.join(here, '../../../dwarves/dwarf-infantry/light')]
import flail_views as F
from bake import bake_from_high, export, load_high

out = sys.argv[sys.argv.index('--') + 1]; os.makedirs(out, exist_ok=True); SIZE = 2048
bpy.ops.wm.read_factory_settings(use_empty=True)
top, bottom = F.build()
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='SELECT'); bpy.context.view_layer.objects.active = next(o for o in bpy.data.objects if o.type == 'MESH')
bpy.ops.object.convert(target='MESH')
grain = {}                                                                 # object coordinates of each part, kept for the procedural materials
for o in bpy.context.selected_objects:
    a = o.data.attributes.new('own', 'FLOAT_VECTOR', 'POINT'); co = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', co); a.data.foreach_set('vector', co)
bpy.ops.object.join(); high = bpy.context.object; high.name = high.data.name = 'flail_high'
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
FIT = Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Scale(1 / (top - bottom), 4) @ Matrix.Translation((0, 0, -(top + bottom) / 2))
high.data.transform(FIT); high.data.update()
while high.data.uv_layers: high.data.uv_layers.remove(high.data.uv_layers[0])
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.002); bpy.ops.object.mode_set(mode='OBJECT')
s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 8; s.render.bake.margin = 6


def picture(name, srgb):
    im = bpy.data.images.new(name, SIZE, SIZE, alpha=False); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; return im


pics = {k: picture('flail_high_' + k, k == 'color') for k in ('color', 'normal', 'orm')}
for m in high.data.materials:
    nt = m.node_tree; N, L = nt.nodes, nt.links; bsdf = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); end = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    old = next(n for n in N if n.type == 'TEX_COORD'); own = N.new('ShaderNodeAttribute'); own.attribute_name = 'own'
    for l in list(old.outputs['Object'].links): L.new(own.outputs['Vector'], l.to_socket)
    next(n for n in N if n.type == 'BUMP').inputs['Distance'].default_value = .6 / (top - bottom)
    m['em'] = 1; em = N.new('ShaderNodeEmission'); em.name = 'em'; t = N.new('ShaderNodeTexImage'); t.name = 'target'
for k, im in pics.items():
    for m in high.data.materials:
        nt = m.node_tree; N, L = nt.nodes, nt.links; bsdf = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); end = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); em = N['em']
        N['target'].image = im; N.active = N['target']
        for n in N: n.select = n == N['target']
        if k == 'color': L.new(bsdf.inputs['Base Color'].links[0].from_socket, em.inputs[0])
        if k == 'orm':
            for l in list(em.inputs[0].links): L.remove(l)
            em.inputs[0].default_value = (1, bsdf.inputs['Roughness'].default_value, bsdf.inputs['Metallic'].default_value, 1)
        L.new((bsdf if k == 'normal' else em).outputs[0], end.inputs[0])
    bpy.ops.object.bake(type='NORMAL' if k == 'normal' else 'EMIT'); im.pack()
mat = bpy.data.materials.new('flail_high'); mat.use_nodes = True; N, L = mat.node_tree.nodes, mat.node_tree.links; bsdf = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
tex = {}
for k, im in pics.items(): tex[k] = N.new('ShaderNodeTexImage'); tex[k].image = im
sep = N.new('ShaderNodeSeparateColor'); nm = N.new('ShaderNodeNormalMap')
L.new(tex['color'].outputs[0], bsdf.inputs['Base Color']); L.new(tex['orm'].outputs[0], sep.inputs[0]); L.new(sep.outputs[1], bsdf.inputs['Roughness']); L.new(sep.outputs[2], bsdf.inputs['Metallic'])
L.new(tex['normal'].outputs[0], nm.inputs['Color']); L.new(nm.outputs[0], bsdf.inputs['Normal'])
high.data.materials.clear(); high.data.materials.append(mat)
high.data.polygons.foreach_set('material_index', [0] * len(high.data.polygons)); high.data.attributes.remove(high.data.attributes['own'])
path = os.path.join(out, 'flail-high.glb'); bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB')

# ---- light: same sizes in cm, few faces
high = load_high(path); bm = bmesh.new(); V = lambda p: bm.verts.new(tuple(p))


def loft(rows, closed=False, caps=(False, False)):
    rows = [[V(p) for p in r] for r in rows]
    for a, b in zip(rows, rows[1:] + rows[:1] if closed else rows[1:]):
        for i in range(len(a)): j = (i + 1) % len(a); bm.faces.new((a[i], a[j], b[j], b[i]))
    if caps[0]: bm.faces.new(rows[0][::-1])
    if caps[1]: bm.faces.new(rows[-1])


def lathe(rows, n, caps):
    k = .5 * (1 + 1 / math.cos(math.pi / n))                               # flat sides cut the circle: half in, half out
    loft([[(k * r * math.cos(2 * math.pi * (i + .5) / n), k * r * math.sin(2 * math.pi * (i + .5) / n), z) for i in range(n)] for r, z in rows], caps=caps)


def link(z, turned, width=F.LINK_W, height=F.LINK_H):
    r, straight, rows = (width / 2 - F.ROD) * 1.04, (height - width) / 2, []
    for i in range(8):
        a = math.pi / 4 * (i + .5); c = Vector((r * math.cos(a), 0, r * math.sin(a) + math.copysign(straight, math.sin(a)))); outward = Vector((math.cos(a), 0, math.sin(a)))
        ring = [c + F.ROD * 1.28 * (outward * math.cos(b) + Vector((0, 1, 0)) * math.sin(b)) for b in (math.pi / 4 + math.pi / 2 * k for k in range(4))]
        rows.append([(-p.y, p.x, p.z + z) if turned else (p.x, p.y, p.z + z) for p in ring])
    old = set(bm.faces); loft(rows, closed=True); bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f not in old])      # the open shells are already wound outwards


G = F.GRIP_R
lathe([(G, 5), (G - .35, 20), (G - .1, F.GRIP_LEN - 8), (G + .2, F.GRIP_LEN - 1.6), (G - .9, F.GRIP_LEN)], 8, (False, True))
lathe([(G - .3, -.8), (G + .55, .6), (G + .55, 4.9), (G + .85, 5.6), (G + .75, 6.9), (G - .4, 7)], 8, (True, False))
z = -.6; link(z, True, 11, 13); z += -13 / 2 + 2 * F.ROD - F.LINK_H / 2       # the same places as in build()
for i in range(5): link(z - i * F.PITCH, i % 2 == 1)
z += -4 * F.PITCH - F.LINK_H / 2 + 2 * F.ROD; ring_centre = z + 2 * F.ROD - 13 / 2; link(ring_centre, True, 11, 13)
R = F.BALL_R; centre = ring_centre - 1 - R
lathe([(6.6, centre + R - 2.6), (6.9, centre + R - 1.2), (6.2, centre + R - .3)], 8, (False, True))
lathe([(R * math.sin(math.pi * k / 8), centre - R * math.cos(math.pi * k / 8)) for k in range(1, 8)], 12, (True, True))
q = math.sqrt(.5)
for d in [(0, -1, 0), (0, 1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, -1)] + [(x * q, y * q, u * q) for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)) for u in (1, -1)]:
    d = Vector(d); turn = Vector((0, 0, 1)).rotation_difference(d); at = Vector((0, 0, centre)) + d * (R - .3)
    rows = [[at + turn @ Vector((r * math.cos(math.pi / 3 * i), r * math.sin(math.pi / 3 * i), h)) for i in range(6)] for r, h in ((F.STUD_R + .6, -1.2),)]
    base = [V(p) for p in rows[0]]; tip = V(at + d * F.STUD_LEN)
    for i in range(6): bm.faces.new((base[i], base[(i + 1) % 6], tip))
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
for v in bm.verts: v.co = FIT @ v.co
me = bpy.data.meshes.new('flail_light'); bm.to_mesh(me); bm.free()
low = bpy.data.objects.new('flail_light', me); bpy.context.scene.collection.objects.link(low)
bake_from_high(high, low, out, 1024, .008, .02, angle=50)
export(low, high, out, 'flail-light')
