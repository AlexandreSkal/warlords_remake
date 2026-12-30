"""Clips of the Giant after the WBC2 unit AOGX (T674), read by art/models/humans/kit/make_clips.py; the words of a key are explained there.
The body is captured motion in every clip, mirrored where the deed is one of his left hand; the keys here carry the mace, held by its lower third."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
from captured import Mocap, Take

FOOT_OUT, ANKLE, LEG = 9, .100, .800
DROPS = 17                                                       # Death: from this frame the mace is out of his hand
SWINGS = True                                                    # the mace comes down over his head instead of thrusting
LIMITS = {'Attack': dict(arm=.52, trunk=.25, spin=78, wrist=88), 'Death': dict(arm=.45, trunk=.35, spin=55), 'Convert': dict(arm=.32)}

# Stand: the mace hangs in his left hand, ball low before him, as on the WBC2 sheet
REST = dict(pelvis=(0, 0, 0), hips=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), foot_l=(0, .28, ANKLE, 0), foot_r=(0, -.28, ANKLE, 0),
            hold=(.140, .580, .900), up=(.74, -.10, -.62), rune=(-.55, .10, -.82), er=(-.7, .75, -.2), loose=(0,), floor=(0,), ride=(1,),
            left=(0,), slide=(0,), palm=(0, 0, -1), el=(-.6, -.9, -.3), lu=(.05, -.40, -.92), lf=(.40, -.10, -.90), lt=(1, 0, .3), ru=(.05, .40, -.92), rf=(.40, .10, -.90), rt=(1, 0, .3), shoulders=(0, 0, 0, 0))
STAND = Mocap(LEG, 'brute-stand', frames=60, reach=.8, side=.8, head=2, upright=32, open=14, up=.05); STAND.press = True
WALK = Mocap(LEG, 'heavyset-walk', frames=32, reach=1.10, lift=1.1, head=6, open=16, upright=6)
RUN = Mocap(LEG, 'swing-shoulders-run', frames=19, reach=1.14, head=6, open=14)
SMASH = Take(LEG, STAND, 'one-hand-chop', [(1, 13), (9, 15.5), (15, 19), (20, 22.4), (24, 23.6), (26, 24.6), (28, 25.9), (31, 28), (38, 31), (52, 33)], into=(1, 10), out=(36, 52), open=6, mirror=True)
ROAR = Take(LEG, STAND, 'lean-back', [(1, 22), (12, 18), (22, 12), (28, 10), (34, 11.6), (40, 10), (46, 11.6), (52, 10), (62, 15), (76, 22)], into=(1, 14), out=(58, 76), head=-10, open=6, mirror=True)
FALL = Take(LEG, STAND, 'fall-back', [(1, 0), (8, 6), (16, 14), (22, 19.5), (30, 26), (38, 34), (44, 42), (54, 42)], into=(1, 8), open=18, upright=27, mirror=True)
on = lambda c, **k: {1: k, c.frames + 1: k}
BACK = dict(hold=(-.500, .420, 1.690), up=(-.04, -.98, .13), rune=(-.45, .13, .88), er=(.4, 1, .2))      # across his shoulders, behind the head
DOWN = dict(spread=(0, 12), loose=(1,), ride=(0,), hold=(-.850, 1.150, .080), up=(.98, .16, .08), rune=(-.08, 0, 1), floor=(1,))
CLIPS = {
    # Sheet w: a heavy, swaying stride, the mace low at his side.
    'Walk': dict(loop=True, source='w', mocap=WALK, drop=.020, swing=.35, keys=on(WALK)),
    # The way to move at his balance speed: a lumbering jog
    'Run': dict(loop=True, source='own', mocap=RUN, drop=.015, swing=.40, grip=.25, lock=True, keys=on(RUN, hold=(.150, .700, .900))),
    'Idle': dict(loop=True, source='stand', mocap=STAND, keys=on(STAND)),
    # Sheet f: the mace goes out and up over his head, his trunk turns back with it, and comes down before him with all his weight.
    'Attack': dict(loop=False, source='f', hit=29, mocap=SMASH, keys={
        1: {}, 6: dict(trace=(.5,), up=(.75, .60, -.05), rune=(.05, 0, -1)), 11: dict(trace=(1,), up=(.10, .55, .85), rune=(.90, .30, -.30)), 16: dict(trace=(1,), up=(-.55, -.10, .80), rune=(.50, .60, .45)),
        20: dict(trace=(1,), up=(-.80, -.25, .50), rune=(.45, .20, .85)), 24: dict(trace=(1,), up=(-.60, -.20, .78), rune=(.70, .15, .60)), 26: dict(trace=(.8,), hold=(.440, .480, 1.500), up=(.10, -.10, .99), rune=(.95, .10, .0), er=(-.2, 1, .1)),
        29: dict(hold=(.690, .360, 1.060), up=(.90, -.15, -.30), rune=(.10, -.70, -.70), er=(-.2, 1, .2)), 32: dict(hold=(.600, .360, .940), up=(.80, -.15, -.56), rune=(-.20, -.60, -.75), er=(-.2, 1, .1)), 37: dict(hold=(.560, .380, .940), up=(.80, -.15, -.55), rune=(-.25, -.50, -.80), er=(-.3, 1, 0)), 52: {}}),
    # Sheet c: takes a building: lifts the mace, lays it across his shoulders behind his head and roars, chest out. Plays over and over.
    'Convert': dict(loop=False, source='c', mocap=ROAR, keys={
        1: {}, 9: dict(hold=(.420, .680, 1.250), up=(.55, .25, .80), rune=(.60, .30, -.50), er=(-.4, .9, -.3)), 17: dict(hold=(-.050, .520, 1.900), up=(-.40, -.35, .84), rune=(.40, .45, .50), er=(.4, 1, 0)), 25: BACK, 54: BACK, 58: dict(hold=(-.400, .480, 1.960), up=(-.30, -.72, .62), rune=(.05, .60, .72), er=(.3, 1, 0)),
        61: dict(hold=(-.050, .520, 1.900), up=(-.40, -.35, .84), rune=(.40, .45, .50), er=(.4, 1, 0)), 68: dict(hold=(.420, .680, 1.250), up=(.55, .25, .80), rune=(.60, .30, -.50), er=(-.4, .9, -.3)), 76: {}}),
    # Sheet d: doubles over the blow in his belly, then goes over backwards; the mace drops beside him.
    'Death': dict(loop=False, source='d', settle=38, mocap=FALL, keys={
        1: {}, 9: dict(hold=(.240, .600, .880)), 16: dict(hold=(.260, .640, .860), up=(.90, .10, -.35), spread=(0, 14)), 20: dict(spread=(0, 16), loose=(.8,), ride=(0,), hold=(-.060, .860, .560), up=(.95, .15, -.10), rune=(-.05, .1, 1)),
        27: DOWN, 54: DOWN}),
}
