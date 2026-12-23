"""Assemble a rigged body and its gear pieces into one preview (T131).

blender -b -P assemble_unit.py -- config.json media_root out_dir

The config (art/pipeline/assembly/<unit>.json) names the rigged body FBX, and
for each gear piece its GLB, the bone it follows, its size (largest dimension
in body units), an optional grip point (in the piece's own normalised space,
placed at `location`), the location and a rotation in degrees. Gear is
decimated to about `decimate_faces` faces.

Writes to out_dir:
- assembled.blend: rig with the gear parented to bones (keeps the actions),
- assembled.glb: static rest pose, body and gear only, JPEG textures.
Render views with render_views.py and clips with render_clip.py from these.
"""
import bpy, json, math, os, sys
from mathutils import Euler, Matrix, Vector

config_path, media, out = sys.argv[sys.argv.index('--') + 1:][:3]
config = json.load(open(config_path))
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(media, config['body']))
scene = bpy.context.scene
arm = next(o for o in scene.objects if o.type == 'ARMATURE')
body = next(o for o in scene.objects if o.type == 'MESH')
body.name = 'body'
arm.data.pose_position = 'REST'
bpy.context.view_layer.update()

for piece in config['gear']:
    before = set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(media, piece['file']))
    meshes = [o for o in set(scene.objects) - before if o.type == 'MESH']
    obj = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.select_all(action='DESELECT')
        for mesh in meshes: mesh.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.join()
    obj.name = piece['name']
    # Bake the import transform into the mesh, then drop any empty parents.
    world = obj.matrix_world.copy()
    obj.parent = None
    obj.matrix_world = world
    bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True); bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for extra in set(scene.objects) - before - {obj}: bpy.data.objects.remove(extra, do_unlink=True)
    faces = len(obj.data.polygons)
    if faces > config.get('decimate_faces', 12000):
        modifier = obj.modifiers.new('decimate', 'DECIMATE')
        modifier.ratio = config['decimate_faces'] / faces
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    size = max(obj.dimensions)
    scale = piece['size'] / size
    grip = Vector(piece.get('grip', (0, 0, 0)))
    rotation = Euler([math.radians(value) for value in piece.get('rotation', (0, 0, 0))]).to_matrix().to_4x4()
    # Move the grip point to the origin, scale, rotate, then place it.
    obj.matrix_world = (Matrix.Translation(Vector(piece['location'])) @ rotation @
                        Matrix.Scale(scale, 4) @ Matrix.Translation(-grip))
    bpy.context.view_layer.update()
    world = obj.matrix_world.copy()
    obj.parent = arm
    obj.parent_type = 'BONE'
    obj.parent_bone = piece['bone']
    bpy.context.view_layer.update()
    obj.matrix_world = world
    print('GEAR', piece['name'], len(obj.data.polygons), 'faces, scale', round(scale, 4))

arm.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'assembled.blend'))

# Static rest-pose GLB: bake the parents, apply the armature, drop the rig.
arm.data.pose_position = 'REST'
bpy.context.view_layer.update()
for obj in [o for o in scene.objects if o.type == 'MESH']:
    world = obj.matrix_world.copy()
    obj.parent = None
    obj.matrix_world = world
    for modifier in list(obj.modifiers):
        bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True); bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=modifier.name)
bpy.data.objects.remove(arm, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for obj in scene.objects:
    if obj.type == 'MESH': obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'assembled.glb'), use_selection=True,
                          export_image_format='JPEG', export_animations=False)
print('WROTE', os.path.join(out, 'assembled.glb'))
