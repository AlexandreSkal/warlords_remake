"""Export the Dwarf Infantry for Unreal: body with actions, gear as skinned pieces.

blender -b --factory-startup --python-exit-code 1 -P export_dwarf_infantry.py -- <out_dir> [blend]

<blend> defaults to art/models/dwarves/dwarf-infantry/dwarf-infantry.blend.
Writes, in centimetres with armature and bone scale 1 (Unreal reads
1 unit = 1 cm):
  SK_DwarfInfantry.fbx            rig, body, actions Idle, Walk, Attack
  SK_DwarfInfantry_<gear id>.fbx  rig and one gear piece, every vertex
                                  weighted 1.0 to its socket's bone
Unreal has no sockets from Blender empties, so each gear piece becomes a
skeletal mesh on the dwarf skeleton that follows the body by leader pose.
The gear sits where the socket puts it in the rest pose. The source blend
is not changed. Prints EXPORT {...} with the summary.
"""
import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
MODEL = os.path.join(REPO, 'art', 'models', 'dwarves', 'dwarf-infantry')
args = sys.argv[sys.argv.index('--') + 1:]
OUT = os.path.abspath(args[0])
BLEND = args[1] if len(args) > 1 else os.path.join(MODEL, 'dwarf-infantry.blend')
ACTIONS = ('Idle', 'Walk', 'Attack')
RIG, BODY = 'DwarfRig', 'DwarfBody'
CM = 100.0


def fcurves(action):
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                yield from bag.fcurves


def gear_bones():
    with open(os.path.join(MODEL, 'gear-tiers.json')) as f:
        t = json.load(f)
    out = {}
    for sock, gid in t.get('base', {}).items():
        out[gid] = t['sockets'][sock]['bone']
    for levels in t['tracks'].values():
        for slots in levels.values():
            for sock, gid in slots.items():
                out[gid] = t['sockets'][sock]['bone']
    return out


def export(path, objects, animated):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.fbx(
        filepath=path,
        use_selection=True,
        object_types={'ARMATURE', 'MESH'},
        apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_NONE',
        add_leaf_bones=False,
        bake_anim=animated,
        bake_anim_use_all_actions=animated,
        bake_anim_use_nla_strips=False,
        bake_anim_force_startend_keying=True,
        bake_anim_simplify_factor=0.0,
        path_mode='COPY',
        embed_textures=True,
        mesh_smooth_type='FACE',
    )


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    os.makedirs(OUT, exist_ok=True)
    scene = bpy.context.scene
    rig = bpy.data.objects[RIG]
    body = bpy.data.objects[BODY]

    for act in list(bpy.data.actions):
        if act.name not in ACTIONS:
            bpy.data.actions.remove(act)
    rig.animation_data.action = None
    for pb in rig.pose.bones:
        pb.matrix_basis.identity()
    for coll in bpy.data.collections:
        coll.hide_viewport = coll.hide_render = False
    for lc in bpy.context.view_layer.layer_collection.children:
        lc.exclude = False
        for sub in lc.children:
            sub.exclude = False
            sub.hide_viewport = False
        lc.hide_viewport = False
    bpy.context.view_layer.update()

    # Gear: bake the rest-pose placement into the mesh, skin it to its bone.
    gear = {}
    for gid, bone in gear_bones().items():
        o = bpy.data.objects[gid]
        o.hide_set(False)
        o.hide_viewport = False
        world = o.matrix_world.copy()
        o.parent = None
        o.data = o.data.copy()
        o.data.transform(world)
        o.matrix_world.identity()
        o.vertex_groups.clear()
        vg = o.vertex_groups.new(name=bone)
        vg.add(range(len(o.data.vertices)), 1.0, 'REPLACE')
        mod = o.modifiers.new('Armature', 'ARMATURE')
        mod.object = rig
        o.parent = rig
        gear[gid] = o
    for o in list(bpy.data.objects):
        if o.type == 'EMPTY':
            bpy.data.objects.remove(o)

    # Centimetres: scene unit 0.01, everything scaled 100 and applied, so the
    # armature and its bones have scale 1; pose location keys follow.
    scene.unit_settings.scale_length = 0.01
    rig.scale = (CM, CM, CM)
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    for o in [rig, body, *gear.values()]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    for act in bpy.data.actions:
        for fc in fcurves(act):
            if fc.data_path.endswith('.location'):
                for k in fc.keyframe_points:
                    k.co[1] *= CM
                    k.handle_left[1] *= CM
                    k.handle_right[1] *= CM
                fc.update()

    summary = {'files': [], 'actions': {}, 'height_cm': None}
    zs = [(body.matrix_world @ v.co).z for v in body.data.vertices]
    summary['height_cm'] = round(max(zs) - min(zs), 1)
    for act in bpy.data.actions:
        summary['actions'][act.name] = [int(round(x)) for x in act.frame_range]
    rig.animation_data.action = bpy.data.actions['Idle']
    rig.animation_data.action_slot = bpy.data.actions['Idle'].slots[0]

    path = os.path.join(OUT, 'SK_DwarfInfantry.fbx')
    export(path, [rig, body], True)
    summary['files'].append(os.path.basename(path))
    rig.animation_data.action = None
    for pb in rig.pose.bones:
        pb.matrix_basis.identity()
    for gid, o in sorted(gear.items()):
        path = os.path.join(OUT, f'SK_DwarfInfantry_{gid}.fbx')
        export(path, [rig, o], False)
        summary['files'].append(os.path.basename(path))
    print('EXPORT ' + json.dumps(summary))


main()
