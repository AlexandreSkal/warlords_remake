"""Run blender -b skeleton.blend --python-exit-code 1 -P verify.py."""
import bpy

objects = bpy.data.objects
for side in ('', '.001'):
    def extent(name):
        obj = objects[name + side]
        return [(obj.matrix_world @ v.co).z * 100 for v in obj.data.vertices]

    femur = max(extent('Femoral head')) - min(extent('Condyle'))
    tibia = max(extent('Tibia')) - min(extent('Tibia'))
    print('Femur and tibia projected lengths in cm', femur, tibia)
    assert 45 < femur < 50 and 37 < tibia < 41, 'Check leg proportions'
