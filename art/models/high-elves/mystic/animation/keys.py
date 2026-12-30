"""Clips of the Mystic (T703), read by art/models/humans/kit/make_clips.py; the words of a key are explained there. Bare hands; body and legs are captured (../../units/elf.py).
The spell is that of the White Mage: gathered between his hands, pushed ahead with both palms."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../units'))
import elf
from elf import ANKLE, FOOT_OUT

LEG = .855; E = elf.Elf(LEG, open=20, stance=.45, reach=.92, walk=28)
LIMITS = {'Death': dict(arm=.40, trunk=.30, spin=60)}
# Stand: the arms a little out over bag and satchel, the hands before the belt
CALM = dict(arms=(1, 1), lu=(.16, .62, -.80), lf=(.70, .02, -.52), lt=(.3, -.5, .8), ru=(.10, -.62, -.80), rf=(.66, .02, -.62), rt=(.5, .5, .6))
REST = elf.rest(**CALM)
OWN = dict(arms=(1, 1))
GATHER = dict(OWN, pelvis=(-.020, 0, -.060), hips=(0, 8, 0), chest=(0, 18, 0), head=(0, 14, 0), lu=(.10, .52, -.85), lf=(.80, -.46, -.10), lt=(-.1, -.5, .86), ru=(.10, -.52, -.85), rf=(.80, .46, -.10), rt=(-.1, .5, .86), shoulders=(6, 6, 2, 2), bend=(12, 12), foot_l=(.14, .18, ANKLE, 0), foot_r=(-.09, -.19, ANKLE, 0))
PUSH = dict(OWN, pelvis=(.050, 0, -.045), hips=(0, 4, 0), chest=(0, 6, 0), head=(0, -2, 0), lu=(.93, .24, -.18), lf=(.98, .02, .04), lt=(0, -1, .1), ru=(.93, -.24, -.18), rf=(.98, -.02, .04), rt=(0, 1, .1), shoulders=(12, 12, 3, 3), bend=(58, 58), foot_l=(.14, .18, ANKLE, 0), foot_r=(-.09, -.19, ANKLE, 0))
LIGHT = dict(OWN, lu=(.34, .52, -.78), lf=(.62, -.18, .76), lt=(-.7, -.5, .4), chest=(4, 0, 0), head=(8, 5, 0), bend=(20, 0))
CLIPS = {
    'Walk': dict(loop=True, source='own', mocap=E.walk, drop=.020, swing=0, keys={1: dict(arms=(0, 0), spread=(9, 9)), E.walk.frames + 1: dict(arms=(0, 0), spread=(9, 9))}),
    # The way to move at his balance speed (T189)
    'Run': dict(loop=True, source='own', mocap=E.run, drop=.010, swing=0, grip=.25, lock=True, keys={1: dict(arms=(0, 0), spread=(18, 12)), E.run.frames + 1: dict(arms=(0, 0), spread=(18, 12))}),
    'Idle': dict(loop=True, source='stand', mocap=E.stand, keys={1: {}, 27: dict(lf=(.70, .00, -.48), rf=(.66, .04, -.58)), E.stand.frames + 1: {}}),
    # Hunches over his hands, gathers the light, rises and pushes it at the enemy with both arms
    'Attack': dict(loop=False, source='own', release=21, mocap=E.during(43), over=True, keys={
        1: {}, 5: {**GATHER, 'pelvis': (-.010, 0, -.030), 'hips': (0, 4, 0), 'chest': (0, 9, 0), 'head': (0, 7, 0), 'foot_l': (.08, .185, ANKLE + .04, 0), 'lf': (.78, -.34, -.30), 'rf': (.78, .30, -.36), 'bend': (6, 6)}, 9: GATHER, 12: {**GATHER, 'pelvis': (-.030, 0, -.070), 'chest': (0, 20, 0), 'lf': (.76, -.52, -.02), 'rf': (.76, .52, -.02)},
        17: {**PUSH, 'pelvis': (.010, 0, -.060), 'chest': (0, 12, 0), 'head': (0, 6, 0), 'lu': (.55, .50, -.60), 'lf': (.92, -.24, .16), 'lt': (-.1, -.72, .68), 'ru': (.55, -.50, -.60), 'rf': (.92, .24, .16), 'rt': (-.1, .72, .68), 'bend': (40, 40)},
        21: PUSH, 25: {**PUSH, 'pelvis': (.054, 0, -.047)}, 30: {**PUSH, 'pelvis': (.040, 0, -.040), 'chest': (0, 5, 0), 'lu': (.91, .26, -.24), 'ru': (.91, -.26, -.24)},
        36: dict(OWN, pelvis=(.010, 0, -.018), chest=(0, 2, 0), foot_l=(.07, .185, ANKLE + .035, 0), lu=(.44, .42, -.80), lf=(.88, -.10, -.40), lt=(.2, -.8, .5), ru=(.36, -.44, -.83), rf=(.80, .10, -.56), rt=(.4, .7, .5), bend=(20, 20)), 43: {}}),
    # Now and then he lifts the left hand and looks at what grows in it
    'IdleLight': dict(loop=False, source='own', mocap=E.during(70, 2), over=True, keys={1: {}, 14: LIGHT, 28: {**LIGHT, 'head': (10, 8, 3), 'lf': (.64, -.24, .73)}, 42: {**LIGHT, 'head': (6, 3, 0), 'lf': (.58, -.14, .80)}, 54: LIGHT, 70: {}}),
    # Struck, he rears up, sinks to his knees and falls on his face
    'Death': dict(loop=False, source='own', settle=34, lay=(28, 38, .02, .04), thick=(.17, .165, .165), nod=[(1, 0), (28, 0), (38, 26), (52, 26)], mocap=E.on_face, keys={1: {}, 8: dict(arms=(0, 0)), 52: dict(arms=(0, 0))}),
}
