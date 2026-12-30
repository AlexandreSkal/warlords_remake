"""The club of the Goblin as a solid, high detail and light, painted by its approved views (T669). No Tripo.

    blender -b --factory-startup --python-exit-code 1 -P make_club.py -- <views/club dir> <out dir>

After make_spear.py of the Barbarian (T634): the solid follows the outlines of front.png and left.png and takes its colours from
them; the bark of the picture is raised a little on the high one. 1 long, head up (+Z), flat side to +X, origin at the middle.
Writes club-high.glb, club-light.glb and .blend.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../dwarves/dwarf-infantry/light'))
from bake import bake_from_high, export

views, out = sys.argv[sys.argv.index('--') + 1:]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)


def soft(g):
    """Cracks broad enough for the mesh; single dots would turn into a grid of knobs."""
    for k in (np.hanning(23), np.hanning(15)):
        k = k / k.sum(); axis = 1 if len(k) == 23 else 0; g = np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), axis, g)
    return g


def outline(name):
    """The drawings lie with the grip at the left: x is the way from the grip to the tip, y the width."""
    im = bpy.data.images.load(os.path.abspath(os.path.join(views, name + '.png'))); n = im.size[0]
    a = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(a); rgb = a.reshape(n, n, 4)[..., :3]; ink = rgb.mean(2) < .88
    cols = np.where(ink.sum(0) > 3)[0]; e = np.array([np.where(ink[:, x])[0][[0, -1]] for x in range(cols[0], cols[-1] + 1)], float)
    e[:, 1] += 1; mid, half = e.mean(1), (e[:, 1] - e[:, 0]) / 2; k = np.ones(15) / 15
    smooth = lambda v: np.convolve(np.pad(v, 7, 'edge'), k, 'valid')
    return dict(im=im, n=n, x0=cols[0], long=len(e), mid=smooth(mid), half=smooth(half), grey=soft(rgb.mean(2)))


V = {k: outline(k) for k in ('front', 'left')}
def at(k, what, t): v = V[k]; return float(np.interp(t * (v['long'] - 1), np.arange(v['long']), v[what])) / v['long']
def end(t): return min(1, math.sqrt(max(1 - (1 - min(t, 1 - t) / .012) ** 2, 0)) if min(t, 1 - t) < .012 else 1)
def point(k_t, q):
    """On the outline at the share t from the grip: x is the thin way, y the flat side."""
    t = k_t; rx, ry = (max(at(k, 'half', t), .004) * max(end(t), .12) * .985 for k in ('left', 'front'))
    base = at('front', 'mid', t) - np.median(V['front']['mid']) / V['front']['long'], at('left', 'mid', t) - np.median(V['left']['mid']) / V['left']['long']
    return rx * math.cos(q) + base[1], ry * math.sin(q) + base[0], t - .5


def uv_of(k, co):
    v = V[k]; t = min(max(co[2] + .5, .003), .997); w = co[1] if k == 'front' else co[0]; mid0 = np.median(v['mid']); c = at(k, 'mid', t) * v['long']; h = at(k, 'half', t) * v['long']
    y = mid0 + w * v['long']; y = c + np.clip((y - c) * .95, -h * .93, h * .93); return (v['x0'] + t * v['long']) / v['n'], y / v['n']


half_min = lambda t: at('left', 'half', min(max(t, 0), 1)) * end(t)


def build(name, sides, steps, bark=0):
    full = 1 / math.cos(math.pi / sides) ** .5  # a polygon of few sides is thinner than the round it stands for
    bm = bmesh.new(); rows = [[bm.verts.new([c * f for c, f in zip(point(t, 2 * math.pi * i / sides), (full, full, 1))]) for i in range(sides)] for t in steps]
    for a, b in zip(rows, rows[1:]):
        for i in range(sides): bm.faces.new((a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    if bark:
        for v in bm.verts:  # the dark cracks of the drawing go in
            n = v.normal; g = 0
            for k, w in (('front', abs(n.x)), ('left', abs(n.y))):
                u, y = uv_of(k, v.co); im = V[k]; px = im['grey'][min(int(y * im['n']), im['n'] - 1), min(int(u * im['n']), im['n'] - 1)]; g += w * w * (px - .28)
            v.co += n * float(np.clip(g, -.14, .10)) * bark * min(1, 25 * half_min(v.co.z + .5))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    return o


def paint(o):
    m = bpy.data.materials.new('club'); m.use_nodes = True; o.data.materials.append(m); nt = m.node_tree; N, L = nt.nodes, nt.links
    b = next(x for x in N if x.type == 'BSDF_PRINCIPLED'); me = o.data; pick = []
    for k in ('front', 'left'):
        uv = me.uv_layers.new(name=k)
        for l in me.loops: uv.data[l.index].uv = uv_of(k, me.vertices[l.vertex_index].co)
        u = N.new('ShaderNodeUVMap'); u.uv_map = k; t = N.new('ShaderNodeTexImage'); t.image = V[k]['im']; L.new(u.outputs[0], t.inputs[0]); pick.append(t.outputs[0])
    geo = N.new('ShaderNodeNewGeometry'); xyz = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['True Normal'], xyz.inputs[0])
    ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(xyz.outputs[0], ab.inputs[0]); w = N.new('ShaderNodeMapRange'); w.inputs[1].default_value, w.inputs[2].default_value = .5, .8; L.new(ab.outputs[0], w.inputs[0])
    x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; i = [q for q in x.inputs if q.type == 'RGBA']; L.new(w.outputs[0], x.inputs[0]); L.new(pick[1], i[0]); L.new(pick[0], i[1]); colour = next(q for q in x.outputs if q.type == 'RGBA')
    L.new(colour, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .82; b.inputs['Metallic'].default_value = 0


rows = lambda n: (1 - np.cos(np.linspace(0, math.pi, n))) / 2 * .25 + np.linspace(0, 1, n) * .75
high = build('club_high', 200, rows(520), .030); paint(high)
s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 4
bpy.ops.object.select_all(action='DESELECT'); high.select_set(True); bpy.context.view_layer.objects.active = high
m = high.data.materials[0]; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
im = bpy.data.images.new('club_high_color', 2048, 2048); im.colorspace_settings.name = 'sRGB'
# one long strip: the seam runs along the thin side
uv = high.data.uv_layers.new(name='atlas')
for p in high.data.polygons:
    q = [math.atan2(high.data.vertices[high.data.loops[i].vertex_index].co.y * .5, high.data.vertices[high.data.loops[i].vertex_index].co.x) / (2 * math.pi) % 1 for i in p.loop_indices]
    if max(q) - min(q) > .5: q = [v + 1 if v < .5 else v for v in q]
    for i, v in zip(p.loop_indices, q): uv.data[i].uv = (.02 + v * .94, .01 + (high.data.vertices[high.data.loops[i].vertex_index].co.z + .5) * .98)
high.data.uv_layers.active = uv
t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.nodes.active = t
s.render.bake.use_selected_to_active = False; s.render.bake.use_pass_direct = s.render.bake.use_pass_indirect = False; s.render.bake.use_pass_color = True; bpy.ops.object.bake(type='DIFFUSE')
for l in list(b.inputs['Base Color'].links): nt.links.remove(l)
u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'atlas'; nt.links.new(u.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], b.inputs['Base Color'])
for k in ('front', 'left'): high.data.uv_layers.remove(high.data.uv_layers[k])
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'club-high.glb'), use_selection=True, export_format='GLB')
print('STATS club-high', sum(len(p.vertices) - 2 for p in high.data.polygons))
low = build('club_light', 10, [0, .010, .045, .075, .16, .30, .38, .48, .58, .70, .81, .90, .955, .985, 1])
bake_from_high(high, low, out, 1024, .012, .03, angle=60)
export(low, high, out, 'club-light')
