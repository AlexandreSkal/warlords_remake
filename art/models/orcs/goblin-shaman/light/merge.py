"""One mesh of some GLB files, each keeps its material: blender -b --factory-startup -P merge.py -- <out.glb> <in.glb> ... (T680)"""
import sys
import bpy
out, *src = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True)
for f in src: bpy.ops.import_scene.gltf(filepath=f)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']; bpy.ops.object.select_all(action='DESELECT')
for o in meshes: m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m; o.data.uv_layers[0].name = 'UVMap'; o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); o = bpy.context.object; o.name = o.data.name = 'body'
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB'); print('STATS', out, sum(len(p.vertices) - 2 for p in o.data.polygons))
if '-light' in out: bpy.ops.wm.save_as_mainfile(filepath=out[:-4] + '.blend', compress=True)
