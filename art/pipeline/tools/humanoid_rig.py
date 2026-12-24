"""Build the shared humanoid skeleton (art/pipeline/skeletons/humanoid.json) on a unit's own joints (T168).

    from humanoid_rig import build_armature, copy_action
    rig = build_armature({'pelvis': (0, .02, .70), 'upperarm_l': (...), ...})

Joint positions are metres in armature space, unit facing -Y in T-pose. A
missing right side is mirrored from the left; `root` is the origin.
"""
import json, os
import bpy
from mathutils import Matrix, Vector

SKELETON = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skeletons', 'humanoid.json')))
BONES = SKELETON['bones']


def build_armature(joints):
    joints = {'root': (0, 0, 0), **{k: tuple(v) for k, v in joints.items()}}
    for b in BONES:
        if b['name'] not in joints:
            x, y, z = joints[b['name'][:-2] + '_l']; joints[b['name']] = (-x, y, z)
    data = bpy.data.armatures.new(SKELETON['object']); rig = bpy.data.objects.new(SKELETON['object'], data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    for b in BONES:
        e = data.edit_bones.new(b['name']); m = Matrix(b['axes']); h = Vector(joints[b['name']])
        e.head = h; e.tail = h + m.col[1].normalized() * .08; e.align_roll(m.col[2])
        if b['parent']: e.parent = data.edit_bones[b['parent']]
    bpy.ops.object.mode_set(mode='OBJECT')
    return rig


def copy_action(source_rig, action, rig, name, frames=None, step=1):
    """Copy a clip of the T130 dwarf rig: same rotations in the world, pelvis travel scaled by its height."""
    sc = bpy.context.scene; source_rig.animation_data_create(); source_rig.animation_data.action = action
    if action.slots: source_rig.animation_data.action_slot = action.slots[0]
    act = bpy.data.actions.new(name); rig.animation_data_create(); rig.animation_data.action = act
    k = rig.data.bones['pelvis'].head_local.z / source_rig.data.bones['pelvis'].head_local.z
    f0, f1 = frames or (int(action.frame_range[0]), int(action.frame_range[1]))
    for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'
    last = {}
    for f in range(f0, f1 + 1, step):
        sc.frame_set(f); world = {}
        for b in BONES:
            s = source_rig.pose.bones[b['from']]; rest = source_rig.data.bones[b['from']].matrix_local
            turn = s.matrix.to_3x3() @ rest.to_3x3().inverted(); mine = rig.data.bones[b['name']].matrix_local
            world[b['name']] = turn @ mine.to_3x3()
            p = rig.pose.bones[b['name']]; par = b['parent']
            local = mine.to_3x3() if not par else rig.data.bones[par].matrix_local.to_3x3().inverted() @ mine.to_3x3()
            q = (local.inverted() @ (world[par].inverted() @ world[b['name']] if par else world[b['name']])).to_quaternion()
            if b['name'] in last and q.dot(last[b['name']]) < 0: q.negate()
            last[b['name']] = q; p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=f)
            if b['name'] == 'pelvis':
                p.location = mine.to_3x3().inverted() @ ((s.matrix.translation - rest.translation) * k); p.keyframe_insert('location', frame=f)
    return act
