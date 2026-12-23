"""Render front, left, back, right and 3/4 views of a GLB and print mesh stats.

blender -b -P render_views.py -- model.(glb|fbx) out_prefix
Tripo GLBs use EXT_meshopt_compression: decode first with
npx @gltf-transform/cli copy in.glb out.glb (distro Blender lacks the decoder).
Writes <out_prefix>-<view>.png and prints JSON stats.
"""
import bpy, sys, math, json, os
from mathutils import Vector

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
if src.lower().endswith('.fbx'):
    bpy.ops.import_scene.fbx(filepath=src)
else:
    bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
deps = bpy.context.evaluated_depsgraph_get()
tris = verts = quads = 0
lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
for o in meshes:
    m = o.evaluated_get(deps).to_mesh()
    quads += sum(1 for p in m.polygons if len(p.vertices) == 4)
    m.calc_loop_triangles()
    tris += len(m.loop_triangles); verts += len(m.vertices)
    for v in m.vertices:
        w = o.matrix_world @ v.co
        lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
size = hi - lo; center = (hi + lo) / 2
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items.keys() else 'BLENDER_EEVEE'
scene.render.resolution_x = scene.render.resolution_y = 768
scene.render.film_transparent = False
world = bpy.data.worlds.new('w'); scene.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.8, 0.8, 0.8, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = 1.0
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); scene.collection.objects.link(sun)
sun.data.energy = 3; sun.rotation_euler = (math.radians(50), 0, math.radians(30))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); scene.collection.objects.link(cam)
scene.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(size) * 1.15
# Tripo GLBs face +X after Blender's glTF import (Y-up to Z-up).
views = {'front': 0, 'left': 90, 'back': 180, 'right': -90, 'three-quarter': 45}
files = []
for name, az in views.items():
    d = max(size) * 3; a = math.radians(az)
    cam.location = center + Vector((d * math.cos(a), d * math.sin(a), size.z * (0.35 if name == 'three-quarter' else 0)))
    cam.rotation_euler = (center - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = f'{out}-{name}.png'; bpy.ops.render.render(write_still=True); files.append(scene.render.filepath)
print('STATS ' + json.dumps({'file': os.path.basename(src), 'objects': len(meshes), 'triangles': tris, 'quads': quads, 'vertices': verts,
      'size_xyz': [round(x, 3) for x in size], 'views': files}))
