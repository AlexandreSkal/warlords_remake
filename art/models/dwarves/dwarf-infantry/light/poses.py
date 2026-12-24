"""Poses of the joined Dwarf Infantry (T168): the ready stance and the stretch tests used to check the weights.

Directions are in the world (unit facing -Y): `aim` turns a bone so that it
points along `to` and its rest direction `side0` ends along `side`.
"""
import math
from mathutils import Matrix, Vector

LEFT, RIGHT, FWD, BACK, UP, DOWN = (Vector(v) for v in ((1, 0, 0), (-1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1)))


def basis(a, b):
    a = Vector(a).normalized(); b = Vector(b); b = (b - a * b.dot(a)).normalized(); return Matrix((a, b, a.cross(b))).transposed()


def aim(to, side, from_, side0):
    return basis(to, side) @ basis(from_, side0).inverted()


def turn(x=0, y=0, z=0):
    """Degrees: x leans forward, y leans to the unit's left, z turns to its left."""
    return Matrix.Rotation(math.radians(z), 3, 'Z') @ Matrix.Rotation(math.radians(y), 3, 'Y') @ Matrix.Rotation(math.radians(x), 3, 'X')


def arms(l_up, l_fore, l_top, r_up, r_fore, r_blade, chest=None):
    """Arms by direction. l_top: where the top of the shield points; r_blade: where the axe head points."""
    m = {'upperarm_l': aim(l_up, l_top, LEFT, FWD), 'lowerarm_l': aim(l_fore, l_top, LEFT, FWD),
         'upperarm_r': aim(r_up, r_blade, RIGHT, FWD), 'lowerarm_r': aim(r_fore, r_blade, RIGHT, FWD)}
    m['hand_l'] = m['lowerarm_l']; m['hand_r'] = m['lowerarm_r']; return m


READY = {'spine_02': turn(3), 'spine_03': turn(4), 'neck_01': turn(2), 'head': turn(0),
         'clavicle_l': aim((1, 0, -.18), FWD, LEFT, FWD), 'clavicle_r': aim((-1, 0, -.18), FWD, RIGHT, FWD),
         **arms((.52, -.18, -.83), (-.42, -.90, .10), (0, -.10, 1), (-.50, .02, -.86), (-.34, -.62, -.70), (-.10, -.80, .55)),
         'thigh_l': turn(-6, -3), 'calf_l': turn(8), 'foot_l': turn(0), 'thigh_r': turn(4, 3), 'calf_r': turn(14), 'foot_r': turn(0), 'ball_l': turn(0), 'ball_r': turn(0)}
DOWN_ARMS = {**arms((.30, 0, -.95), (.15, -.12, -.98), (0, -1, 0), (-.30, 0, -.95), (-.15, -.12, -.98), (0, -1, 0))}
STEP = {**READY, 'thigh_l': turn(-32), 'calf_l': turn(-8), 'foot_l': turn(-6), 'thigh_r': turn(24), 'calf_r': turn(52), 'foot_r': turn(38), 'ball_r': turn(10)}
RAISED = {**READY, 'spine_03': turn(-8, 0, -14), 'clavicle_r': aim((-1, 0, .35), FWD, RIGHT, FWD),
          'upperarm_r': aim((-.62, .10, .78), (0, .5, .6), RIGHT, FWD), 'lowerarm_r': aim((.10, .20, .97), (0, 1, .1), RIGHT, FWD), 'hand_r': aim((.10, .20, .97), (0, 1, .1), RIGHT, FWD)}
STRIKE = {**READY, 'spine_02': turn(12), 'spine_03': turn(20, 0, 16), 'head': turn(6), 'clavicle_r': aim((-1, -.35, 0), FWD, RIGHT, FWD),
          'upperarm_r': aim((-.35, -.90, -.10), UP, RIGHT, FWD), 'lowerarm_r': aim((-.08, -.95, -.30), (0, -.5, .9), RIGHT, FWD), 'hand_r': aim((-.05, -.85, -.55), (0, -.8, .6), RIGHT, FWD)}


def apply(rig, pose, bones, frame=None):
    """World turns from rest; a bone without one follows its parent. The lower foot stands on the floor."""
    world = {}
    for b in bones:
        n, par = b['name'], b['parent']; p = rig.pose.bones[n]; p.rotation_mode = 'QUATERNION'
        rest = rig.data.bones[n].matrix_local.to_3x3(); world[n] = pose[n] if n in pose else world[par] if par else Matrix.Identity(3)
        q = (rest.inverted() @ ((world[par].inverted() if par else Matrix.Identity(3)) @ world[n]) @ rest).to_quaternion()
        p.rotation_quaternion = q; p.location = (0, 0, 0)
        if frame is not None: p.keyframe_insert('rotation_quaternion', frame=frame)
    import bpy
    bpy.context.view_layer.update()
    drop = min(rig.pose.bones[k + s].matrix.translation.z - rig.data.bones[k + s].head_local.z for k in ('foot_', 'ball_') for s in 'lr')
    p = rig.pose.bones['pelvis']; p.location = rig.data.bones['pelvis'].matrix_local.to_3x3().inverted() @ Vector((0, 0, -drop))
    if frame is not None: p.keyframe_insert('location', frame=frame)
    bpy.context.view_layer.update()
