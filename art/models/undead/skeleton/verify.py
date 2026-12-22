"""Run blender -b skeleton.blend --python-exit-code 1 -P verify.py."""
import bpy
import numpy as np

objects = bpy.data.objects
for side, condyle in [('', ''), ('.001', '.002')]:
    def extent(name):
        obj = objects[name + side]
        return [(obj.matrix_world @ v.co).z * 100 for v in obj.data.vertices]

    femur = max(extent('Femoral head')) - min((objects['Condyle' + condyle].matrix_world @ v.co).z * 100
                                                for v in objects['Condyle' + condyle].data.vertices)
    tibia = max(extent('Tibia')) - min(extent('Tibia'))
    print('Femur and tibia projected lengths in cm', femur, tibia)
    assert 45 < femur < 50 and 37 < tibia < 41, 'Check leg proportions'

rig = objects['Skeleton Rig']
assert rig.type == 'ARMATURE'
# Check actual vertices rather than rotated bounding boxes.
meshes = {}
for collection in ('Skeleton', 'Helmet', 'Sword', 'Shield'):
    for obj in bpy.data.collections[collection].objects:
        if obj.type == 'MESH':
            points = np.empty(3 * len(obj.data.vertices), dtype='f')
            obj.data.vertices.foreach_get('co', points)
            meshes[obj] = points.reshape(-1, 3)


def lowest_z(obj):
    row = obj.matrix_world[2]
    return (meshes[obj] @ np.array(row[:3], dtype='f')).min() + row[3]


for name in ('Walk', 'Attack', 'Death'):
    action = bpy.data.actions[name]
    assert action.use_fake_user
    rig.animation_data.action = action
    start, end = map(int, action.frame_range)
    samples = []
    for frame in range(start, end + 1):
        bpy.context.scene.frame_set(frame)
        floor = min(map(lowest_z, meshes))
        assert -.002 <= floor <= .005, (name, frame, floor)
        for item, bone in [('Sword', 'Hand.R'), ('Shield', 'Hand.L'), ('Helmet', 'Head')]:
            pivot = objects[item + ' pivot']
            assert pivot.parent == rig and pivot.parent_bone == bone
        samples.append([objects[n].matrix_world.copy() for n in
                        ('Grip', 'Heel', 'Cranium', 'Faceted lozenge')])
    assert max((pose[0].translation - samples[0][0].translation).length
               for pose in samples) > .08
    if name == 'Walk':
        assert max(p[1].translation.z for p in samples) > .09
        for first, last in zip(samples[0], samples[-1]):
            assert (first.translation - last.translation).length < .001
    if name == 'Attack':
        assert samples[10][0].translation.z > 1.6
        bpy.context.scene.frame_set(17)
        blade = objects['Double edged blade']
        assert min((blade.matrix_world @ v.co).y for v in blade.data.vertices) < -.8
        assert (samples[0][0].translation - samples[-1][0].translation).length < .001
    if name == 'Death':
        assert samples[-1][2].translation.z < .25
    print(name, start, end, 'PASS')
