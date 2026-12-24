"""Poses of the Dwarf Berserker that test the weights (T228); a starting point for his clips.

make(rig, name, bones) sets the pose and returns {bone: turn from rest in the world}. The arms are given by
direction: where the upper arm and the forearm point, and where the spikes of the blade look. The hand goes
on with the forearm: the blade runs beside the fist, so a bent wrist would push it into the iron.
"""
import importlib.util, math, os
from mathutils import Matrix, Vector
_s = importlib.util.spec_from_file_location('infantry_poses', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light/poses.py'))
base = importlib.util.module_from_spec(_s); _s.loader.exec_module(base)
turn, aim, apply, LEFT, RIGHT, UP = base.turn, base.aim, base.apply, base.LEFT, base.RIGHT, base.UP
STAND = {'thigh_l': turn(-5, -3), 'calf_l': turn(8), 'foot_l': turn(0), 'thigh_r': turn(4, 3), 'calf_r': turn(12), 'foot_r': turn(0), 'ball_l': turn(0), 'ball_r': turn(0)}
STANCE = {'thigh_l': turn(-28, -6), 'calf_l': turn(12), 'foot_l': turn(0), 'thigh_r': turn(16, 8), 'calf_r': turn(28), 'foot_r': turn(0, 0, -25), 'ball_l': turn(0), 'ball_r': turn(0, 0, -25)}
STEP = {'thigh_l': turn(-32), 'calf_l': turn(-6), 'foot_l': turn(-6), 'thigh_r': turn(24), 'calf_r': turn(50), 'foot_r': turn(38), 'ball_r': turn(10)}
mirror = lambda a: tuple((-v[0], *v[1:]) for v in a)
HANG = ((.50, .10, -.86), (.12, -.30, -.95), (1, 0, .1))
# each arm: upper arm, forearm, spikes; the edge of the blade is on the other side of the spikes
POSES = {
    'stand': dict(body={**STAND, 'spine_03': turn(4), 'neck_01': turn(2), 'head': turn(0)}, l=HANG, r=mirror(HANG)),
    'raised': dict(body={**STAND, 'spine_03': turn(-6), 'clavicle_l': turn(0, -16), 'clavicle_r': turn(0, 16), 'neck_01': turn(-2), 'head': turn(0)},
                   l=((.93, -.10, .36), (.22, -.12, .97), (1, .15, 0)), r=mirror(((.93, -.10, .36), (.22, -.12, .97), (1, .15, 0)))),
    'slash': dict(body={**STANCE, 'spine_01': turn(4), 'spine_02': turn(8, 0, 12), 'spine_03': turn(12, 0, 26), 'clavicle_r': turn(8, 0, 34), 'neck_01': turn(6, 0, 10), 'head': turn(4)},
                  r=((-.45, -.88, -.12), (.15, -.98, -.10), (-1, -.1, .15)), l=((.80, .35, -.50), (.45, -.55, -.70), (.8, .3, .3))),
    'crouch': dict(body={'thigh_l': turn(-62, -8), 'calf_l': turn(30), 'foot_l': turn(0), 'thigh_r': turn(-34, 10), 'calf_r': turn(46), 'foot_r': turn(0), 'ball_l': turn(0), 'ball_r': turn(0),
                         'spine_01': turn(12), 'spine_02': turn(20), 'spine_03': turn(28), 'neck_01': turn(16), 'head': turn(8)}, l=((.62, -.35, -.70), (.30, -.88, -.36), (.9, .1, .4)), r=mirror(((.62, -.35, -.70), (.30, -.88, -.36), (.9, .1, .4)))),
    'stride': dict(body={**STEP, 'spine_02': turn(6, 0, 6), 'spine_03': turn(10, 0, 10), 'neck_01': turn(4), 'head': turn(2)}, r=((-.52, -.38, -.76), (-.16, -.72, -.68), (-1, .1, .1)), l=((.56, .42, -.72), (.34, .10, -.93), (1, .1, .3))),
}


def make(rig, name, bones):
    p = POSES[name]; turns = dict(p['body']); turns.setdefault('pelvis', turn(0)); apply(rig, turns, bones)
    for q, side in (('l', LEFT), ('r', RIGHT)):
        up, fore, spikes = p[q]; low = aim(fore, spikes, side, UP); held = turns.get('clavicle_' + q, turns['spine_03'])
        u, f = Vector(up).normalized(), Vector(fore).normalized()
        swing = (held @ side).rotation_difference(u).to_matrix() @ held                          # upper arm without a roll of its own
        lift = u.rotation_difference(f).to_matrix() @ swing; d = (low @ lift.inverted()).to_quaternion()
        roll = 2 * math.atan2(Vector((d.x, d.y, d.z)).dot(f), d.w); roll = (roll + math.pi) % (2 * math.pi) - math.pi
        turns['upperarm_' + q] = Matrix.Rotation(roll * .5, 3, u) @ swing; turns['lowerarm_' + q] = turns['hand_' + q] = low      # the upper arm takes half of the roll
        print(name, q, 'roll of the forearm', round(math.degrees(roll)))
    apply(rig, turns, bones); return turns
