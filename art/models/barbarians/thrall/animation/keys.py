"""Clips of the Thrall after the WBC2 unit ABBX (T648), read by art/models/humans/kit/make_clips.py; the words of a key are explained there.
Bare hands: body and arms are captured motion in every clip. He has no building clip: in WBC2 the unit disappears while it builds."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
from captured import Mocap, Take

FOOT_OUT, ANKLE, LEG = 9, .100, .860
REST = dict(pelvis=(0, 0, 0), hips=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), foot_l=(0, .19, ANKLE, 0), foot_r=(0, -.19, ANKLE, 0),
            lu=(.05, .40, -.92), lf=(.40, .10, -.90), lt=(1, 0, .3), ru=(.05, -.40, -.92), rf=(.40, -.10, -.90), rt=(1, 0, .3), shoulders=(0, 0, 0, 0))
STAND = Mocap(LEG, 'brute-stand', frames=56, reach=.75, side=.75, head=6, upright=14, open=6, up=.07); STAND.press = True
WALK = Mocap(LEG, 'heavyset-walk', 'swing-shoulders-walk', mix=.4, frames=28, reach=1.08, lift=1.1, head=6, open=10)
RUN = Mocap(LEG, 'easy-run', frames=17, head=8, open=10)
HOOK = Take(LEG, STAND, 'big-hook', [(1, 0), (7, 3), (11, 4.4), (13, 5), (15, 5.6), (17, 6.2), (19, 6.9), (21, 7.8), (25, 11), (30, 15), (37, 21), (44, 25)], into=(1, 10), out=(32, 44), open=8, wide=(.35, -.35, .15), step=.06)
FALL = Take(LEG, STAND, 'slip-back', [(1, 4), (6, 11), (14, 20), (20, 26), (28, 34), (36, 42), (48, 50)], into=(1, 6), open=12)
LIMITS = {'Attack': dict(arm=.40), 'Death': dict(trunk=.30)}      # metres between two frames: a real blow
on = lambda c: {1: {}, c.frames + 1: {}}
CLIPS = {
    'Walk': dict(loop=True, source='w', mocap=WALK, drop=.020, keys=on(WALK)),
    # The way to move at his balance speed
    'Run': dict(loop=True, source='own', mocap=RUN, drop=.010, grip=.25, lock=True, keys=on(RUN)),
    'Idle': dict(loop=True, source='stand', mocap=STAND, keys=on(STAND)),
    # Sheet f: draws back his fist and steps into a great blow with it.
    'Attack': dict(loop=False, source='f', hit=21, mocap=HOOK, keys={1: {}, 27: {}, 34: dict(spread=(8, 0)), 40: {}, 44: {}}),
    # Sheet d: goes over backwards and lies on his back.
    'Death': dict(loop=False, source='d', settle=34, mocap=FALL, keys={1: {}, 9: dict(spread=(24, 0)), 14: dict(spread=(14, 0)), 22: dict(spread=(22, 0)), 30: dict(spread=(10, 0)), 48: dict(spread=(10, 0))}),
}
