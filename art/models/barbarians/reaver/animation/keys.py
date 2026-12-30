"""Clips of the Reaver after the WBC2 unit ABGX (T648), read by art/models/humans/kit/make_clips.py; the words of a key are explained there.
The body is captured motion in every clip; the keys here carry the great axe: the right hand has it under the blades, the left one behind that (slide), on the way to the ball at its foot."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
from captured import Mocap, Take

FOOT_OUT, ANKLE, LEG = 9, .100, .870
DROPS = 7                                                        # Death: from this frame the axe is out of his hand
SWINGS = True                                                    # the axe comes down over his head instead of thrusting
LIMITS = {'Attack': dict(arm=.58, trunk=.27, spin=65), 'Death': dict(arm=.40, trunk=.30)}      # metres and degrees (spin) between two frames: in the leap the whole body spins round, and the axe comes down with it

# Stand: on guard with bent knees, the axe across before him, the blades higher than the ball
REST = dict(pelvis=(0, 0, 0), hips=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), foot_l=(0, .19, ANKLE, 0), foot_r=(0, -.19, ANKLE, 0),
            hold=(.480, -.330, 1.190), up=(-.02, -.95, .32), rune=(1, 0, -.02), er=(-.6, -.8, -.4), loose=(0,), floor=(0,), ride=(1,),
            left=(1,), round=(1,), slide=(-.50,), palm=(-.3, .2, -.9), el=(-.6, .9, -.3), lu=(.05, .40, -.92), lf=(.40, .10, -.90), lt=(1, 0, .3), ru=(.2, -.9, -.3), rf=(.5, -.8, -.1), rt=(0, 0, 1), shoulders=(0, 0, 0, 0))
STAND = Mocap(LEG, 'fight-stand', frames=50, head=2, up=.04); STAND.press = True
WALK = Mocap(LEG, 'swing-shoulders-walk', 'proud-walk', mix=.4, frames=26, reach=1.10, lift=1.1, head=2, open=8)
RUN = Mocap(LEG, 'leaning-run', frames=14, reach=1.22, head=6, open=10)
LEAP = Take(LEG, STAND, 'leap-chop', [(1, 3), (7, 4.5), (13, 8.5), (18, 11.5), (23, 14), (28, 16.5), (31, 19), (36, 25), (42, 31), (49, 39), (55, 48)], into=(1, 9), out=(41, 55), follow=0, wide=(.85, .9, .85), head=4)
ROAR = Take(LEG, STAND, 'lean-back', [(1, 0), (8, 1), (18, 3.5), (26, 8), (34, 4), (42, 8), (50, 4), (58, 13), (72, 26)], into=(1, 12), out=(56, 72), head=-6)
FALL = Take(LEG, STAND, 'fall-back', [(1, 0), (6, 6), (12, 17), (20, 24), (28, 31), (36, 40), (48, 46)], into=(1, 7), open=18)
SIDE = dict(hold=(.060, -.420, 1.000), up=(.94, -.10, -.20), rune=(-.20, .05, -.98), er=(-.9, -.5, .1), left=(0,), spread=(32, 0))
HIGH = dict(hold=(.080, -.480, 2.120), up=(.10, .34, .94), rune=(.95, -.10, -.10), er=(-.2, -1, -.2), left=(0,), ride=(1,))
SHAKE = {**HIGH, 'hold': (.260, -.560, 1.780), 'up': (.30, .20, .93)}
CLIPS = {
    # Sheet w: a swaggering stride, the axe hanging level in his right hand, the left arm free.
    'Walk': dict(loop=True, source='w', mocap=WALK, drop=.020, swing=.15, keys={1: SIDE, WALK.frames + 1: SIDE}),
    # The way to move at his balance speed: the axe at his side, the left arm drives
    'Run': dict(loop=True, source='own', mocap=RUN, drop=.010, swing=.40, grip=.25, lock=True, keys={1: {**SIDE, 'spread': (0, 0)}, RUN.frames + 1: {**SIDE, 'spread': (0, 0)}}),
    'Idle': dict(loop=True, source='stand', mocap=STAND, keys={1: {}, STAND.frames + 1: {}}),
    # Sheet f: leaps, spins round with the axe going up, and brings it down with both hands and his whole weight as he lands. Keys seen from his chest (turn).
    'Attack': dict(loop=False, source='f', hit=28, mocap=LEAP, keys={
        1: {}, 7: dict(turn=(1,), hold=(.365, -.303, 1.192), up=(-.34, -1.20, .34), slide=(-.44,), rune=(.77, .40, .09)), 13: dict(turn=(1,), hold=(.534, -.373, 1.414), up=(-.26, -.43, .17), rune=(.64, -.37, -.07), left=(0,), slide=(-.32,)),
        18: dict(turn=(1,), hold=(.371, -.229, 1.839), up=(-.89, -.37, .34), rune=(.48, -.13, .78), left=(0,), slide=(-.26,)), 23: dict(turn=(1,), hold=(.452, -.164, 2.069), up=(-.69, -.09, 1.10), rune=(.74, .05, .72), left=(.25,), slide=(-.24,)),
        26: dict(turn=(1,), hold=(.700, -.320, 1.460), up=(.38, -.65, .68), rune=(.97, -.12, -.32), left=(.9,), slide=(-.24,)), 28: dict(turn=(1,), hold=(.638, -.305, 1.050), up=(.36, -.62, -.42), rune=(.55, -.29, -1.12), slide=(-.244,)), 31: dict(turn=(1,), hold=(.378, -.436, .983), up=(.08, -.92, -.42), rune=(.75, .45, -.91), slide=(-.287,)),
        36: dict(turn=(1,), hold=(.423, -.355, 1.069), up=(.26, -1.11, -.38), rune=(.60, .35, -.90), slide=(-.271,)), 45: dict(turn=(.5,), hold=(.371, -.302, 1.193), up=(-.24, -.76, .14), rune=(1.35, -.04, -.07), slide=(-.296,)), 55: {}}),
    # Sheet c: takes a building with a roar: chest out, the great axe thrust up in his right fist and pumped three times, the left arm thrown wide. Plays over and over.
    'Convert': dict(loop=False, source='c', mocap=ROAR, keys={
        1: {}, 9: dict(hold=(.590, -.380, 1.450), up=(-.18, -.69, .81), rune=(.90, .1, -.2), left=(0,)), 14: dict(hold=(.600, -.520, 1.840), up=(-.12, .05, .99), rune=(.95, 0, 0), left=(0,)), 18: HIGH, 26: SHAKE, 34: HIGH, 42: SHAKE, 50: HIGH, 61: dict(hold=(.596, -.366, 1.454), up=(-.18, -.69, .81), rune=(.90, .1, -.2), left=(.3,)), 72: {}}),
    # Sheet d: thrown on his back; the axe flies up out of his hands and drops beside him.
    'Death': dict(loop=False, source='d', settle=36, mocap=FALL, keys={
        1: {}, 6: dict(spread=(35, 0), hold=(.460, -.340, 1.150), up=(.20, -.96, .10), rune=(.90, .2, -.30), left=(.4,)), 10: dict(hold=(.500, -.560, 1.450), up=(.10, -.70, .70), rune=(.70, -.2, -.50), loose=(.8,), left=(0,), ride=(0,), spread=(30, 0)),
        14: dict(hold=(.250, -.850, 1.900), up=(.10, -.10, .99), rune=(.99, -.1, -.10), spread=(84, 0), loose=(1,), left=(0,), ride=(0,)), 17: dict(hold=(.150, -.870, 1.800), up=(-.25, -.10, .96), rune=(.96, -.1, .25), spread=(95, 0), loose=(1,), left=(0,), ride=(0,)), 20: dict(hold=(.050, -.900, 1.600), up=(-.60, -.10, .79), rune=(.79, -.1, .60), spread=(50, 0), loose=(1,), left=(0,), ride=(0,)),
        27: dict(hold=(-.050, -1.050, .400), up=(-.98, -.12, .10), rune=(.10, -.70, .70), loose=(1,), left=(0,), ride=(0,)), **{f: dict(hold=(-.050, -1.080, .060), up=(-.99, -.12, -.055), rune=(.12, -.99, 0), loose=(1,), left=(0,), ride=(0,), floor=(1,)) for f in (30, 48)}}),
}
