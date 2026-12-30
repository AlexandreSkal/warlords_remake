"""Clips of the Kobold after the WBC2 unit AOBX (T673), read by art/models/humans/kit/make_clips.py; the words of a key are explained there.
Bare hands: body and arms are captured motion in every clip. He has no building clip: in WBC2 the unit disappears while it builds."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
from captured import Mocap, Take

FOOT_OUT, ANKLE, LEG = 9, .100, .780                             # LEG: hip to ankle, straight
REST = dict(pelvis=(0, 0, 0), hips=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), foot_l=(0, .22, ANKLE, 0), foot_r=(0, -.22, ANKLE, 0),
            lu=(.05, .40, -.92), lf=(.40, .10, -.90), lt=(1, 0, .3), ru=(.05, -.40, -.92), rf=(.40, -.10, -.90), rt=(1, 0, .3), shoulders=(0, 0, 0, 0))
STAND = Mocap(LEG, 'brute-stand', frames=48, reach=.75, side=.72, head=0, upright=14, open=11, up=.03, even=True); STAND.press = True
WALK = Mocap(LEG, 'heavyset-walk', 'swing-shoulders-walk', mix=.6, frames=24, reach=1.05, lift=1.1, head=2, upright=-14, open=16)
RUN = Mocap(LEG, 'athlete-run', 'swing-shoulders-run', mix=.75, frames=15, reach=1.05, head=2, upright=-20, open=12)
CLAW = Take(LEG, STAND, 'one-hand-chop', [(1, 5), (5, 7), (9, 10), (13, 14), (17, 19), (21, 21.6), (23, 22.6), (25, 24), (27, 25.7), (29, 27.4), (33, 30), (44, 32)], into=(1, 9), out=(31, 44), open=6, wide=(0, .1, .8), planted=True, head=4)
FALL = Take(LEG, STAND, 'fall-on-face', [(1, 17), (5, 19), (9, 21), (13, 23.4), (17, 26), (21, 29), (25, 32), (29, 36), (33, 40), (38, 44.5), (42, 50), (52, 50)], into=(1, 10), planted=(22, 30, 38), ball=(0, .27, .09), at=(.10, 0), head=-50, open=4)
LIMITS = {'Run': dict(trunk=.34, spin=60), 'Attack': dict(arm=.75, trunk=.27, spin=65), 'Death': dict(arm=.45, trunk=.30, spin=65)}      # metres and degrees between two frames: a real blow and a real fall, with arms of 93 cm
on = lambda c: {1: {}, c.frames + 1: {}}
CLIPS = {
    'Walk': dict(loop=True, source='w', mocap=WALK, drop=.020, keys=on(WALK)),
    # The way to move at his balance speed
    'Run': dict(loop=True, source='own', mocap=RUN, drop=.010, grip=.35, lock=True, keys=on(RUN)),
    'Idle': dict(loop=True, source='stand', mocap=STAND, keys=on(STAND)),
    'Attack': dict(loop=False, source='f', hit=28, mocap=CLAW, keys=on(CLAW)),
    'Death': dict(loop=False, source='d', settle=33, splay=(25, 33, .60, .50), lay=(26, 35, .10), mocap=FALL, keys={1: {}, 25: {}, 34: dict(spread=(-20, -20)), 52: dict(spread=(-20, -20))}),
}
