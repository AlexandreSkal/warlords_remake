"""Poses of the Battering Ram that test its bones (T426); a starting point for its clips.

make(rig, name) sets the pose. Each bone: (degrees about its own X, Y, Z), then an optional move in metres.
swing: degrees of both slings, + to the rear; the log turns back by as much and stays level,
and the loose rope ends trail behind it, or they go through the cross beams.
lean: degrees of the three frames, + forward; the pole turns back by as much and stays level.
"""
import math
from mathutils import Euler, Vector

WHEELS = ('wheel_fl', 'wheel_fr', 'wheel_ml', 'wheel_mr', 'wheel_rl', 'wheel_rr')
roll = lambda deg: {w: ((deg, 0, 0),) for w in WHEELS}
BACK, HIT = 32, -36
POSES = {
    'rest': dict(),                                                                               # the model itself; Idle
    'rolling': dict(swing=-5, bones={**roll(75), 'body': ((1.0, .8, 0), (0, 0, .01))}),
    'back': dict(swing=BACK, bones={'body': ((-.6, 0, 0), (0, .01, 0))}),
    'hit': dict(swing=HIT, bones={'body': ((.8, 0, 0), (0, -.02, 0))}),
    'wreck': dict(lean=58, swing=76, bones={'body': ((4, 5, 0), (0, 0, -.10)), 'head': ((-6, 18, 5), (0, -.06, 0)),
                  'wheel_fl': ((0, -86, 10), (.46, -.16, -.24)), 'wheel_fr': ((20, 0, 24), (-.22, -.12, 0)), 'wheel_ml': ((0, 0, 0),), 'wheel_mr': ((0, 0, 8), (-.06, 0, 0)),
                  'wheel_rl': ((0, 0, -18), (.22, .16, 0)), 'wheel_rr': ((0, 86, 0), (-.46, .16, -.24))}),
}


def swing(deg): return {'sling_f': ((deg, 0, 0),), 'sling_r': ((deg, 0, 0),), 'log': ((-deg, 0, 0),), **{e: ((max(-75, min(75, -3 * deg)), 0, 0),) for e in ('ends_f', 'ends_r')}}
def lean(deg): return {**{f: ((deg, 0, 0),) for f in ('frame_f', 'frame_m', 'frame_r')}, 'pole': ((-deg, 0, 0),)}


def put(rig, turns):
    for b in rig.pose.bones:
        t = turns.get(b.name, ((0, 0, 0),)); b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = Euler([math.radians(a) for a in t[0]]).to_quaternion()
        b.location = Vector(t[1]) if len(t) > 1 else Vector(); b.scale = (1, 1, 1)


def make(rig, name): p = POSES[name]; put(rig, {**swing(p.get('swing', 0)), **lean(p.get('lean', 0)), **p.get('bones', {})})
