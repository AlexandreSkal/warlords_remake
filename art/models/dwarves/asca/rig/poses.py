"""Poses of the Catapult that test its bones (T502); a starting point for its clips.

make(rig, name) sets the pose. Each bone: (degrees about its own X, Y, Z), then an optional move in metres and a size.
throw: arm, weight, cord, pouch in degrees against the WORLD, 0 = as at rest; + turns the long end of the arm up
and over to the front, and swings weight, cord and pouch to the rear.
"""
import math
from mathutils import Euler, Vector

WHEELS = ('wheel_fl', 'wheel_fr', 'wheel_rl', 'wheel_rr')
roll = lambda deg: {w: ((deg, 0, 0),) for w in WHEELS}
GONE = {'ball': ((0, 0, 0), (0, 0, 0), 0)}                                                       # size 0: the game flies its own ball
PATH = [(-6, 0, 0), (0, 0, 0), (40, 8, 40), (66, 32, 72), (90, 54, 115), (115, 70, 180), (135, 88, 218), (150, 100, 236)]      # arm, weight, cord of the shot
RELEASE, END = 115, 150                                                                          # degrees of the arm


def shot(arm):
    """(arm, weight, cord) on the way of the shot. The weight must swing to the rear with the arm, or it cuts the cross beams."""
    a, b = next((a, b) for a, b in zip(PATH, PATH[1:]) if arm <= b[0]); k = (arm - a[0]) / (b[0] - a[0]); return tuple(x + (y - x) * k for x, y in zip(a, b))


POSES = {
    'rest': dict(),                                                                               # the model itself, loaded; Idle
    'rolling': dict(throw=(1, 6, 9, 13), bones={**roll(75), 'body': ((1.0, .8, 0), (0, 0, .01))}),
    'rising': dict(throw=shot(66), bones={'body': ((-.8, 0, 0),)}),
    'release': dict(throw=shot(RELEASE), bones={'body': ((.8, 0, 0), (0, .02, 0))}),
    'end': dict(throw=shot(END), bones={**GONE, 'body': ((1.2, 0, 0), (0, -.02, 0))}),
    'winding': dict(throw=(60, 25, 15), bones={**GONE, 'winch': ((-120, 0, 0),), 'lever_l': ((-35, 0, 0),), 'lever_r': ((20, 0, 0),)}),
    'wreck': dict(throw=(12, 25, 8, 66), bones={'body': ((2, -4, 0), (0, 0, -.05)), 'tower_l': ((0, 112, 8), (.25, 0, .30)), 'tower_r': ((6, -34, 0),),
                  'wheel_fl': ((0, -86, 10), (.46, -.16, -.13)), 'wheel_fr': ((20, 0, 24), (-.22, -.12, 0)), 'wheel_rl': ((0, 0, -18), (.22, .16, 0)), 'wheel_rr': ((0, 86, 0), (-.46, .16, -.13))},
                  fall={'arm': (0, 0, -1.22), 'weight': (.05, -1.42, .35)}),
}


def throw(arm=0, weight=0, cord=0, pouch=None):
    return {'arm': ((arm, 0, 0),), 'weight': ((weight - arm, 0, 0),), 'cord': ((cord - arm, 0, 0),), 'pouch': (((cord if pouch is None else pouch) - cord, 0, 0),)}


def put(rig, turns):
    for b in rig.pose.bones:
        t = turns.get(b.name, ((0, 0, 0),)); b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = Euler([math.radians(a) for a in t[0]]).to_quaternion()
        b.location = Vector(t[1]) if len(t) > 1 else Vector(); b.scale = (t[2],) * 3 if len(t) > 2 else (1, 1, 1)


def make(rig, name):
    p = POSES[name]; turns = {**throw(*p.get('throw', ())), **p.get('bones', {})}
    for b, move in p.get('fall', {}).items(): turns[b] = (turns[b][0], move)
    put(rig, turns)
