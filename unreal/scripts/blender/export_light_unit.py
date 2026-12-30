"""Export a unit made by the ten art steps for Unreal: one mesh, its clips and
its three textures (T177).

blender -b --factory-startup --python-exit-code 1 -P export_light_unit.py -- <clips.blend> <unit .json> <out dir>

Centimetres with bone scale 1, or retargeted and GPU clips shrink (T126).
`size` in the unit's file makes the body smaller or larger (T560). A flier (`fly_speeds`) keeps the ways of
its clips in metres, and so its height. For feet on the ground (`walk_speeds`, T571) the ways change with the body.
`rest` in the unit's file writes SK_<name>_Rest.fbx too, the body in its T-pose: Unreal finds no valid bind pose in the
file with the clips and takes the first frame of Idle for it, and a fold of a stooped body then never opens (T681).
`gear` in the unit's file lists what a hero holds as a piece of its own (T616): `name`, `object` in the blend,
the `bone` that carries it, `textures`. Each is written as SK_<gear>.fbx, a mesh on the same skeleton that
follows only its bone, and T_<gear>_*.png.
Writes SK_<name>.fbx (mesh and all clips) and T_<name>_{color,normal,orm}.png.
"""
import json
import os
import sys

import bpy

blend, spec, out = sys.argv[sys.argv.index('--') + 1:]
spec = json.load(open(spec))
size = spec.get('size', 1)
assert size == 1 or 'fly_speeds' in spec or 'walk_speeds' in spec, 'size needs the speeds of the clips, or the feet slide'
way = 100 * (1 if 'fly_speeds' in spec else size)
name, out = spec['name'], os.path.abspath(out)
bpy.ops.wm.open_mainfile(filepath=blend)
os.makedirs(out, exist_ok=True)
rig = bpy.data.objects['Armature']
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.find_armature() == rig]
assert len(meshes) == 1 and len(meshes[0].material_slots) == 1, 'one mesh with one material (art step 7)'
mesh = meshes[0]
missing = set(spec['clips']) - {a.name for a in bpy.data.actions}
assert not missing, f'clips not in the blend: {missing}'



def save_images(images, name, textures):
    saved = set()
    for image in images:
        kind = image.name.rsplit('_', 1)[-1]
        kind = {'BC': 'color', 'N': 'normal', 'ORM': 'orm'}.get(kind, kind)
        if kind in textures:
            image.file_format = 'PNG'
            image.save(filepath=os.path.join(out, f'T_{name}_{kind}.png'))
            saved.add(kind)
    return saved


gear, of_gear = spec.get('gear', []), set()
for piece in gear:
    slots = bpy.data.objects[piece['object']].material_slots
    assert len(slots) == 1, f"{piece['object']} has {len(slots)} materials, a piece has one"
    images = {n.image for n in slots[0].material.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image}
    left = set(piece['textures']) - save_images(images, piece['name'], piece['textures'])
    assert not left, f"{piece['object']} has no {left}"
    of_gear |= images
save_images([i for i in bpy.data.images if i not in of_gear], name, spec['textures'])

for action in list(bpy.data.actions):
    if action.name not in spec['clips']:
        bpy.data.actions.remove(action)
rig.animation_data.action = None
for bone in rig.pose.bones:
    bone.matrix_basis.identity()
bpy.context.view_layer.update()
pieces = []
for piece in gear:  # where it is held in the pose the skeleton rests in, following one bone
    held = bpy.data.objects[piece['object']]
    data = bpy.data.meshes.new_from_object(held.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    data.transform(held.matrix_world)
    o = bpy.data.objects.new(piece['name'], data)
    bpy.context.collection.objects.link(o)
    assert piece['bone'] in rig.data.bones, f"no bone {piece['bone']}"
    o.vertex_groups.new(name=piece['bone']).add(range(len(data.vertices)), 1.0, 'REPLACE')
    o.modifiers.new('Armature', 'ARMATURE').object = rig
    o.parent, o.matrix_parent_inverse = rig, rig.matrix_world.inverted()
    pieces.append(o)
bpy.context.scene.unit_settings.scale_length = 0.01
rig.scale = [100 * size] * 3
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
for o in (rig, mesh, *pieces):
    o.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
for action in bpy.data.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    if fc.data_path.endswith('.location'):
                        for k in fc.keyframe_points:
                            for v in (k.co, k.handle_left, k.handle_right):
                                v[1] *= way
                        fc.update()
sent = dict(use_selection=True, object_types={'ARMATURE', 'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE',
            add_leaf_bones=False, path_mode='STRIP', mesh_smooth_type='FACE')
if spec.get('rest'):
    bpy.context.view_layer.update()
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, f'SK_{name}_Rest.fbx'), bake_anim=False, **sent)
rig.animation_data.action = bpy.data.actions[spec['idle']]
rig.animation_data.action_slot = rig.animation_data.action.slots[0]
points = [mesh.matrix_world @ v.co for v in mesh.data.vertices]
tall, wide = (max(p[i] for p in points) - min(p[i] for p in points) for i in (2, 0))
top = 0  # the highest the clips reach, for `top` in the unit's file
for clip in spec['clips']:
    rig.animation_data.action = bpy.data.actions[clip]
    for frame in range(*(round(x) for x in rig.animation_data.action.frame_range)):
        bpy.context.scene.frame_set(frame)
        for o in (mesh, *pieces):
            shown = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
            top = max(top, max((shown.matrix_world @ v.co).z for v in shown.data.vertices))
rig.animation_data.action = bpy.data.actions[spec['idle']]
bpy.context.scene.frame_set(1)
for o, file, clips in [(mesh, name, True), *((o, piece['name'], False) for o, piece in zip(pieces, gear))]:
    for other in (mesh, *pieces):
        other.select_set(other == o)
    bpy.ops.export_scene.fbx(
        filepath=os.path.join(out, f'SK_{file}.fbx'), bake_anim=clips, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False,
        bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0.0, **sent)
print('EXPORT', json.dumps({'height': round(tall, 1), 'width': round(wide, 1), 'top': round(top, 1), 'triangles': sum(len(p.vertices) - 2 for o in (mesh, *pieces) for p in o.data.polygons),
                            'bones': len(rig.data.bones), 'clips': {a.name: [round(x) for x in a.frame_range] for a in bpy.data.actions}}))
