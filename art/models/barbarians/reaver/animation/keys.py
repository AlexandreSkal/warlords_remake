"""Clips of the Reaver after the WBC2 unit ABGX (T648), read by art/models/humans/kit/make_clips.py; the words of a key are explained there.
The body is captured motion in every clip; the keys here carry the great axe: the right hand has it under the blades, the left one behind that (slide), on the way to the ball at its foot."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
from captured import Mocap, Take

FOOT_OUT, ANKLE, LEG = 9, .100, .870
DROPS = 7                                                        # Death: from this frame the axe is out of his hand
SWINGS = True                                                    # the axe comes down over his head instead of thrusting
LIMITS = {'Attack': dict(arm=.40, wrist=88, spin=55), 'Death': dict(arm=.40, trunk=.30)}      # metres and degrees (spin) between two frames; wrist: its bend, in the one hand that takes the axe back

# Stand: the axe across his thighs, the blades low at his right, the ball up at his left
REST = dict(pelvis=(0, 0, 0), hips=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), foot_l=(0, .19, ANKLE, 0), foot_r=(0, -.19, ANKLE, 0),
            hold=(.285, -.235, .950), up=(.05, -.90, -.38), rune=(.45, .35, -.80), er=(-.8, -.8, -.2), loose=(0,), floor=(0,), ride=(1,),
            left=(1,), slide=(-.50,), palm=(-.3, .2, -.9), el=(-.6, .9, -.3), lu=(.05, .40, -.92), lf=(.40, .10, -.90), lt=(1, 0, .3), ru=(.2, -.9, -.3), rf=(.5, -.8, -.1), rt=(0, 0, 1), shoulders=(0, 0, 0, 0))
STAND = Mocap(LEG, 'strong-stand-mirrored', frames=82, head=2); STAND.press = True
WALK = Mocap(LEG, 'swing-shoulders-walk', 'proud-walk', mix=.4, frames=26, reach=1.10, lift=1.1, head=2, open=8)
RUN = Mocap(LEG, 'leaning-run', frames=14, reach=1.22, head=6, open=10)
CHOP = Take(LEG, STAND, 'wood-chop', [(1, 8), (6, 14), (12, 22), (17, 28), (21, 32), (25, 37), (28, 39), (33, 50), (49, 74)], into=(1, 9), out=(36, 50))
STOOP = Take(LEG, STAND, 'lift-from-ground', [(1, 6), (12, 16), (18, 18.5), (24, 19), (38, 27.5), (48, 29), (58, 27.5), (72, 19), (78, 18.5), (84, 17), (98, 6)], into=(1, 14), out=(80, 98), follow=.2, at=(-.14, 0))
FALL = Take(LEG, STAND, 'fall-back', [(1, 0), (6, 6), (12, 17), (20, 24), (28, 31), (36, 40), (48, 46)], into=(1, 7), open=18)
SIDE = dict(hold=(.060, -.420, 1.000), up=(.94, -.10, -.20), rune=(-.20, .05, -.98), er=(-.9, -.5, .1), left=(0,))
DOWN = dict(hold=(.400, -.150, .200), up=(.05, -1, 0), rune=(.10, 0, -1), ride=(0,), trace=(1,), slide=(-.40,))
LIES = {**DOWN, 'rune': (1, .10, 0), 'hold': (.560, -.150, .035), 'trace': (0,), 'loose': (1,), 'left': (0,), 'floor': (1,)}
CLIPS = {
    # Sheet w: a swaggering stride with the axe in both hands across his body.
    'Walk': dict(loop=True, source='w', mocap=WALK, drop=.020, swing=.15, keys={1: {}, WALK.frames + 1: {}}),
    # The way to move at his balance speed: the axe at his side, the left arm drives
    'Run': dict(loop=True, source='own', mocap=RUN, drop=.010, swing=.40, grip=.25, lock=True, keys={1: SIDE, RUN.frames + 1: SIDE}),
    'Idle': dict(loop=True, source='stand', mocap=STAND, keys={1: {}, STAND.frames + 1: {}}),
    # Sheet f: swings the axe back past his right side, up over his head and brings it down with both hands; the left one lets go while the right one takes the axe back.
    'Attack': dict(loop=False, source='f', hit=25, mocap=CHOP, keys={
        1: {}, 7: dict(round=(1,), trace=(.6,), hold=(.320, -.400, 1.000), up=(-.15, -.97, .10), rune=(.60, -.10, -.79), slide=(-.36,)), 13: dict(round=(1,), trace=(.6,), hold=(.300, -.450, 1.250), up=(-.40, -.80, .42), rune=(.55, -.65, -.40), slide=(-.26,)),
        17: dict(round=(1,), trace=(.5,), hold=(.340, -.350, 1.750), up=(-.78, -.45, .42), rune=(.50, -.45, .70), slide=(-.24,)), 21: dict(round=(1,), trace=(.4,), hold=(.420, -.240, 2.100), up=(-.72, -.10, .68), rune=(.68, -.10, .72), slide=(-.24,)),
        23: dict(round=(1,), trace=(.4,), hold=(.640, -.220, 1.750), up=(.15, .28, .95), rune=(.98, 0, -.15), slide=(-.24,)), 25: dict(round=(1,), trace=(.3,), hold=(.760, -.200, 1.150), up=(.84, .48, .24), rune=(.28, 0, -.95), slide=(-.24,)),
        28: dict(left=(1,), round=(1,), trace=(.5,), hold=(.720, -.180, .980), up=(.80, .46, -.38), rune=(-.38, -.10, -.92), slide=(-.24,)), 34: dict(er=(-.39, -.33, -.32), left=(0,), round=(1,), trace=(.4,), hold=(.700, -.180, 1.000), up=(.72, .36, -.60), rune=(-.60, -.10, -.80), slide=(-.26,)),
        37: dict(trace=(.2,), left=(0,), hold=(.850, -.130, 1.190), up=(.64, .24, -.73), rune=(-.16, .97, .18), er=(.47, .11, -.50), slide=(-.28,)),
        40: dict(left=(0,), hold=(.680, -.250, 1.130), up=(.09, .03, -1), rune=(.41, .91, .06), er=(-.37, .57, -.09), slide=(-.30,)),
        44: dict(left=(.3,), hold=(.540, -.310, 1.040), up=(.01, -.67, -.79), rune=(.78, -.48, .41), er=(-.31, .50, -.78), slide=(-.42,)), 48: dict(slide=(-.48,)), 50: {}}),
    # Sheet c: lays the axe on the ground before the building, stands over it with his fists before his chest, and takes it up again. Plays over and over.
    'Convert': dict(loop=False, source='c', lies=(22, 74), mocap=STOOP, keys={
        1: {}, 5: dict(trace=(.5,), slide=(-.45,)), 10: dict(hold=(.420, -.200, .420), up=(.05, -1, -.10), rune=(.20, .1, -.97), ride=(0,), trace=(.7,)), 18: DOWN, 21: DOWN, 27: LIES, 69: LIES, 75: DOWN, 79: DOWN, 87: dict(hold=(.420, -.200, .450), up=(.05, -1, -.10), rune=(.20, .1, -.97), ride=(0,), trace=(.7,)), 98: {}}),
    # Sheet d: thrown on his back; the axe flies up out of his hands and drops beside him.
    'Death': dict(loop=False, source='d', settle=36, mocap=FALL, keys={
        1: {}, 6: dict(hold=(.400, -.300, 1.120), up=(.20, -.96, .10), rune=(.60, .2, -.70)), 10: dict(hold=(.500, -.560, 1.450), up=(.10, -.70, .70), rune=(.70, -.2, -.50), loose=(.8,), left=(0,), ride=(0,), spread=(30, 0)),
        14: dict(hold=(.250, -.850, 1.900), up=(.10, -.10, .99), rune=(.99, -.1, -.10), spread=(72, 0), loose=(1,), left=(0,), ride=(0,)), 17: dict(hold=(.150, -.870, 1.800), up=(-.25, -.10, .96), rune=(.96, -.1, .25), spread=(80, 0), loose=(1,), left=(0,), ride=(0,)), 20: dict(hold=(.050, -.900, 1.600), up=(-.60, -.10, .79), rune=(.79, -.1, .60), spread=(50, 0), loose=(1,), left=(0,), ride=(0,)),
        27: dict(hold=(-.050, -1.050, .400), up=(-.98, -.12, .10), rune=(.10, -.70, .70), loose=(1,), left=(0,), ride=(0,)), **{f: dict(hold=(-.050, -1.080, .060), up=(-.99, -.12, -.055), rune=(.12, -.99, 0), loose=(1,), left=(0,), ride=(0,), floor=(1,)) for f in (30, 48)}}),
}
