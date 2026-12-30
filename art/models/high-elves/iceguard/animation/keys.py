"""Clips of the Iceguard (T703), read by art/models/humans/kit/make_clips.py; the words of a key are explained there. The spear is in both hands; body and legs are captured (../../units/elf.py)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../units'))
import elf
from elf import AIR, ANKLE, FOOT_OUT

LEG = .845; E = elf.Elf(LEG, open=6, calm=.4)
DROPS = 7                                                        # Death: from this frame the spear is out of his hands
BOTH = {'Walk': (1, 27), 'Run': (1, 18), 'Idle': (1, 53), 'Attack': (1, 38), 'Death': (1, 3)}
LIMITS = {'Attack': dict(arm=.36, wrist=85), 'Death': dict(arm=.45, trunk=.30, spin=60)}

# Stand: on guard, the spear level at his hip in both hands, the point ahead
REST = elf.rest(hold=(-.020, -.300, 1.040), up=(.985, .13, .14), rune=(.14, .10, -.98), er=(-.9, -.5, .1), el=(.1, .8, -.7), left=(1,), slide=(.42,), palm=(-.10, -.45, .88))
# On the way: the spear slants up before his chest
UP = dict(hold=(.220, -.260, 1.090), up=(.42, .20, .88), rune=(.88, .15, -.42), er=(-.7, -.7, -.2), el=(-.1, .8, -.6), slide=(.30,), palm=(-.80, -.30, .40))
LOW = {**UP, 'hold': (.200, -.270, 1.080), 'up': (.66, .18, .73), 'rune': (.73, .12, -.66), 'slide': (.26,)}
BACK = dict(ride=(0,), pelvis=(-.050, 0, -.040), hips=(-18, 0, 0), chest=(-24, -2, 0), head=(4, 0, 0), hold=(-.260, -.300, 1.260), up=(1, .12, .02), rune=(.12, .40, -.90), er=(-.8, -1, .5), slide=(.46,), palm=(-.35, -.30, .88), shoulders=(14, -12, 0, 8))
STEP = dict(foot_r=(.46, -.17, ANKLE, 0))
THRUST = dict(ride=(0,), pelvis=(.27, 0, -.170), hips=(14, 6, 0), chest=(14, 10, 0), head=(-2, 0, 0), hold=(.600, -.250, 1.010), up=(1, .08, .06), rune=(.30, .10, -.95), er=(-.9, -.6, .1), slide=(.17,), shoulders=(22, 18, 0, 0), **STEP)
PLANT = dict(ride=(0,), hips=(10, 0, 0), chest=(18, 0, 0), hold=(.360, -.420, .960), up=(.03, -.03, 1), rune=(.92, .15, 0), er=(-.6, -.8, -.2), left=(0,), floor=(1,), el=(-.1, .8, -.6))
CLIPS = {
    'Walk': dict(loop=True, source='own', mocap=E.walk, drop=.020, swing=.12, keys={1: UP, E.walk.frames + 1: UP}),
    # The way to move at his balance speed (T189)
    'Run': dict(loop=True, source='own', mocap=E.run, drop=.010, swing=.12, grip=.25, lock=True, keys={1: LOW, E.run.frames + 1: LOW}),
    'Idle': dict(loop=True, source='stand', mocap=E.stand, keys={1: {}, E.stand.frames + 1: {}}),
    # Draws the spear back level with his shoulder, then a long lunge with the right foot and drives it home; the shaft runs through the left hand
    'Attack': dict(loop=False, source='own', hit=18, mocap=E.during(38), over=True, keys={
        1: {}, 5: dict(ride=(.4,), pelvis=(-.020, 0, -.015), hips=(-9, 0, 0), chest=(-12, 0, 0), head=(2, 0, 0), hold=(-.130, -.320, 1.130), up=(1, .12, .10), rune=(.10, .22, -.97), er=(-.8, -.8, .2), slide=(.44,), shoulders=(8, -6, 0, 3)),
        10: BACK, 13: {**BACK, 'pelvis': (.020, 0, -.070), 'hips': (-12, 2, 0), 'chest': (-16, 2, 0), 'foot_r': (.12, -.18, ANKLE + .09, 0), 'hold': (-.140, -.300, 1.220), 'slide': (.42,)},
        16: {**THRUST, 'pelvis': (.17, 0, -.130), 'hips': (5, 5, 0), 'chest': (6, 7, 0), 'foot_r': (.44, -.17, ANKLE + .02, 0), 'hold': (.340, -.265, 1.080), 'slide': (.28,), 'shoulders': (18, 12, 0, 4)},
        18: THRUST, 21: {**THRUST, 'pelvis': (.275, 0, -.175), 'hold': (.598, -.250, 1.005)},
        27: {**THRUST, 'pelvis': (.16, 0, -.110), 'hips': (5, 4, 0), 'chest': (4, 6, 0), 'hold': (.290, -.270, 1.020), 'slide': (.30,), 'shoulders': (14, 10, 0, 0)},
        32: dict(ride=(.5,), pelvis=(.040, 0, -.045), hips=(1, 1, 0), chest=(0, 2, 0), foot_r=(.16, -.18, ANKLE + .07, 0), hold=(.060, -.290, 1.040), slide=(.40,), shoulders=(4, 3, 0, 0)), 38: {}}),
    # Now and then he sets the spear on the ground and looks to both sides
    'IdleGuard': dict(loop=False, source='own', mocap=E.during(94, 2), over=True, keys={
        1: {}, 10: dict(ride=(.4,), hips=(5, 0, 0), chest=(9, 0, 0), hold=(.300, -.420, 1.120), up=(.62, .02, .78), rune=(.75, .20, -.60), er=(-.8, -.6, 0), slide=(.28,), palm=(-.70, -.45, .40)), 20: PLANT, 34: {**PLANT, 'chest': (24, 0, 0), 'head': (24, 0, 0)}, 46: {**PLANT, 'chest': (23, 0, 0), 'head': (22, 1, 0)},
        62: {**PLANT, 'chest': (12, 0, 0), 'head': (-28, 0, 0)}, 74: {**PLANT, 'head': (-8, 0, 0)}, 84: dict(ride=(.4,), hips=(5, 0, 0), chest=(9, 0, 0), hold=(.300, -.420, 1.120), up=(.62, .02, .78), rune=(.75, .20, -.60), er=(-.8, -.6, 0), slide=(.28,), palm=(-.70, -.45, .40)), 94: {}}),
    # The blow throws him on his back; the spear leaves his hands and drops beside him
    'Death': dict(loop=False, source='own', settle=35, mocap=E.on_back, keys={
        1: {}, 3: {}, 6: dict(left=(0,), ride=(.5,), hold=(.120, -.480, 1.150), up=(.86, -.10, .48), rune=(.48, .05, -.86)), 12: dict(AIR, left=(0,), hold=(.050, -.800, 1.250), up=(.75, -.35, .56), rune=(.56, .10, -.75)), 21: dict(AIR, left=(0,), hold=(-.050, -1.000, .380), up=(.93, -.34, .10), rune=(.10, 0, -.98)),
        **{f: dict(AIR, left=(0,), floor=(1,), hold=(-.050, -1.040, .040), up=(.95, -.30, 0), rune=(0, 0, -1)) for f in (27, 46)}}),
}
