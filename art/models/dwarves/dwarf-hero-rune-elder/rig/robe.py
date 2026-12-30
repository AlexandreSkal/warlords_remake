"""Two bones for the robe of the Rune Elder (T617): the middle of its front goes with the leg that is ahead, the middle of its back
with the one behind, as cloth pushed by the knees does; the mean of both legs let the knees come through the blue panel.

add(rig)            in edit mode: robe_f and robe_b, on the pelvis, hinged at the hips
angles(rig)         of the pose shown: degrees each has to turn, forward +
turn(rig, a)        puts them there
"""
import math
from mathutils import Matrix, Quaternion, Vector
BONES = ('robe_f', 'robe_b'); HINGE = (0, -.004, .710)


def add(rig):
    for name, y in zip(BONES, (-.10, .10)):
        e = rig.data.edit_bones.new(name); e.head = Vector(HINGE); e.tail = Vector((0, HINGE[1] + y, .42)); e.align_roll(Vector((0, -1, 0))); e.parent = rig.data.edit_bones['pelvis']; e.use_connect = False


def angles(rig):
    p = rig.pose.bones; pelvis = (p['pelvis'].matrix.to_3x3() @ p['pelvis'].bone.matrix_local.to_3x3().inverted()).inverted(); a = []
    for s in ('_l', '_r'):
        hip, knee, ankle = (p[b + s].matrix.translation for b in ('thigh', 'calf', 'foot'))
        for at in (knee, knee.lerp(ankle, .5)): v = pelvis @ (at - hip); a.append(math.degrees(math.atan2(-v.y, -v.z)))
    return .85 * min(max(max(a), 0), 95), .85 * max(min(min(a), 0), -60)        # not all the way: the hem has to reach from one leg to the other


def turn(rig, a):
    for b, deg in zip(BONES, a):
        rest = rig.data.bones[b].matrix_local.to_3x3(); p = rig.pose.bones[b]; p.rotation_mode = 'QUATERNION'
        p.rotation_quaternion = (rest.inverted() @ Matrix.Rotation(-math.radians(deg), 3, 'X') @ rest).to_quaternion()
