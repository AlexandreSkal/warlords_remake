"""The spear of the Barbarian as a solid, high detail and light, painted by its approved views (T634).

    blender -b --factory-startup --python-exit-code 1 -P make_spear.py -- <views/spear dir> <out dir> [widest,wrap,blade,shaft] [neck]

The four measures are shares of the length from the point, read on front.png; without them, those of the Barbarian. `neck`: the
blade narrows to a neck above the wrap, so the drawn outline counts down to it (Titan, T635).

Tripo grew roots along the thin shaft, so the solid follows the outlines of front.png and left.png and takes its colours
from them. 1 long, point up (+Z), flat side to +X, origin at the middle, like the pieces of Tripo.
Writes spear-high.glb, spear-light.glb and .blend.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../dwarves/dwarf-infantry/light'))
from bake import bake_from_high, export

views, out, *more = sys.argv[sys.argv.index('--') + 1:]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
NECK = 'neck' in more
WIDEST, WRAP, BLADE, SHAFT = next((map(float, m.split(',')) for m in more if m != 'neck'), (.138, .147, .162, .224))  # shares of the length from the point, measured on front.png


def outline(name):
    im = bpy.data.images.load(os.path.abspath(os.path.join(views, name + '.png'))); n = im.size[0]
    a = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(a); ink = a.reshape(n, n, 4)[::-1, :, :3].mean(2) < .92
    rows = np.where(ink.any(1))[0]; edge = np.array([(np.where(ink[y])[0][[0, -1]]) for y in range(rows[0], rows[-1] + 1)], float)
    return im, n, rows[0], len(edge), edge[:, 0], edge[:, 1] + 1


V = {k: outline(k) for k in ('front', 'left')}
def half(k, t):
    """Half width at the share t, a little inside the drawn edge, and where the middle of the shaft lies."""
    _, _, _, long, a, b = V[k]; i = int(np.clip(t * long, 1, long - 6)); return max((np.median(b[max(i - 2, 0):i + 3]) - np.median(a[max(i - 2, 0):i + 3])) / 2 - 1, .5) / long


def build(name, sides, blade, wrap, shaft):
    bm = bmesh.new()
    def loft(rows):
        for a, b in zip(rows, rows[1:]):
            for i in range(len(a)): bm.faces.new((a[i], a[(i + 1) % len(a)], b[(i + 1) % len(a)], b[i]))
        bm.faces.new(rows[0]); bm.faces.new(rows[-1])
    def ring(t, n, x, y): return [bm.verts.new((x * math.cos(q), y * math.sin(q), .5 - t)) for q in (2 * math.pi * i / n for i in range(n))]
    def edge(t):  # below its widest place the blade runs down into the wrap
        if NECK: k = float(np.interp(t, (WRAP, BLADE), (1, .8))); t = min(t, WRAP); return half('left', t) * k, half('front', t) * k
        k = float(np.interp(t, (WIDEST, WRAP, BLADE), (1, .86, .5))); t = min(t, WIDEST); return half('left', t) * k, half('front', t) * k
    loft([ring(t, 4, *edge(t)) for t in blade])
    loft([ring(t, sides, half('left', t), half('front', t)) for t in wrap])
    loft([ring(t, sides, half('left', .5), half('front', .5)) for t in shaft])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(35)); return o


def paint(o):
    """Each side takes the view it faces; the UV sets stay a little inside the drawn edges."""
    m = bpy.data.materials.new('spear'); m.use_nodes = True; o.data.materials.append(m); nt = m.node_tree; N, L = nt.nodes, nt.links
    b = next(x for x in N if x.type == 'BSDF_PRINCIPLED'); me = o.data; pick = []
    for k, axis, way in (('front', 1, 1), ('left', 0, -1)):
        im, n, top, long, ea, eb = V[k]; uv = me.uv_layers.new(name=k); mids = (ea + eb) / 2; mids = np.convolve(np.pad(mids, 12, 'edge'), np.ones(25) / 25, 'valid')  # the point is drawn a little beside the shaft
        for l in me.loops:
            p = me.vertices[l.vertex_index].co; mid = mids[int(np.clip((.5 - p.z) * long, 0, long - 1))]; uv.data[l.index].uv = ((mid + way * p[axis] * long * .90) / n, 1 - (top + np.clip(.5 - p.z, .004, .996) * long) / n)
        u = N.new('ShaderNodeUVMap'); u.uv_map = k; t = N.new('ShaderNodeTexImage'); t.image = im; L.new(u.outputs[0], t.inputs[0]); pick.append(t.outputs[0])
    geo = N.new('ShaderNodeNewGeometry'); xyz = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], xyz.inputs[0])
    ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(xyz.outputs[0], ab.inputs[0]); w = N.new('ShaderNodeMapRange'); w.inputs[1].default_value, w.inputs[2].default_value = .45, .75; L.new(ab.outputs[0], w.inputs[0])
    x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; i = [q for q in x.inputs if q.type == 'RGBA']; L.new(w.outputs[0], x.inputs[0]); L.new(pick[1], i[0]); L.new(pick[0], i[1]); colour = next(q for q in x.outputs if q.type == 'RGBA')
    L.new(colour, b.inputs['Base Color'])
    v = N.new('ShaderNodeValue'); v.outputs[0].default_value = .78; L.new(v.outputs[0], b.inputs['Roughness'])
    z = N.new('ShaderNodeValue'); z.outputs[0].default_value = 0; L.new(z.outputs[0], b.inputs['Metallic'])
    g = N.new('ShaderNodeRGBToBW'); L.new(colour, g.inputs[0]); bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .4; bump.inputs['Distance'].default_value = .0015
    L.new(g.outputs[0], bump.inputs['Height']); L.new(bump.outputs[0], b.inputs['Normal'])


S = np.linspace
def fine():
    o = build('spear_high', 32, S(.0015, BLADE, 90), S(WRAP, SHAFT, 60), S(SHAFT - .006, 1, 200)); paint(o); return o


# the high model for the Hub, its paint baked into one picture; export() of the light one clears the scene, so it comes first
high = fine(); high.select_set(True); bpy.context.view_layer.objects.active = high; high.hide_set(False); high.hide_render = False
bpy.context.scene.render.bake.use_selected_to_active = False
bpy.context.scene.render.engine = 'CYCLES'; bpy.context.scene.cycles.samples = 4
m = high.data.materials[0]; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); im = bpy.data.images.new('spear_high_color', 2048, 2048); im.colorspace_settings.name = 'sRGB'
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); atlas = high.data.uv_layers.new(name='atlas'); high.data.uv_layers.active = high.data.uv_layers['atlas']; bpy.ops.uv.smart_project(angle_limit=1.1, island_margin=.002); bpy.ops.object.mode_set(mode='OBJECT')
t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.nodes.active = t; b.inputs['Metallic'].default_value = 0
s = bpy.context.scene; s.render.bake.use_pass_direct = s.render.bake.use_pass_indirect = False; s.render.bake.use_pass_color = True; bpy.ops.object.bake(type='DIFFUSE')
for k in ('Base Color', 'Roughness', 'Metallic', 'Normal'):
    for l in list(b.inputs[k].links): nt.links.remove(l)
b.inputs['Roughness'].default_value = .78; nt.links.new(t.outputs[0], b.inputs['Base Color'])
u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'atlas'; nt.links.new(u.outputs[0], t.inputs[0])
for k in ('front', 'left'): high.data.uv_layers.remove(high.data.uv_layers[k])
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'spear-high.glb'), use_selection=True, export_format='GLB')
print('STATS spear-high', sum(len(p.vertices) - 2 for p in high.data.polygons)); bpy.data.objects.remove(high)

high = fine()
low = build('spear_light', 8, [.0015, round(WIDEST * .217, 3), round(WIDEST * .507, 3), round(WIDEST * .797, 3), WIDEST, *([(WIDEST + WRAP) / 2] if NECK else []), WRAP, BLADE], [WRAP, round(WRAP + (SHAFT - WRAP) * .3, 3), round(WRAP + (SHAFT - WRAP) * .62, 3), SHAFT], [SHAFT - .006, 1])
bake_from_high(high, low, out, 1024, .004, .012, angle=35)
export(low, high, out, 'spear-light')
