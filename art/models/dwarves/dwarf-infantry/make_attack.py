"""Key the one-handed axe attack (action Attack) from the Idle start pose.

blender -b dwarf-infantry.blend --python-exit-code 1 -P make_attack.py -- [--save]

Also called by build_assembly.py. Every key starts from the pose of Idle
frame 1 and adds world-space rotations about each bone's head, parent before
child, so the first and last frames match Idle and the legs never move.
Timing and the hit frame come from clips.json; the motion design is in
README.md ("One-handed attack").
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
X = Vector((1, 0, 0))   # flex in the sagittal plane: negative = forward/up
Z = Vector((0, 0, 1))   # twist: negative turns the right shoulder back
Y = Vector((0, 1, 0))   # on upperarm_r, negative swings the raised arm out (-X)

# frame -> [(bone, axis, degrees)], applied in this order.
KEYS = {
    1: [],
    # Anticipation: weight shifts, axe lifts, shield comes up a little.
    5: [('spine_03', Z, -4), ('upperarm_r', X, -45), ('upperarm_r', Y, -8), ('lowerarm_r', X, -45), ('hand_r', X, -19),
        ('upperarm_l', X, -5), ('lowerarm_l', X, -8)],
    # Top of the wind-up: elbow high and out from the helmet, axe head cocked
    # back above it.
    11: [('spine_03', Z, -12), ('spine_03', X, -5), ('upperarm_r', X, -150), ('upperarm_r', Y, -18), ('lowerarm_r', X, -30),
         ('hand_r', X, 11), ('upperarm_l', X, -6), ('lowerarm_l', X, -10)],
    # Strike starts: slight drop of the elbow before the snap.
    12: [('spine_03', Z, -10), ('spine_03', X, -3), ('upperarm_r', X, -140), ('upperarm_r', Y, -18), ('lowerarm_r', X, -38),
         ('hand_r', X, 16), ('upperarm_l', X, -6), ('lowerarm_l', X, -10)],
    # Hit: arm forward and down, wrist snapped so the haft extends the arm,
    # torso turned and leaning into the blow.
    14: [('spine_03', Z, 8), ('spine_03', X, 12), ('upperarm_r', X, -55), ('lowerarm_r', X, -5),
         ('hand_r', X, 46), ('upperarm_l', X, -6), ('lowerarm_l', X, -10)],
    # Follow-through: axe keeps going down, then settles.
    16: [('spine_03', Z, 9), ('spine_03', X, 14), ('upperarm_r', X, -35), ('lowerarm_r', X, -5),
         ('hand_r', X, 51), ('upperarm_l', X, -6), ('lowerarm_l', X, -10)],
    22: [('spine_03', Z, 3), ('spine_03', X, 5), ('upperarm_r', X, -20), ('lowerarm_r', X, -15),
         ('hand_r', X, 14), ('upperarm_l', X, -3), ('lowerarm_l', X, -5)],
    29: [],
}


def clip_spec():
    with open(os.path.join(HERE, 'clips.json')) as f:
        return json.load(f)['Attack']


def _set_action(rig, act):
    rig.animation_data.action = act
    if act.slots:
        rig.animation_data.action_slot = act.slots[0]


def build(rig, scene, keys=KEYS):
    spec = clip_spec()
    f0, f1 = spec['frames']
    if min(keys) != f0 or max(keys) != f1:
        raise ValueError(f'KEYS span {min(keys)}-{max(keys)}, clips.json says {f0}-{f1}')
    idle = bpy.data.actions['Idle']
    _set_action(rig, idle)
    scene.frame_set(int(round(idle.frame_range[0])))
    start = {pb.name: pb.matrix_basis.copy() for pb in rig.pose.bones}

    old = bpy.data.actions.get('Attack')
    if old:
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new('Attack')
    act.use_fake_user = True
    _set_action(rig, act)
    prev = {}
    for frame in sorted(keys):
        for pb in rig.pose.bones:
            pb.rotation_mode = 'QUATERNION'
            pb.matrix_basis = start[pb.name]
        for bone, axis, deg in keys[frame]:
            bpy.context.view_layer.update()
            pb = rig.pose.bones[bone]
            world = rig.matrix_world @ pb.matrix
            head = world.translation.copy()
            rot = (Matrix.Translation(head) @ Matrix.Rotation(math.radians(deg), 4, axis)
                   @ Matrix.Translation(-head))
            pb.matrix = rig.matrix_world.inverted() @ rot @ world
        bpy.context.view_layer.update()
        for pb in rig.pose.bones:
            q = pb.rotation_quaternion
            if pb.name in prev and prev[pb.name].dot(q) < 0:
                q.negate()
            prev[pb.name] = q.copy()
            pb.keyframe_insert('rotation_quaternion', frame=frame, group=pb.name)
            pb.keyframe_insert('location', frame=frame, group=pb.name)
            pb.keyframe_insert('scale', frame=frame, group=pb.name)
    act.frame_range = (f0, f1)
    act.use_frame_range = True
    return act


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    rig = bpy.data.objects['DwarfRig']
    act = build(rig, bpy.context.scene)
    print('ATTACK', tuple(int(x) for x in act.frame_range))
    if '--save' in argv:
        bpy.ops.wm.save_mainfile(compress=True)
