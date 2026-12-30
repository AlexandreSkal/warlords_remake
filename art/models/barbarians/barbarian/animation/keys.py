"""Clips of the Barbarian after the WBC2 unit ABIX (T648), read by art/models/humans/kit/make_clips.py; the words of a key are explained there.
The body is captured motion in every clip; the keys here carry spear and shield. The owner's one demand: the spear is thrown over the shoulder.
The spear is in his right hand, the tall shield in the fist of the left one (hold2, up2, rune2: the bar, its top, where its face looks)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
from captured import Mocap, Take

FOOT_OUT, ANKLE, LEG = 9, .100, .865                             # LEG: hip to ankle, straight
DROPS = 7                                                        # Death: from this frame the spear is out of his hand
OVERHAND = True                                                  # the throw is checked to pass over his shoulder
LIMITS = {'Attack': dict(arm=.45, spin=55), 'Death': dict(arm=.40, trunk=.30)}      # metres between two frames: a real throw, and a body thrown by a blow

# Stand: on guard with bent knees, the spear level at his hip and ready, the shield before him
REST = dict(pelvis=(0, 0, 0), hips=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), foot_l=(0, .19, ANKLE, 0), foot_r=(0, -.19, ANKLE, 0),
            hold=(.070, -.420, 1.040), up=(.96, .12, .24), rune=(.24, .05, -.96), er=(-.9, -.5, .2), loose=(0,), floor=(0,), ride=(1,),
            hold2=(.290, .230, 1.170), up2=(-.12, .04, 1), rune2=(1, .20, .12), el=(-.4, .7, -.7), loose2=(0,), left=(0,), slide=(0,), palm=(0, 1, 0),
            lu=(.05, .40, -.92), lf=(.40, .10, -.90), lt=(1, 0, .3), ru=(.2, -.9, -.3), rf=(.5, -.8, -.1), rt=(0, 0, 1), shoulders=(0, 0, 0, 0))
STAND = Mocap(LEG, 'fight-stand', frames=48, head=2, up=.04); STAND.press = True
ROAR = Take(LEG, STAND, 'lean-back', [(1, 0), (6, 1), (14, 3.5), (22, 8), (30, 4), (38, 8), (46, 13), (60, 26)], into=(1, 10), out=(44, 60), head=-4)
WALK = Mocap(LEG, 'proud-walk', 'swing-shoulders-walk', mix=.3, frames=26, reach=1.06, lift=1.15, head=2, open=8)
RUN = Mocap(LEG, 'athlete-run', frames=17, head=5, open=10)
FALL = Take(LEG, STAND, 'knocked-back', [(1, 0), (6, 1.2), (12, 4), (20, 8.5), (26, 13), (35, 20), (46, 20)], into=(1, 9))
# On the way: the spear level at his side, the shield ahead
LEVEL = dict(hold=(.080, -.420, 1.080), up=(.98, .06, .16), rune=(.16, .05, -.98), er=(-.9, -.5, .3), floor=(0,), ride=(1,), hold2=(.270, .270, 1.150), up2=(-.14, .04, 1), rune2=(1, .25, .12))
RACE = {**LEVEL, 'hold': (.060, -.440, 1.060), 'up': (.98, .06, .20), 'rune': (.20, .05, -.98), 'hold2': (.260, .290, 1.150), 'up2': (-.24, .04, .97), 'rune2': (.97, .20, .22)}
# Over the shoulder: the hand goes where the captured one goes, the spear lies above the shoulder and points ahead
OVER = dict(trace=(1,), floor=(0,), up=(.98, .08, .16), rune=(-.16, -.20, .96))
AHEAD = dict(trace2=(.5,), hold2=(.300, .280, 1.200), up2=(-.10, .10, 1), rune2=(1, .20, .08))
THROW = Take(LEG, STAND, 'overhand-throw', [(1, 0), (8, 4), (14, 6), (18, 7.1), (23, 8.8), (26, 10.8), (29, 14), (33, 20), (38, 26), (43, 31)], into=(1, 9), out=(28, 43), head=4)
# The shield in the throw: before him, swung back past his left side as the arm comes over, and round his side to the front again
SHIELD = {1: {}, 9: dict(trace2=(.5,), hold2=(.290, .290, 1.170)), 14: {**AHEAD, 'hold2': (.267, .246, 1.156)}, 18: {**AHEAD, 'hold2': (.308, .245, 1.186), 'rune2': (.80, .35, .27)}, 23: dict(hold2=(.085, .522, 1.032), up2=(-.07, .17, 1.19), rune2=(.49, .58, -.10), el=(-.60, .70, -.40)), 30: dict(hold2=(.063, .518, 1.029), up2=(.07, .14, 1.11), rune2=(.25, 1.00, -.17), el=(-.62, .21, -.28)),
          34: dict(hold2=(.186, .508, 1.046), rune2=(.31, .71, .05), up2=(-.08, .11, 1.08), el=(-.65, .61, -.42)), 39: dict(hold2=(.324, .463, 1.227), rune2=(.89, .42, .35), el=(-.47, .75, -.61), up2=(-.19, .15, .97)), 43: {}}
WIDE = dict(hold=(.040, -.640, 1.620), up=(.45, -.22, .87), rune=(.87, .05, -.45), er=(-.5, -.6, -.8), hold2=(.270, .400, 1.270), up2=(-.14, .10, .98), rune2=(.92, .38, .06), el=(-.5, .6, -.6))
CLIPS = {
    'Walk': dict(loop=True, source='w', mocap=WALK, drop=.020, swing=.30, swing2=.30, keys={1: LEVEL, WALK.frames + 1: LEVEL}),
    # The way to move at his balance speed (T189)
    'Run': dict(loop=True, source='own', mocap=RUN, drop=.010, swing=.45, swing2=.35, grip=.25, lock=True, keys={1: RACE, RUN.frames + 1: RACE}),
    'Idle': dict(loop=True, source='stand', mocap=STAND, keys={1: {}, STAND.frames + 1: {}}),
    # Sheet f: draws the spear back behind his head, throws it over the shoulder and goes down after it; the hand stays empty until he takes the next one behind him.
    'Attack': dict(loop=False, source='f', release=23, gone=(24, 36), mocap=THROW, keys={
        1: {}, 5: dict(trace=(.1,), floor=(0,), hold=(.150, -.620, 1.080), up=(.30, .10, .94), rune=(.40, -.90, 0)), 9: dict(trace=(1,), floor=(0,), up=(.85, .05, .50), rune=(-.30, -.70, .60)),
        14: OVER, 18: {**OVER, 'up': (.97, 0, .22), 'rune': (-.22, -.15, .96)}, 23: {**OVER, 'up': (.98, -.14, .10), 'rune': (-.10, -.10, .98)}, 26: {**OVER, 'up': (.80, -.15, -.55), 'rune': (.55, -.10, .80), 'loose': (.5,)}, 29: {**OVER, 'up': (.80, -.15, -.55), 'rune': (.55, -.10, .80), 'loose': (1,)},
        32: {**OVER, 'up': (.90, -.10, .30), 'rune': (-.23, -.88, .41), 'loose': (1,)}, 37: dict(trace=(.2,), hold=(.060, -.560, 1.060)), 43: {}}, other=SHIELD),
    # Sheet a: now and then he dares the others: chest out, arms wide, spear and shield shaken twice.
    'IdleShield': dict(loop=False, source='a', mocap=ROAR, swing=0, keys={
        1: {}, 8: dict(hold=(.200, -.460, 1.100), up=(.90, .10, .42), hold2=(.340, .260, 1.220)), 16: WIDE, 24: {**WIDE, 'hold': (.060, -.600, 1.480), 'hold2': (.290, .380, 1.190)}, 31: WIDE,
        39: {**WIDE, 'hold': (.060, -.600, 1.480), 'hold2': (.290, .380, 1.190)}, 48: dict(hold=(.120, -.520, 1.150), up=(.80, .02, .60), rune=(.60, .05, -.80), hold2=(.300, .360, 1.200)), 60: {}}),
    # Sheet d: the blow throws him on his back with his arms wide; the shield flies over his head, the spear drops beside him.
    'Death': dict(loop=False, source='d', settle=35, mocap=FALL, keys={
        1: {}, 6: dict(floor=(0,), hold=(.120, -.600, 1.100), up=(.80, -.10, .58), rune=(.58, .05, -.80), hold2=(.350, .480, 1.350), up2=(-.40, .06, .90), rune2=(.90, .20, .40)),
        12: dict(floor=(0,), loose=(1,), loose2=(1,), hold=(.050, -.800, 1.150), up=(.55, -.35, .76), rune=(.76, .10, -.55), hold2=(-.400, .600, 1.600), up2=(-.95, .10, .30), rune2=(.30, .06, .95)),
        21: dict(floor=(0,), loose=(1,), loose2=(1,), hold=(-.050, -1.000, .350), up=(.92, -.34, .18), rune=(.18, 0, -.98), hold2=(-1.400, .700, .700), up2=(-.95, .28, -.15), rune2=(-.15, 0, .98)),
        **{f: dict(floor=(1,), loose=(1,), loose2=(1,), hold=(-.050, -1.040, .040), up=(.95, -.30, 0), rune=(0, 0, -1), hold2=(-1.900, .740, .075), up2=(-.90, .43, 0), rune2=(0, 0, 1)) for f in (27, 46)}}),
}
