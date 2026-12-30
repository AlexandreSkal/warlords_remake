"""Clips of the Orc after the WBC2 unit AOIX (T668), read by art/models/humans/kit/make_clips.py; the words of a key are explained there.
The body is captured motion in every clip; the keys here carry the broad sword in his right hand (rune: where its edge looks)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
from captured import Mocap, Take

FOOT_OUT, ANKLE, LEG = 9, .100, .865                             # LEG: hip to ankle, straight
SWINGS = True                                                    # the blow comes down over his head instead of thrusting
DROPS = 9                                                        # Death: from this frame the sword is out of his hand
LIMITS = {'Attack': dict(arm=.60, trunk=.32, spin=65), 'Death': dict(arm=.40, trunk=.30, spin=60)}      # metres and degrees between two frames: a real blow and a real fall

# Stand: heavy and stooped, the sword low before him, its point ahead
REST = dict(pelvis=(0, 0, 0), hips=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), foot_l=(0, .22, ANKLE, 0), foot_r=(0, -.22, ANKLE, 0),
            hold=(.170, -.460, .930), up=(.90, .06, -.18), rune=(-.18, -.15, -.95), er=(-.8, -.6, .1), loose=(0,), floor=(0,), ride=(1,), left=(0,), slide=(0,), palm=(0, 1, 0), el=(-.4, .7, -.7),
            lu=(.05, .40, -.92), lf=(.40, .10, -.90), lt=(1, 0, .3), ru=(.05, -.40, -.92), rf=(.40, -.10, -.90), rt=(1, 0, .3), shoulders=(0, 0, 0, 0))
STAND = Mocap(LEG, 'brute-stand', frames=56, reach=.75, side=.95, head=4, upright=10, open=10, up=.05); STAND.press = True
WALK = Mocap(LEG, 'heavyset-walk', 'swing-shoulders-walk', mix=.5, frames=28, reach=1.10, lift=1.1, head=4, open=12)
RUN = Mocap(LEG, 'athlete-run', frames=16, reach=1.08, head=6, open=24)
CHOP = Take(LEG, STAND, 'sword-combo', [(1, 19), (12, 21), (16, 24), (20, 26.2), (27, 30.8), (31, 33.6), (34, 35), (36, 35.9), (38, 36.7), (40, 37.5), (42, 38.2), (46, 38.6), (51, 39), (62, 40)], into=(1, 12), out=(47, 62), follow=.25, wide=(.8, .9, 1), head=4)
FALL = Take(LEG, STAND, 'fall-on-face', [(1, 18), (8, 20.5), (12, 22.5), (16, 25), (20, 28), (24, 32), (28, 36), (31, 39), (34, 41.5), (38, 44.5), (43, 47), (52, 47)], into=(1, 9), at=(-.35, 0))
LOW = dict(hold=(.080, -.480, .930), up=(.93, -.10, -.22), rune=(-.22, -.10, -.95))
RACE = dict(hold=(.060, -.480, 1.020), up=(.90, -.20, .20), rune=(.20, -.10, -.95))
CUT = dict(trace=(1,), own=(1,))                                # hand and sword as captured
LAST = dict(trace=(1,), up=(.98, .06, -.06), rune=(-.06, -.05, -.98))      # where the chop ends, clear of the knee before it
CLIPS = {
    # Sheet w: a heavy, swaying stride, the sword low at his side.
    'Walk': dict(loop=True, source='w', mocap=WALK, drop=.020, swing=.45, keys={1: LOW, WALK.frames + 1: LOW}),
    # The way to move at his balance speed (T189)
    'Run': dict(loop=True, source='own', mocap=RUN, drop=.010, swing=.55, grip=.25, lock=True, keys={1: RACE, RUN.frames + 1: RACE}),
    'Idle': dict(loop=True, source='stand', mocap=STAND, keys={1: {}, STAND.frames + 1: {}}),
    # Sheet f: cuts across, out to his right, then steps in and chops down from over his head.
    'Attack': dict(loop=False, source='f', hit=42, mocap=CHOP, keys={1: {}, 6: dict(trace=(.5,), own=(.4,)), 12: CUT, 42: CUT, 46: LAST, 49: {**LAST, 'trace': (.8,)}, 55: dict(hold=(.420, -.360, .980), up=(.95, .05, .05), rune=(.05, -.1, -.95)), 62: {}}),
    # Sheet d: rears up with his arms thrown high, goes down on his knees and falls on his face; the sword drops beside him.
    'Death': dict(loop=False, source='d', settle=34, mocap=FALL, keys={
        1: {}, 8: CUT, 11: dict(CUT, loose=(.6,)), 15: dict(loose=(1,), ride=(0,), hold=(-.050, -.780, 1.750), up=(-.10, -.45, .88), rune=(.90, -.3, .1)), 20: dict(loose=(1,), ride=(0,), hold=(-.020, -1.000, 1.150), up=(-.65, -.50, .50), rune=(.50, -.60, .60)),
        26: dict(loose=(1,), ride=(0,), hold=(-.150, -1.150, .250), up=(-.80, -.55, -.10), rune=(.45, -.88, .10), spread=(0, 0)), **{f: dict(loose=(1,), ride=(0,), hold=(-.150, -1.200, .040), up=(-.82, -.57, -.085), rune=(.57, -.82, 0), floor=(1,), spread=(a, 0)) for f, a in ((30, -25), (34, -30), (38, -20), (42, -10), (52, -10))}}),
}
