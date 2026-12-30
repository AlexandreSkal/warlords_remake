"""Poses of the Axe Woman that test the grips, the coat and the cape (T606); a starting point for her clips.

make(rig, grip, name, bones) gives ({bone: turn from rest in the world}, info) for apply() of the Dwarf Infantry, as in the Dwarf
Hero. put(rig, grip, name, bones) also turns the bones of the cape; it leaves the rig in the pose.
"""
import importlib.util, math, os
from mathutils import Matrix, Vector
_s = importlib.util.spec_from_file_location('hero_poses', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-hero/rig/poses.py'))
hero = importlib.util.module_from_spec(_s); _s.loader.exec_module(hero)
basis, turn, apply, arm, STAND, STANCE = hero.basis, hero.turn, hero.apply, hero.arm, hero.STAND, hero.STANCE
STEP = {'thigh_l': turn(-28), 'calf_l': turn(-6), 'foot_l': turn(-6), 'thigh_r': turn(20), 'calf_r': turn(46), 'foot_r': turn(34), 'ball_r': turn(10)}
# trunk and legs; r is the axe, l the standard: place of the hand, where the head of the piece points, where its front looks, elbow; cape: degrees each bone swings back
POSES = {
    'guard': dict(body={**STAND, 'spine_03': turn(2), 'neck_01': turn(2), 'head': turn(0)}, r=((-.46, -.21, .86), (-.12, -.50, .88), (-.5, -.8, -.4), (-.5, .9, -.3)), l=((.41, -.21, .84), (0, 0, 1), (.25, -1, 0), (.3, 1, -.2)), cape=(0, 0, 0), planted=True),
    'raised': dict(body={**STAND, 'spine_03': turn(-3), 'clavicle_r': turn(0, 20), 'neck_01': turn(0), 'head': turn(-3)}, r=((-.50, -.18, 1.41), (-.42, .05, .90), (-.6, -.8, 0), (-.9, .2, -.4)), l=((.44, -.19, .835), (.10, 0, 1), (.35, -1, 0), (.3, 1, -.2)), cape=(2, 2, 0), planted=True),
    'strike': dict(body={**STANCE, 'spine_01': turn(6), 'spine_02': turn(12, 0, 8), 'spine_03': turn(20, 0, 18), 'clavicle_r': turn(8, 0, 20), 'neck_01': turn(12), 'head': turn(6)}, r=((-.21, -.47, .86), (.30, -.86, .32), (.15, -.35, -.92), (-.7, .7, -.4)), l=((.42, -.16, .835), (.04, .03, 1), (.35, -1, 0), (.3, 1, -.2)), cape=(6, 4, 2), planted=True),
    'stride': dict(body={**STEP, 'spine_02': turn(5, 0, 4), 'spine_03': turn(8, 0, 6), 'neck_01': turn(4), 'head': turn(1)}, r=((-.45, -.07, .76), (-.08, -.88, .45), (-.3, -.4, -.88), (-.3, 1, -.2)), l=((.40, -.25, .98), (.02, -.12, 1), (0, -1, 0), (.4, 1, -.2)), cape=(14, 12, 8), planted=False),
}


def make(rig, grip, name, bones):
    p = POSES[name]; turns = dict(p['body']); turns.setdefault('pelvis', turn(0)); apply(rig, turns, bones); info = {}
    for side, piece in (('r', 'axe'), ('l', 'standard')):
        at, head, front, elbow = p[side]; g = grip[side]
        info[side] = arm(rig, turns, side, basis(head, front) @ basis(g['along'], g['away']).inverted(), (Vector(g['at']), at, elbow))
    return turns, info


def swing(rig, degrees):
    """Turn each bone of the cape by so many degrees more: + is away from her back."""
    for i, d in enumerate(degrees, 1): b = rig.pose.bones[f'cape_0{i}']; b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = Matrix.Rotation(math.radians(d), 3, 'X').to_quaternion()


def put(rig, grip, name, bones):
    turns, info = make(rig, grip, name, bones); apply(rig, turns, bones); swing(rig, POSES[name]['cape']); return info
