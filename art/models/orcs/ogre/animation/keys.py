"""Clips of the Ogre after the WBC2 unit AOJX (T678), read by art/models/humans/kit/make_clips.py; the words of a key are explained there.
Started from the Giant (T674), who is left-handed too: captured motion in every clip, mirrored where the deed is one of his left hand; the keys
here carry the club. Shorter legs and arms than the Giant, a belly the arms go round."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
from captured import Mocap, Take

FOOT_OUT, ANKLE, LEG = 10, .130, .600                            # LEG: hip to ankle, straight
DROPS = 17                                                       # Death: from this frame the club is out of his hand
SWINGS = True                                                    # the club comes down over his head instead of thrusting
LIMITS = {'Attack': dict(arm=.52, trunk=.25, spin=78, wrist=88), 'Death': dict(arm=.45, trunk=.35, spin=55)}

# Stand: the club hangs in his left hand, its head low before him, as on the WBC2 sheet
REST = dict(pelvis=(0, 0, 0), hips=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), foot_l=(0, .22, ANKLE, 0), foot_r=(0, -.22, ANKLE, 0),
            hold=(.130, .620, .930), up=(.82, .04, -.54), rune=(-.55, .10, -.82), er=(-.7, .75, -.2), loose=(0,), floor=(0,), ride=(1,),
            left=(0,), slide=(0,), palm=(0, 0, -1), el=(-.6, -.9, -.3), lu=(.05, -.55, -.84), lf=(.40, -.20, -.88), lt=(1, 0, .3), ru=(.05, .55, -.84), rf=(.40, .20, -.88), rt=(1, 0, .3), shoulders=(0, 0, 0, 0))
STAND = Mocap(LEG, 'brute-stand', frames=60, reach=.8, side=.8, head=2, upright=26, open=20, up=.05); STAND.press = True
WALK = Mocap(LEG, 'heavyset-walk', frames=30, reach=1.10, lift=1.1, head=6, open=22, upright=4)
RUN = Mocap(LEG, 'swing-shoulders-run', frames=16, reach=1.22, head=6, open=20)
SMASH = Take(LEG, STAND, 'one-hand-chop', [(1, 13), (8, 15.5), (13, 19), (17, 22.4), (20, 23.6), (22, 24.6), (24, 25.9), (27, 28), (33, 31), (43, 33)], into=(1, 9), out=(31, 43), open=12, mirror=True)
FALL = Take(LEG, STAND, 'fall-back', [(1, 0), (8, 6), (16, 14), (22, 19.5), (30, 26), (38, 34), (44, 42), (54, 42)], into=(1, 8), open=22, upright=24, mirror=True)
on = lambda c, **k: {1: k, c.frames + 1: k}
DOWN = dict(spread=(0, 12), loose=(1,), ride=(0,), hold=(-.850, .950, .080), up=(.98, .16, .08), rune=(-.08, 0, 1), floor=(1,))
CLIPS = {
    # Sheet w: a heavy, swaying stride, the club low at his side.
    'Walk': dict(loop=True, source='w', mocap=WALK, drop=.020, swing=.35, keys=on(WALK)),
    # The way to move at his balance speed: a lumbering jog
    'Run': dict(loop=True, source='own', mocap=RUN, drop=.015, swing=.40, grip=.25, lock=True, keys=on(RUN, hold=(.150, .680, .930))),
    'Idle': dict(loop=True, source='stand', mocap=STAND, keys=on(STAND)),
    # Sheet f: the club goes out, up and behind over his head, then smashes down before him with the weight of his belly.
    'Attack': dict(loop=False, source='f', hit=25, mocap=SMASH, keys={
        1: {}, 5: dict(trace=(.5,), up=(.75, .60, -.05), rune=(.05, 0, -1)), 10: dict(trace=(1,), up=(.10, .55, .85), rune=(.90, .30, -.30)), 14: dict(trace=(1,), up=(-.55, -.10, .80), rune=(.50, .60, .45)),
        17: dict(trace=(1,), up=(-.80, -.25, .50), rune=(.45, .20, .85)), 20: dict(trace=(1,), up=(-.60, -.20, .78), rune=(.70, .15, .60)), 22: dict(trace=(.8,), hold=(.440, .420, 1.480), up=(.10, -.10, .99), rune=(.95, .10, .0), er=(-.2, 1, .1)),
        25: dict(hold=(.600, .330, 1.080), up=(.90, -.15, -.30), rune=(.10, -.70, -.70), er=(-.2, 1, .2)), 28: dict(hold=(.540, .330, .960), up=(.80, -.15, -.56), rune=(-.20, -.60, -.75), er=(-.2, 1, .1)), 33: dict(hold=(.500, .380, .950), up=(.80, -.10, -.55), rune=(-.25, -.50, -.80), er=(-.3, 1, 0)), 43: {}}),
    # Sheet d: staggers from the blow, goes over backwards and lies on his back; the club drops beside him.
    'Death': dict(loop=False, source='d', settle=38, mocap=FALL, keys={
        1: {}, 9: dict(hold=(.240, .620, .920)), 16: dict(hold=(.260, .640, .900), up=(.90, .10, -.35), spread=(0, 14)), 20: dict(spread=(0, 16), loose=(.8,), ride=(0,), hold=(-.060, .800, .560), up=(.95, .15, -.10), rune=(-.05, .1, 1)),
        27: DOWN, 54: DOWN}),
}
