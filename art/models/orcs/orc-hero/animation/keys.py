"""Clips of the Hero of the Orcs after the WBC2 unit AOHX (T702), read by art/models/humans/kit/make_clips.py; the words of a key are explained there.
The body is captured motion in every clip; the keys here carry the sword in his right hand (rune: where its edge looks) and the standard in his left one (hold2, up2; rune2: where the sun looks)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
from captured import Mocap, Take

FOOT_OUT, ANKLE, LEG = 9, .100, .845                             # LEG: hip to ankle, straight
SWINGS = True                                                    # the blow comes down over his head instead of thrusting
DROPS = 13                                                       # Death: from this frame the sword is out of his hand
LIMITS = {'Attack': dict(arm=.60, trunk=.32, spin=65), 'Death': dict(arm=.45, trunk=.35, spin=60), 'Convert': dict(arm=.34)}      # metres and degrees between two frames

# Stand: stooped and broad, the sword low at his side, the foot of the standard on the ground beside him
REST = dict(pelvis=(0, 0, 0), hips=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), foot_l=(0, .22, ANKLE, 0), foot_r=(0, -.22, ANKLE, 0),
            hold=(.190, -.520, .900), up=(.88, .04, -.26), rune=(-.26, -.12, -.93), er=(-.8, -.6, .1), loose=(0,), floor=(0,), ride=(1,), left=(0,), slide=(0,), palm=(0, 1, 0), el=(-.6, .8, -.3),
            hold2=(.300, .660, 1.090), up2=(-.02, .02, 1), rune2=(1, .08, .02), ride2=(0,), loose2=(0,),
            lu=(.05, .40, -.92), lf=(.40, .10, -.90), lt=(1, 0, .3), ru=(.05, -.40, -.92), rf=(.40, -.10, -.90), rt=(1, 0, .3), shoulders=(0, 0, 0, 0))
STAND = Mocap(LEG, 'brute-stand', frames=56, reach=.75, side=.90, head=4, upright=20, open=10, up=.04); STAND.press = True
WALK = Mocap(LEG, 'heavyset-walk', 'swing-shoulders-walk', mix=.5, frames=28, reach=1.10, lift=1.1, head=4, open=12, upright=4)
RUN = Mocap(LEG, 'athlete-run', frames=16, reach=1.12, head=6, open=24)
CHOP = Take(LEG, STAND, 'one-hand-chop', [(1, 13), (8, 15.5), (13, 19), (17, 22.4), (20, 23.8), (22, 24.8), (24, 25.9), (27, 28), (33, 31), (46, 33)], into=(1, 9), out=(32, 46), open=6)
RAISE = Take(LEG, STAND, 'lean-back', [(1, 22), (12, 18), (22, 12), (28, 10), (34, 11.6), (40, 10), (46, 11.6), (52, 10), (62, 15), (76, 22)], into=(1, 14), out=(58, 76), head=-6, open=6, mirror=True)
FALL = Take(LEG, STAND, 'fall-back', [(1, 0), (8, 6), (16, 14), (22, 19.5), (30, 26), (38, 34), (44, 42), (54, 42)], into=(1, 8), open=18, upright=22)
on = lambda c, **k: {1: k, c.frames + 1: k}
# Marching: the standard leans back over his left shoulder, the banner behind him
OVER = dict(hold=(.150, -.540, .900), up=(.93, -.06, -.16), rune=(-.16, -.10, -.96), ride2=(1,), hold2=(.360, .460, 1.200), up2=(-.40, .22, .89), rune2=(.89, .16, .40), el=(-.4, 1, -.4))
RACE = {**OVER, 'hold': (.120, -.560, 1.000), 'up': (.92, -.20, .16), 'rune': (.16, -.10, -.96), 'hold2': (.380, .480, 1.200), 'up2': (-.36, .24, .90), 'rune2': (.90, .16, .36)}
HELD = dict(hold2=(.310, .670, 1.090), up2=(-.05, .06, 1), rune2=(1, .06, .06))
ARM = {**HELD, **dict(trace=(1,), hold2=(.400, .580, 1.300), up2=(.04, .02, 1))}                                     # the hand as captured, the sword by key
HIGH = dict(hold=(.120, -.620, 1.020), up=(.55, -.50, .60), rune=(.60, .10, -.70), ride2=(1,), hold2=(.330, .560, 1.720), up2=(.03, .06, 1), rune2=(1, .06, -.03), el=(-.2, 1, -.4))
LOW = dict(HIGH, hold2=(.360, .580, 1.440), up2=(.06, -.02, 1))
DOWN = dict(spread=(12, 0), loose=(1,), ride=(0,), ride2=(0,), hold=(-.750, -1.150, .040), up=(.62, -.78, -.085), rune=(-.78, -.62, 0), floor=(1,), hold2=(-.560, 1.080, .080), up2=(-.99, .10, .02), rune2=(.02, 0, 1), loose2=(1,))
CLIPS = {
    # Sheet w: a heavy, swaying march, the standard over his shoulder.
    'Walk': dict(loop=True, source='w', mocap=WALK, drop=.020, swing=.40, swing2=.08, keys=on(WALK, **OVER)),
    # The way to move at his balance speed (T189)
    'Run': dict(loop=True, source='own', mocap=RUN, drop=.015, swing=.45, swing2=.08, grip=.25, lock=True, keys=on(RUN, **RACE)),
    'Idle': dict(loop=True, source='stand', mocap=STAND, keys=on(STAND)),
    # Sheet f: the sword goes up and round over his head and comes down before him; the standard stays up in the other hand.
    'Attack': dict(loop=False, source='f', hit=26, mocap=CHOP, keys={1: {}, 5: dict(HELD, trace=(.5,), up=(.80, -.20, .55), rune=(.55, 0, -.80)), 10: dict(ARM, up=(-.10, -.28, .95), rune=(.99, 0, .10)), 17: dict(ARM, up=(-.45, .10, .88), rune=(.88, 0, .45)),
        21: dict(ARM, up=(-.28, .15, .95), rune=(.96, 0, .28)), 24: dict(ARM, up=(.20, 0, .98), rune=(.98, 0, -.20)), 26: dict(ARM, up=(.99, 0, .10), rune=(.10, 0, -.99)), 31: dict(ARM, up=(.90, -.10, .40), rune=(.40, 0, -.90)), 38: dict(HELD, trace=(.4,)), 46: {}}),
    # Sheet c: takes a building: lifts the standard high and shakes it, chest out, then plants it again. Plays over and over.
    'Convert': dict(loop=False, source='c', mocap=RAISE, keys={1: {}, 8: dict(ride2=(.5,), hold2=(.320, .680, 1.180)), 17: HIGH, 24: LOW, 31: dict(HIGH, up2=(-.02, .16, .98)), 38: LOW, 45: dict(HIGH, up2=(.04, -.08, .99)), 52: LOW, 58: HIGH, 68: dict(ride2=(.5,), hold2=(.320, .680, 1.180)), 76: {}}),
    # Sheet d: struck, his arms fly out to both sides and he goes over on his back; sword and standard fall beside him.
    'Death': dict(loop=False, source='d', settle=38, bed=.008, mocap=FALL, keys={
        1: {}, 7: dict(hold=(.300, -.620, 1.050), up=(.80, -.45, .25), rune=(.25, 0, -.95), hold2=(.300, .680, 1.090)), 13: dict(hold=(.160, -.780, 1.100), up=(.55, -.78, .10), rune=(.10, -.06, -.95), hold2=(.240, .720, 1.090), up2=(-.14, .10, .98), rune2=(1, .06, .14)),
        17: dict(spread=(12, 0), loose=(1,), ride=(0,), hold=(-.060, -.960, .760), up=(.30, -.95, .06), rune=(-.10, -.10, -.98), hold2=(.060, .820, .980), up2=(-.42, .10, .90), rune2=(.90, .06, .42), loose2=(.3,)),
        23: dict(spread=(12, 0), loose=(1,), ride=(0,), hold=(-.460, -1.080, .300), up=(.50, -.86, -.06), rune=(-.60, -.40, -.60), hold2=(-.280, .980, .560), up2=(-.86, .10, .50), rune2=(.50, .04, .86), loose2=(1,)), 29: DOWN, 54: DOWN}),
}
