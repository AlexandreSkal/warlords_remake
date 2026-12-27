"""Poses of the Harpy that test her bones (T561); a starting point for her clips.

make(rig, name) sets the pose. body, arms and legs are turns in the world, as for every unit on the shared skeleton. legs:
(thigh, calf, shank, toes) in degrees from rest, + swings back; at rest the knee is folded and the claws hang.
arms: (upper arm, forearm, thumb side, hand) as directions for the left arm; the right one is its mirror unless arms_r is given.
wings: for each of the four bones (beat, fold) in degrees, added to the one before: beat + goes to her back, up when she
flies; fold + brings the tips to her feet. Both alike unless wings_r is given.
lift: how high the lowest claw is, in metres; she never stands in the game.
WBC2 (art/concepts/dwarves/aaha/wbc2-details.md): flies lying forward, arms reaching down in front, legs trailing; in the
attack she rears upright and rakes with both feet and the hands.
"""
import importlib.util, os
import bpy
from mathutils import Vector as V
_s = importlib.util.spec_from_file_location('infantry_poses', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light/poses.py'))
base = importlib.util.module_from_spec(_s); _s.loader.exec_module(base)
turn, aim, apply, LEFT, RIGHT, FWD = base.turn, base.aim, base.apply, base.LEFT, base.RIGHT, base.FWD
from harpy import WINGS

POSES = {
    'hover': dict(lift=1.2, trunk=(6, 4, 6, 0), legs=((8, 2, 4, 0), (-10, -6, 0, 0)), arms=((.62, -.10, -.78), (.40, -.40, -.82), (-.35, -.94, .1), (.30, -.45, -.84)), wings=((14, -4), (8, 0), (-8, 0), (-12, 0))),
    'glide': dict(lift=1.6, trunk=(66, 58, 34, 8), legs=((84, 52, 74, 60), (98, 66, 86, 70)), arms=((.34, -.55, -.76), (.10, -.45, -.89), (-.80, -.55, .2), (.02, -.60, -.80)), wings=((14, -10), (6, -8), (-6, -4), (-12, 4))),
    'up': dict(lift=1.6, trunk=(62, 52, 30, 6), legs=((80, 48, 70, 60), (94, 62, 82, 70)), arms=((.34, -.55, -.76), (.10, -.45, -.89), (-.80, -.55, .2), (.02, -.60, -.80)), wings=((42, -6), (18, -4), (-12, 0), (-20, 4))),
    'down': dict(lift=1.6, trunk=(70, 62, 38, 10), legs=((88, 56, 78, 60), (102, 70, 90, 70)), arms=((.34, -.55, -.76), (.10, -.45, -.89), (-.80, -.55, .2), (.02, -.60, -.80)), wings=((-10, -10), (-26, -8), (-14, 0), (12, 4))),
    'rear': dict(lift=1.2, trunk=(-6, -14, -10, 8), legs=((-24, -10, -16, -10), (-36, -22, -28, -10)), arms=((.62, -.12, .78), (.24, -.62, .75), (-.95, -.1, .2), (.18, -.90, .40)), wings=((40, -10), (12, -4), (-10, 0), (-14, 0))),
    'rake': dict(lift=.5, trunk=(-20, 4, 16, 18), legs=((-50, -66, -52, -46), (-38, -50, -38, -40)), arms=((.40, -.84, -.36), (.05, -.86, -.50), (-.90, -.10, .2), (.02, -.72, -.70)), arms_r=((.55, -.62, .56), (.12, -.94, .30), (-.90, .05, .3), (.05, -.98, -.10)), wings=((4, -6), (-16, -4), (-6, 0), (10, 4))),
    'fallen': dict(lift=0, trunk=(86, 88, 86, 80), legs=((94, 72, 92, 82), (90, 60, 84, 80)), arms=((.80, -.58, -.04), (.40, -.91, -.04), (-.91, -.40, 0), (.35, -.94, -.02)), arms_r=((.93, .30, -.04), (.80, -.60, -.04), (-.60, -.80, 0), (.75, -.66, -.02)),
                   wings=((-4, 4), (-6, 6), (0, 6), (2, 6)), wings_r=((-2, 14), (-6, 12), (0, 10), (2, 8))),
}


def all_bones(rig): return [{'name': b.name, 'parent': b.parent.name if b.parent else None} for b in rig.data.bones]


def turns_of(p):
    hips, chest, neck, head = p['trunk']; mid = lambda t: turn(hips + (chest - hips) * t)
    r = {'pelvis': turn(hips), 'spine_01': mid(.3), 'spine_02': mid(.65), 'spine_03': turn(chest), 'neck_01': turn(neck), 'head': turn(head)}
    for i, s in enumerate('lr'):
        k = 1 if s == 'l' else -1; m = lambda v: V((v[0] * k, v[1], v[2])); up, fore, thumb, hand = map(m, p.get('arms_r', p['arms']) if s == 'r' else p['arms']); out = LEFT if k == 1 else RIGHT
        r['upperarm_' + s] = aim(up, thumb, out, FWD); r['lowerarm_' + s] = aim(fore, thumb, out, FWD); r['hand_' + s] = aim(hand, thumb, out, FWD)
        r.update(zip((b + s for b in ('thigh_', 'calf_', 'foot_', 'ball_')), map(turn, p['legs'][i])))
        t = r['spine_03']
        for b, (beat, fold) in zip(WINGS[s], p.get('wings_r', p['wings']) if s == 'r' else p['wings']): t = t @ turn(0, fold * k, beat * k); r[b] = t
    return r


def make(rig, name):
    p = POSES[name]; apply(rig, turns_of(p), all_bones(rig)); o = next(x for x in bpy.data.objects if x.type == 'MESH' and x.parent == rig)
    low = min(v.co.z for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices if body(o, v.index))
    q = rig.pose.bones['pelvis']; q.location += rig.data.bones['pelvis'].matrix_local.to_3x3().inverted() @ V((0, 0, p['lift'] - low)); bpy.context.view_layer.update()


def body(o, i): return o.data.attributes['part'].data[i].value == 0
