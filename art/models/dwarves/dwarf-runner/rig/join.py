"""Join the light body, satchel and rope of the Dwarf Runner in one mesh with one texture set (T169).

blender -b -P join.py -- <dir with the *-light.glb of model/light> <out dir>
Metres, 1.40 m tall, facing -Y. The belt runs through the loops of the satchel
and the rope. Writes runner-joined.blend; vertex groups gear_satchel and
gear_rope mark the pieces for rig.py.
"""
import math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light'))
from bake import _pixels, _fill

HEIGHT, SIZE = 1.40, 2048
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)


def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, name + '-light.glb'))
    new = [x for x in bpy.data.objects if x not in old]; o = next(x for x in new if x.type == 'MESH')
    m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); o.name = name
    for x in new:
        if x != o: bpy.data.objects.remove(x)
    o.data.uv_layers[0].name = 'src'
    return o


pieces = {k: load(k) for k in ('body', 'satchel', 'rope')}; body = pieces['body']
co = np.array([v.co for v in body.data.vertices]); lo = co[:, 2].min(); H = co[:, 2].max() - lo
BELT = (lo + .520 * H, lo + .561 * H)                            # bottom and top of the belt
ring = co[(co[:, 2] > BELT[0] - .004) & (co[:, 2] < BELT[1] + .004) & (abs(co[:, 1]) < .25)]
cx = (ring[:, 0].min() + ring[:, 0].max()) / 2


def hang(name, height, angle, top, hole, lean):
    """Hang a piece by its loop. top: local Z where the loop begins; hole: local X of the middle of the loop."""
    o = pieces[name]; s = height * H; a = math.radians(angle); d = Vector((math.cos(a), math.sin(a), 0))
    tall = (BELT[1] - BELT[0] + .012) / s; k = tall / (max(v.co.z for v in o.data.vertices) - top)
    for v in o.data.vertices:
        if v.co.z > top + .002: v.co.z = top + (v.co.z - top) * k
    q = [Vector(p) - Vector((cx, 0, 0)) for p in ring]
    reach = max(p.dot(d) for p in q if abs(p.cross(d).z) < .04)
    m = (Matrix.Translation(Vector((cx, 0, BELT[0] - .003)) + d * (reach + .001)) @ Matrix.Rotation(a, 4, 'Z')
         @ Matrix.Rotation(math.radians(lean), 4, 'Y') @ Matrix.Scale(s, 4) @ Matrix.Translation((-hole, 0, -top)))
    o.data.transform(m); o.vertex_groups.new(name='gear_' + name).add(range(len(o.data.vertices)), 1, 'REPLACE')
    print(name, 'loop stretched', round(k, 2), 'reach', round(reach, 3))
    return o


hang('satchel', .20, -50, .338, -.128, -9); hang('rope', .235, 52, .427, -.064, -9)
parts = [o for o in bpy.data.objects if o.type == 'MESH']
turn = Matrix.Scale(HEIGHT / H, 4) @ Matrix.Rotation(-math.pi / 2, 4, 'Z') @ Matrix.Translation((-cx, 0, -lo))
bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.data.transform(turn); o.select_set(True)
bpy.context.view_layer.objects.active = body; bpy.ops.object.join()
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')      # glTF splits vertices at every seam
bpy.ops.mesh.remove_doubles(threshold=1e-5, use_sharp_edge_from_normals=True); bpy.ops.object.mode_set(mode='OBJECT')
o = body; me = o.data; o.name = me.name = 'DwarfRunner'

# One UV layout: same density everywhere, a little more on the face
me.uv_layers.new(name='UVMap'); me.uv_layers.active_index = 1; me.uv_layers['UVMap'].active_render = True
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
uv = me.uv_layers['UVMap']                                      # fetched again: edit mode moves the data
seen = {}                                                       # islands: loops joined by shared vertex and UV
root = lambda i: i if seen.setdefault(i, i) == i else root(seen[i])
sys.setrecursionlimit(100000)
at = {}
for p in me.polygons:
    ls = list(p.loop_indices)
    for l in ls:
        u = uv.data[l].uv; k = (me.loops[l].vertex_index, round(u.x, 5), round(u.y, 5))
        for j in (ls[0], at.setdefault(k, l)):
            a, b = root(l), root(j)
            if a != b: seen[max(a, b)] = min(a, b)
isl = {}
for l in range(len(me.loops)): isl.setdefault(root(l), []).append(l)
for ls in isl.values():
    c = np.mean([me.vertices[me.loops[l].vertex_index].co for l in ls], axis=0)
    if c[2] > 1.10 and abs(c[0]) < .2 and c[1] < .02:
        for l in ls: uv.data[l].uv *= 1.4
print('UV islands', len(isl))
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.003, shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT')

# Bake the three texture sets into one
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 4
b = sc.render.bake; b.use_selected_to_active = False; b.margin = 8; b.use_clear = True; b.target = 'IMAGE_TEXTURES'
imgs = {}
for k in ('color', 'normal', 'orm'):
    im = bpy.data.images.new('runner_' + k, SIZE, SIZE, alpha=True); im.generated_color = (0, 0, 0, 0)
    im.colorspace_settings.name = 'sRGB' if k == 'color' else 'Non-Color'; imgs[k] = im
sets = []
for m in me.materials:
    nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); mo = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'src'
    for n in [n for n in nt.nodes if n.type == 'TEX_IMAGE']: nt.links.new(u.outputs[0], n.inputs[0])
    for n in nt.nodes:
        if n.type == 'NORMAL_MAP': n.uv_map = 'src'
    up = lambda s: s.links[0].from_node
    rough = up(bs.inputs['Roughness']); rough = rough if rough.type == 'TEX_IMAGE' else up(rough.inputs[0])
    t = nt.nodes.new('ShaderNodeTexImage'); e = nt.nodes.new('ShaderNodeEmission')
    sets.append((nt, bs, mo, t, e, {'color': up(bs.inputs['Base Color']).outputs[0], 'orm': rough.outputs[0]}))
for k in imgs:
    for nt, bs, mo, t, e, s in sets:
        t.image = imgs[k]; nt.nodes.active = t
        if k == 'normal': nt.links.new(bs.outputs[0], mo.inputs[0])
        else: nt.links.new(s[k], e.inputs[0]); nt.links.new(e.outputs[0], mo.inputs[0])
    bpy.ops.object.bake(type='NORMAL' if k == 'normal' else 'EMIT')
    a = _pixels(imgs[k]); hit = a[..., 3] > .5
    if k == 'color': print('texture used', round(float(hit.mean()), 2))
    if k == 'normal': a[~hit] = (.5, .5, 1, 1); a[..., 3] = 1; imgs[k].pixels.foreach_set(a.ravel()); imgs[k].update()
    else: _fill(imgs[k], hit)
    if k == 'orm': a = _pixels(imgs[k]); a[..., 0] = 1; imgs[k].pixels.foreach_set(a.ravel()); imgs[k].update()
    imgs[k].pack()

mat = bpy.data.materials.new('M_DwarfRunner'); mat.use_nodes = True; nt = mat.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
T = {}
for k in imgs: T[k] = nt.nodes.new('ShaderNodeTexImage'); T[k].image = imgs[k]
sep = nt.nodes.new('ShaderNodeSeparateColor'); nm = nt.nodes.new('ShaderNodeNormalMap')
nt.links.new(T['color'].outputs[0], bs.inputs['Base Color']); nt.links.new(T['orm'].outputs[0], sep.inputs[0])
nt.links.new(sep.outputs[1], bs.inputs['Roughness']); nt.links.new(sep.outputs[2], bs.inputs['Metallic'])
nt.links.new(T['normal'].outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], bs.inputs['Normal'])
me.materials.clear(); me.materials.append(mat)
for p in me.polygons: p.material_index = 0
me.uv_layers.remove(me.uv_layers['src'])
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'runner-joined.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'runner-joined.glb'), export_format='GLB', export_tangents=True)
c = np.array([v.co for v in me.vertices]); print('JOINED', sum(len(p.vertices) - 2 for p in me.polygons), 'triangles', c.min(0).round(3), c.max(0).round(3))
