"""Paint a shape with the drawings that see it and save the high detail model (T504).

blender -b --factory-startup -P paint.py -- <folder with <piece>.npz and *-full.png> <body|wing> <out/<piece>-high.glb> [texture size]

Metres, front +X, up +Z, left +Y. Body: standing on 0, X 0 at 1000 px of the left view. Wing: the left one, its root
end at Y 0, the middle of its chord at X 0.
"""
import math, os, sys
import bpy
import numpy as np

src, piece, out, *size = sys.argv[sys.argv.index('--') + 1:]
SIZE = int(size[0]) if size else 4096
SPAN = 3.55                                                                # wbc2-details.md; the wing as in concept/body together.png
BODY, WING = .4226 * SPAN / 1182, .234 * 1.08 * SPAN / 978
bpy.ops.wm.read_factory_settings(use_empty=True)
d = np.load(os.path.join(src, piece + '.npz')); p, f = d['p'], d['f'].astype(np.int32)
if piece == 'body': q = np.stack([1000 - p[:, 1], -p[:, 0], 1612 - p[:, 2]], 1) * BODY
else: q = np.stack([1024 - p[:, 1], 1925 - p[:, 2], p[:, 0]], 1) * WING
me = bpy.data.meshes.new(piece + '_high'); me.vertices.add(len(q)); me.vertices.foreach_set('co', q.astype(np.float32).ravel())
me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
o = bpy.data.objects.new(me.name, me); s = bpy.context.scene; s.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
names = [k[2:] for k in d.files if k.startswith('w_')]
for n in names:
    h, w = d['n_' + n]; uv = d['s_' + n] / (w, h); uv[:, 1] = 1 - uv[:, 1]
    me.uv_layers.new(name=n).data.foreach_set('uv', uv[f.ravel()].astype(np.float32).ravel())
    me.attributes.new('w_' + n, 'FLOAT', 'POINT').data.foreach_set('value', d['w_' + n].astype(np.float32))
bake = me.uv_layers.new(name='bake'); me.uv_layers.active = bake
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0006); bpy.ops.object.mode_set(mode='OBJECT')
mat = bpy.data.materials.new('paint'); mat.use_nodes = True; me.materials.append(mat); N, L = mat.node_tree.nodes, mat.node_tree.links
end = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); add = None
for n in names:
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(src, ('wing-' if piece == 'wing' else '') + n + '-full.png')); t.extension = 'EXTEND'
    m = N.new('ShaderNodeUVMap'); m.uv_map = n; L.new(m.outputs[0], t.inputs[0]); w = N.new('ShaderNodeAttribute'); w.attribute_name = 'w_' + n
    e = N.new('ShaderNodeEmission'); L.new(t.outputs[0], e.inputs[0]); L.new(w.outputs['Fac'], e.inputs[1])
    if add is None: add = e
    else: k = N.new('ShaderNodeAddShader'); L.new(add.outputs[0], k.inputs[0]); L.new(e.outputs[0], k.inputs[1]); add = k
L.new(add.outputs[0], end.inputs[0])
im = bpy.data.images.new(piece + '_high_color', SIZE, SIZE, alpha=False); t = N.new('ShaderNodeTexImage'); t.image = im; N.active = t
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 2; s.render.bake.margin = 6; bpy.ops.object.bake(type='EMIT'); im.pack()
new = bpy.data.materials.new(piece + '_high'); new.use_nodes = True; N, L = new.node_tree.nodes, new.node_tree.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
b.inputs['Metallic'].default_value, b.inputs['Roughness'].default_value = 0, .78; t = N.new('ShaderNodeTexImage'); t.image = im; L.new(t.outputs[0], b.inputs['Base Color'])
me.materials.clear(); me.materials.append(new)
for n in names: me.uv_layers.remove(me.uv_layers[n]); me.attributes.remove(me.attributes['w_' + n])
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_image_format='JPEG', export_jpeg_quality=95)
print('HIGH', piece, len(f), 'triangles', 'size', np.ptp(q, 0).round(2), 'lowest', q[:, 2].min().round(3))
