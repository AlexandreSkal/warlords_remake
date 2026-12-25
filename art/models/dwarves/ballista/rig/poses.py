"""Poses of the Ballista that test its bones (T314); a starting point for its clips.

make(rig, name) sets the pose. Each bone: (degrees about its own X, Y, Z), then an optional move in metres
along its own axes. A turn about X rolls a wheel forward. LIMBS bends both limbs: + draws the tips to the rear.
"""
import math
from mathutils import Euler, Vector

WHEELS = ('wheel_fl', 'wheel_fr', 'wheel_rl', 'wheel_rr')
roll = lambda deg: {w: ((deg, 0, 0),) for w in WHEELS}
SHOT = dict(limbs=(-9, -14, -12), string=((0, 0, 0), (0, -1.36, 0)))                           # limbs open, string straight between the tips
POSES = {
    'loaded': dict(),                                                                            # the model itself; Idle
    'rolling': dict(bones={**roll(75), 'body': ((1.2, 1.0, 0), (0, 0, .012)), 'winch': ((0, 0, 0),)}),
    'drawn': dict(limbs=(5, 8, 8), bones={'winch': ((-140, 0, 0),), 'body': ((-.5, 0, 0),)}),       # just before the shot, as in WBC2 the bow closes
    'shot': dict(limbs=SHOT['limbs'], bones={'string': SHOT['string'], 'bolt': ((0, 0, 0), (0, -1.1, 0)), 'body': ((-2.0, 0, 0), (0, .03, 0)), 'stock': ((-2.5, 0, 0),)}),
    'empty': dict(limbs=SHOT['limbs'], bones={'string': SHOT['string'], 'bolt': ((0, 0, 0), (0, 0, 0), 0)}),   # size 0 hides the bolt, the game flies its own
    'wreck': dict(limbs=(-9, 25, 10), bones={'string': ((0, 0, 0), (0, -.35, -.10)), 'body': ((6, -5, 0), (0, 0, -.085)), 'stock': ((14, 0, 11), (0, 0, .02)), 'winch': ((35, 0, 9), (.05, .12, .02)),
                  'wheel_fl': ((0, 84, 10), (.42, -.20, -.02)), 'wheel_fr': ((20, 0, 24), (-.24, -.12, 0)), 'wheel_rl': ((0, 0, -18), (.26, .18, 0)), 'wheel_rr': ((0, -86, 0), (-.50, .16, -.02)), 'bolt': ((0, 6, -26), (.15, -.2, -.02))}),
}


def make(rig, name):
    p = POSES[name]; bend = {f'bow_{s}_0{i + 1}': ((0, 0, a * k),) for s, k in (('l', 1), ('r', -1)) for i, a in enumerate(p.get('limbs', (0, 0, 0)))}
    turns = {**bend, **p.get('bones', {})}
    for b in rig.pose.bones:
        t = turns.get(b.name, ((0, 0, 0),)); b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = Euler([math.radians(a) for a in t[0]]).to_quaternion()
        b.location = Vector(t[1]) if len(t) > 1 else Vector(); b.scale = (t[2],) * 3 if len(t) > 2 else (1, 1, 1)
