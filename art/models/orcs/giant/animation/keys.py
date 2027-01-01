"""Clips of the Giant after the WBC2 unit AOGX (T674), read by art/models/humans/kit/make_clips.py; the words of a key are explained there.
The body is captured motion in every clip, mirrored where the deed is one of his left hand; the keys here carry the mace, held by its lower third."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
from captured import Mocap, Take

FOOT_OUT, ANKLE, LEG = 9, .100, .800
DROPS = 17                                                       # Death: from this frame the mace is out of his hand
SWINGS = True                                                    # the mace comes down over his head instead of thrusting
# Walk: strides so long and quick that a foot stands a third of the time; Attack: 48 frames a second, and the shaft slides through the fist
BLOW = dict(jerk=20, slip=.28, stretch=.33, arm=.62, trunk=.25)
LIMITS = {'Walk': dict(ground=.33, slip=.22), 'Attack': BLOW, 'AttackBack': BLOW, 'Death': dict(arm=.45, trunk=.35, spin=55), 'Convert': dict(arm=.32)}
BOTH = {'Attack': (10, 38), 'AttackBack': (10, 38)}              # the other hand is on the shaft

# Stand: the mace hangs in his left hand, ball low before him, as on the WBC2 sheet
REST = dict(pelvis=(0, 0, 0), hips=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), foot_l=(0, .28, ANKLE, 0), foot_r=(0, -.28, ANKLE, 0),
            hold=(.140, .580, .900), up=(.74, -.10, -.62), rune=(-.55, .10, -.82), er=(-.7, .75, -.2), loose=(0,), floor=(0,), ride=(1,),
            left=(0,), slide=(0,), palm=(0, 0, -1), el=(-.6, -.9, -.3), lu=(.05, -.40, -.92), lf=(.40, -.10, -.90), lt=(1, 0, .3), ru=(.05, .40, -.92), rf=(.40, .10, -.90), rt=(1, 0, .3), shoulders=(0, 0, 0, 0))
STAND = Mocap(LEG, 'brute-stand', frames=60, reach=.8, side=.8, head=2, upright=32, open=14, up=.05); STAND.press = True
WALK = Mocap(LEG, 'big-steps-walk', frames=23, reach=1.15, head=4, open=14, upright=2)
RUN = Mocap(LEG, 'swing-shoulders-run', frames=19, reach=1.14, head=6, open=14)
SWEEP = Take(LEG, STAND, 'bat-swing', [(1, 2), (12, 6), (19, 7.8), (24, 10.4), (27, 12.8), (29, 14.3), (31, 15.1), (34, 15.7), (38, 16.1), (44, 16.3), (52, 16.4)], into=(1, 12), out=(37, 52), head=0, open=6, mirror=True)
BACKHAND = Take(LEG, STAND, 'bat-swing', [(1, 2), (12, 6), (19, 7.8), (24, 10.4), (27, 12.8), (29, 14.3), (31, 15.1), (34, 15.7), (38, 16.1), (44, 16.3), (52, 16.4)], into=(1, 12), out=(37, 52), head=0, open=6)
ROAR = Take(LEG, STAND, 'lean-back', [(1, 22), (12, 18), (22, 12), (28, 10), (34, 11.6), (40, 10), (46, 11.6), (52, 10), (62, 15), (76, 22)], into=(1, 14), out=(58, 76), head=-10, open=6, mirror=True)
FALL = Take(LEG, STAND, 'fall-back', [(1, 0), (8, 6), (16, 14), (22, 19.5), (30, 26), (38, 34), (44, 42), (54, 42)], into=(1, 8), open=18, upright=27, mirror=True)
on = lambda c, **k: {1: k, c.frames + 1: k}
BACK = dict(hold=(-.500, .420, 1.690), up=(-.04, -.98, .13), rune=(-.45, .13, .88), er=(.4, 1, .2))      # across his shoulders, behind the head
DOWN = dict(spread=(0, 12), loose=(1,), ride=(0,), hold=(-.850, 1.150, .080), up=(.98, .16, .08), rune=(-.08, 0, 1), floor=(1,))
G = dict(ride=(0,), easy=(1,), slip=(.22,), er=(-.5, .9, -.3), ru=(.05, .40, -.92))          # one hand, near the end of the shaft
L = dict(turn=(1,), easy=(1,), left=(1,), round=(1,), slip=(.16,), slide=(-.20,), shoulders=(6, 6, 0, 0), er=(-.2, .6, -.75), el=(-.2, -.6, -.75))          # both hands before his chest, seen from it; the right one at the end of the shaft
Q = dict(L, slip=(.26,), slide=(.20,))                                                       # the left one at the end
OFF = dict(L, easy=(.5,), slip=(.06,), hold=(.50, .46, 1.00), up=(.72, .12, -.60), shoulders=(4, 4, 0, 0))          # the right hand comes and goes: clear of his belly
T = dict(hold=(-.16, .62, .80), slip=(.22,), drag=(1,), easy=(1,), er=(-.9, .5, 0))                       # the mace behind him, its ball on the ground
CLIPS = {
    # Long, heavy strides, the way to move in the match; he leans into them and drags the mace behind him over the ground.
    'Walk': dict(loop=True, source='own', mocap=WALK, drop=.02, swing=.25, grip=.45, lock=True, over=True, keys={f: dict(T, **k) for f, k in {
        1: dict(up=(-.76, .22, -.6), pelvis=(0, -.010, .01), hips=(3, 2, 0), chest=(9, 11, -3)), 4: dict(up=(-.76, .18, -.6), pelvis=(0, .005, .01), hips=(3, 2, 1), chest=(16, 11, 0)),
        8: dict(up=(-.76, .15, -.6), pelvis=(0, .030, -.035), hips=(3, 4, 2), chest=(20, 16, 4)), 12: dict(up=(-.76, .18, -.6), pelvis=(0, .035, .01), hips=(3, 2, 2), chest=(14, 11, 5)),
        16: dict(up=(-.76, .24, -.6), pelvis=(0, -.005, .01), hips=(3, 2, -1), chest=(7, 11, 0)), 20: dict(up=(-.76, .26, -.6), pelvis=(0, -.030, -.035), hips=(3, 4, -2), chest=(4, 16, -4)),
        24: dict(up=(-.76, .22, -.6), pelvis=(0, -.010, .01), hips=(3, 2, 0), chest=(9, 11, -3))}.items()}),
    # The way to move at his balance speed: a lumbering jog
    'Run': dict(loop=True, source='own', mocap=RUN, drop=.015, swing=.40, grip=.25, lock=True, keys=on(RUN, hold=(.150, .700, .900))),
    'Idle': dict(loop=True, source='stand', mocap=STAND, keys=on(STAND)),
    # Two blows with both hands, flat and low over the ground. The mace stays before his chest and his trunk swings it. Made for the 1.1 s of a blow, so 48 frames a second.
    # From behind his left shoulder to his right; the left hand is the upper one
    'Attack': dict(loop=False, source='own', hit=29, mocap=SWEEP, both=(10, 38), over=True, keys={
        1: {}, 10: dict(L, hold=(.50, .18, 1.18), up=(.35, .86, .20)), 18: dict(L, hold=(.50, .16, 1.26), up=(-.25, .75, .60)),
        29: dict(L, hips=(-12, 0, 0), chest=(-16, 0, 0), hold=(.60, .14, 1.16), up=(.62, .51, -.60)), 36: dict(L, hips=(-20, 0, 0), chest=(-25, 0, 0), hold=(.66, .10, 1.18), up=(.84, .42, .25)), 45: dict(OFF, hold=(.60, .44, 1.04)), 52: {}}),
    # The other way, from over his right shoulder round to his left; the right hand is the upper one
    'AttackBack': dict(loop=False, source='own', hit=29, mocap=BACKHAND, both=(10, 38), over=True, keys={
        1: {}, 10: dict(Q, hold=(.54, .00, 1.14), up=(.55, -.70, .35)), 18: dict(Q, hold=(.54, -.01, 1.14), up=(-.25, -.75, .60)),
        29: dict(Q, hips=(12, 0, 0), chest=(16, 0, 0), hold=(.47, -.03, 1.25), up=(.62, -.51, -.60)), 36: dict(Q, hips=(20, 0, 0), chest=(25, 0, 0), hold=(.56, .03, 1.15), up=(.90, -.30, .25)), 45: dict(OFF, slip=(.24,), hold=(.60, .36, 1.08), up=(.80, .0, -.5)), 52: {}}),
    # Sheet c: takes a building: lifts the mace, lays it across his shoulders behind his head and roars, chest out. Plays over and over.
    'Convert': dict(loop=False, source='c', mocap=ROAR, keys={
        1: {}, 9: dict(hold=(.420, .680, 1.250), up=(.55, .25, .80), rune=(.60, .30, -.50), er=(-.4, .9, -.3)), 17: dict(hold=(-.050, .520, 1.900), up=(-.40, -.35, .84), rune=(.40, .45, .50), er=(.4, 1, 0)), 25: BACK, 54: BACK, 58: dict(hold=(-.400, .480, 1.960), up=(-.30, -.72, .62), rune=(.05, .60, .72), er=(.3, 1, 0)),
        61: dict(hold=(-.050, .520, 1.900), up=(-.40, -.35, .84), rune=(.40, .45, .50), er=(.4, 1, 0)), 68: dict(hold=(.420, .680, 1.250), up=(.55, .25, .80), rune=(.60, .30, -.50), er=(-.4, .9, -.3)), 76: {}}),
    # Sheet d: doubles over the blow in his belly, then goes over backwards; the mace drops beside him.
    'Death': dict(loop=False, source='d', settle=38, mocap=FALL, keys={
        1: {}, 9: dict(hold=(.240, .600, .880)), 16: dict(hold=(.260, .640, .860), up=(.90, .10, -.35), spread=(0, 14)), 20: dict(spread=(0, 16), loose=(.8,), ride=(0,), hold=(-.060, .860, .560), up=(.95, .15, -.10), rune=(-.05, .1, 1)),
        27: DOWN, 54: DOWN}),
}
