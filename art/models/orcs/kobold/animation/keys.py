"""Clips of the Kobold after the WBC2 unit AOBX (T673), read by art/models/humans/kit/make_clips.py; the words of a key are explained there.
Bare hands: body and arms are captured motion in every clip. He has no building clip: in WBC2 the unit disappears while it builds."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
from captured import Mocap, Take

FOOT_OUT, ANKLE, LEG = 9, .100, .780                             # LEG: hip to ankle, straight
REST = dict(pelvis=(0, 0, 0), hips=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), foot_l=(0, .22, ANKLE, 0), foot_r=(0, -.22, ANKLE, 0),
            lu=(.05, .40, -.92), lf=(.40, .10, -.90), lt=(1, 0, .3), ru=(.05, -.40, -.92), rf=(.40, -.10, -.90), rt=(1, 0, .3), shoulders=(0, 0, 0, 0))
STAND = Mocap(LEG, 'brute-stand', frames=48, reach=.75, side=.90, head=0, upright=4, open=8); STAND.press = True
WALK = Mocap(LEG, 'heavyset-walk', 'swing-shoulders-walk', mix=.6, frames=24, reach=1.05, lift=1.1, head=2, upright=-8, open=10)
RUN = Mocap(LEG, 'athlete-run', 'swing-shoulders-run', mix=.75, frames=15, reach=1.05, head=2, upright=-14, open=12)
CLAW = Take(LEG, STAND, 'sword-combo', [(1, 27), (5, 28.4), (10, 30.2), (14, 32.3), (17, 34), (19, 35), (21, 35.9), (23, 36.9), (25, 38), (27, 40), (30, 45), (35, 50), (44, 57)], into=(1, 10), out=(28, 44), follow=.25, wide=(.31, .8, .25), step=.05, head=4)
FALL = Take(LEG, STAND, 'fall-on-face', [(1, 17), (6, 20), (10, 23), (14, 26), (18, 29.5), (22, 33), (26, 37), (30, 41), (35, 44.5), (39, 49), (48, 50)], into=(1, 7), open=6)
LIMITS = {'Run': dict(trunk=.34, spin=60), 'Attack': dict(arm=.75, trunk=.27, spin=65), 'Death': dict(arm=.45, trunk=.30, spin=65)}      # metres and degrees between two frames: a real blow and a real fall, with arms of 93 cm
on = lambda c: {1: {}, c.frames + 1: {}}
CLIPS = {
    'Walk': dict(loop=True, source='w', mocap=WALK, drop=.020, keys=on(WALK)),
    # The way to move at his balance speed
    'Run': dict(loop=True, source='own', mocap=RUN, drop=.010, grip=.35, lock=True, keys=on(RUN)),
    'Idle': dict(loop=True, source='stand', mocap=STAND, keys=on(STAND)),
    'Attack': dict(loop=False, source='f', hit=25, mocap=CLAW, keys=on(CLAW)),
    'Death': dict(loop=False, source='d', settle=34, mocap=FALL, keys={1: {}, 48: {}}),
}
