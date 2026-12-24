"""Turn the Tripo light body (Smart Low Poly P2, quads, baked) into the project format (T165).

blender -b -P prepare_body.py -- <body-light-p2.fbx> <out dir>
Welds split vertices, keeps the quads, joins roughness and metal in one ORM picture.
"""
import json, os, sys
import bpy, bmesh
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bake import _pixels, export

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=src)
low = [o for o in bpy.data.objects if o.type == 'MESH'][0]; low.name = low.data.name = 'body_light'
bpy.context.view_layer.objects.active = low; low.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bm = bmesh.new(); bm.from_mesh(low.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(low.data); bm.free()
for p in low.data.polygons: p.use_smooth = True
low.data.set_sharp_from_angle(angle=np.radians(75))
mat = low.data.materials[0]; mat.name = 'body_light'; nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
tex = lambda name: bsdf.inputs[name].links[0].from_node
rough, metal = tex('Roughness'), tex('Metallic'); size = rough.image.size[0]
a = np.ones((size, size, 4), np.float32); a[..., 1] = np.maximum(_pixels(rough.image)[..., 0], .45); a[..., 2] = _pixels(metal.image)[..., 0]
orm = bpy.data.images.new('body_light_orm', size, size, alpha=False); orm.colorspace_settings.name = 'Non-Color'
orm.pixels.foreach_set(a.ravel()); orm.update(); orm.pack()
n = nt.nodes.new('ShaderNodeTexImage'); n.image = orm; sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(n.outputs[0], sep.inputs[0])
nt.links.new(sep.outputs[1], bsdf.inputs['Roughness']); nt.links.new(sep.outputs[2], bsdf.inputs['Metallic'])
for x in {rough, metal}: nt.nodes.remove(x)
print('quads', sum(len(p.vertices) == 4 for p in low.data.polygons), 'faces', len(low.data.polygons))
high = bpy.data.objects.new('none', None); bpy.context.scene.collection.objects.link(high)
export(low, high, out, 'body-light')
