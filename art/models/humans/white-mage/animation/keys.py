"""Key poses of the White Mage after the WBC2 unit AHGW (T607), read by ../../kit/make_clips.py; the words of a key are explained there. Bare hands: both arms are free."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
from captured import Mocap

FOOT_OUT, ANKLE, LEG = 9, .105, .785                             # LEG: hip to ankle, straight
BALL, DROP = .120, .070                                          # from the ankle to the ball of the foot: ahead, down


def heel(forward, left, pitch):
    """Ankle of a planted foot whose heel lifts: the ball of the foot stays where it is."""
    a = math.radians(pitch); return forward + BALL - (BALL * math.cos(a) - DROP * math.sin(a)), left, ANKLE - DROP + BALL * math.sin(a) + DROP * math.cos(a), pitch


# Stand: an old man, a little bent, the right hand at the belt, the left one before the belly
REST = dict(pelvis=(0, 0, -.016), hips=(0, 2, 0), chest=(0, 7, 0), head=(0, 4, 0), foot_l=(.050, .130, ANKLE, 0), foot_r=(-.040, -.130, ANKLE, 0),
            lu=(.12, .40, -.91), lf=(.72, -.22, -.52), lt=(.3, -.5, .8), ru=(-.02, -.42, -.90), rf=(.55, .12, -.80), rt=(.7, .5, .4), shoulders=(0, 0, 0, 0))
WALK = Mocap(LEG, 'proud-walk', 'swing-shoulders-walk', mix=.3, frames=28, reach=.96, lift=1.0, head=4, open=10)
RUN = Mocap(LEG, 'long-run', frames=20, reach=.55, roll=1.18, bob=.7, start=3, head=5, open=12, upright=6, calm=.5)
WIDE = dict(foot_l=(.190, .125, ANKLE, 0), foot_r=(-.170, -.140, ANKLE, 0))
# Hunched over the light he gathers between his hands
GATHER = dict(pelvis=(-.020, 0, -.090), hips=(0, 12, 0), chest=(0, 26, 0), head=(0, 26, 0), lu=(.10, .52, -.85), lf=(.80, -.52, -.28), lt=(-.1, -.5, .86), ru=(.10, -.52, -.85), rf=(.80, .52, -.28), rt=(-.1, .5, .86), shoulders=(6, 6, 2, 2), bend=(12, 12), **WIDE)
# Both arms straight ahead, the palms towards the enemy
PUSH = dict(pelvis=(.045, 0, -.060), hips=(0, 6, 0), chest=(0, 8, 0), head=(0, 2, 0), lu=(.93, .24, -.18), lf=(.98, .02, .04), lt=(0, -1, .1), ru=(.93, -.24, -.18), rf=(.98, -.02, .04), rt=(0, 1, .1), shoulders=(12, 12, 3, 3), bend=(58, 58), **WIDE)
FACE = dict(pelvis=(.30, 0, -.810), hips=(4, 90, 0), chest=(2, 2, 0), head=(26, 76, 0), foot_l=(-.560, .15, .12, 132), foot_r=(-.555, -.15, .12, 132),
            lu=(.62, .75, -.20), lf=(.90, -.30, -.05), lt=(0, -1, .1), ru=(.55, -.80, -.20), rf=(.92, .30, -.04), rt=(0, 1, .1), shoulders=(0, 0, 10, 10))
BEARD = dict(lu=(.36, .34, -.86), lf=(.44, -.42, .79), lt=(-.6, -.5, .2))
# He converts a building: the right arm low and out, then across the chest to where the left hand waits
OPEN = dict(pelvis=(-.010, -.030, -.055), hips=(-8, 4, 0), chest=(-14, 8, 0), head=(-4, 4, 0), lu=(.10, .62, -.78), lf=(.62, .10, -.55), lt=(.2, -.6, .7), ru=(-.10, -.74, -.66), rf=(.42, -.62, -.40), rt=(.5, .4, .7), shoulders=(0, 0, 2, 4), bend=(6, 30), **WIDE)
CAST = dict(pelvis=(.030, .035, -.060), hips=(12, 4, 0), chest=(20, 6, 0), head=(14, 2, 0), lu=(.42, .62, -.60), lf=(.86, .10, .44), lt=(-.3, -.7, .5), ru=(.80, -.02, -.34), rf=(.72, .62, .30), rt=(-.2, .1, 1), shoulders=(4, 14, 3, 4), bend=(34, 34), **WIDE)
SWEEP = dict(pelvis=(.010, 0, -.075), hips=(2, 6, 0), chest=(2, 14, 0), head=(4, 10, 0), lu=(.28, .56, -.74), lf=(.86, -.02, .02), lt=(0, -.8, .6), ru=(.42, -.52, -.74), rf=(.94, .06, -.12), rt=(.1, .5, .8), shoulders=(2, 8, 2, 2), bend=(20, 24), **WIDE)
CLIPS = {
    # Sheet w: he strides, the arms swing. Motion captured.
    'Walk': dict(loop=True, source='w', mocap=WALK, drop=.020, swing=0, keys={1: {}, WALK.frames + 1: {}}),
    # The way to move at his balance speed (T189)
    'Run': dict(loop=True, source='own', mocap=RUN, swing=0, grip=.25, keys={1: {}, RUN.frames + 1: {}}),
    # Standing: WBC2 holds two frames; ours breathes.
    'Idle': dict(loop=True, source='stand', keys={1: {}, 33: dict(pelvis=(0, .006, -.021), chest=(1, 9, 0), head=(1, 3, 0), lf=(.72, -.24, -.49), shoulders=(0, 0, 1.5, 1.5)), 65: {}}),
    # Sheet f: he hunches over his hands, gathers the light, rises and pushes it at the enemy with both arms.
    'Attack': dict(loop=False, source='f', release=21, keys={
        1: {},
        5: dict(pelvis=(-.010, 0, -.050), hips=(0, 6, 0), chest=(0, 16, 0), head=(0, 14, 0), foot_l=(.120, .127, .150, -6), foot_r=(-.105, -.135, ANKLE, 0), lu=(.10, .48, -.87), lf=(.78, -.40, -.42), lt=(.1, -.5, .85), ru=(.05, -.50, -.86), rf=(.72, .34, -.52), rt=(.2, .5, .8), bend=(6, 6)),
        9: GATHER, 12: {**GATHER, 'pelvis': (-.030, 0, -.100), 'chest': (0, 29, 0), 'lf': (.76, -.58, -.22), 'rf': (.76, .58, -.22)},
        17: {**PUSH, 'pelvis': (.010, 0, -.080), 'chest': (0, 16, 0), 'head': (0, 12, 0), 'lu': (.55, .50, -.60), 'lf': (.92, -.24, .16), 'lt': (-.1, -.72, .68), 'ru': (.55, -.50, -.60), 'rf': (.92, .24, .16), 'rt': (-.1, .72, .68), 'bend': (40, 40)},
        21: PUSH, 25: {**PUSH, 'pelvis': (.050, 0, -.062)}, 30: {**PUSH, 'pelvis': (.040, 0, -.056), 'chest': (0, 7, 0), 'lu': (.91, .26, -.24), 'ru': (.91, -.26, -.24)},
        35: dict(pelvis=(.010, 0, -.034), hips=(0, 4, 0), chest=(0, 8, 0), head=(0, 4, 0), foot_l=(.120, .127, .135, -4), foot_r=(-.105, -.135, ANKLE, 0), lu=(.44, .40, -.80), lf=(.88, -.14, -.40), lt=(.2, -.8, .5), ru=(.36, -.42, -.83), rf=(.80, .10, -.56), rt=(.4, .7, .5), bend=(20, 20)),
        42: {}}),
    # Sheet a: now and then he strokes his beard and thinks.
    'IdleBeard': dict(loop=False, source='a', keys={
        1: {}, 12: {**BEARD, 'head': (3, 6, 0)}, 22: {**BEARD, 'chest': (0, 8, 0), 'head': (4, 12, 0), 'lf': (.50, -.42, .72)}, 32: {**BEARD, 'head': (5, 7, 2)},
        42: {**BEARD, 'chest': (0, 8, 0), 'head': (4, 13, 1), 'lf': (.52, -.42, .70)}, 54: {**BEARD, 'chest': (4, 6, 0), 'head': (16, 5, 0)}, 72: {}}),
    # Sheet c: legs apart, he sweeps the right hand twice from his side up across the chest, the left one lifted to meet it. Plays over and over.
    'Convert': dict(loop=False, source='c', keys={
        1: {}, 5: dict(pelvis=(-.010, 0, -.045), foot_l=(.120, .127, .145, -5), foot_r=(-.105, -.135, ANKLE, 0), chest=(-6, 9, 0), ru=(-.06, -.62, -.78), rf=(.48, -.30, -.68), rt=(.6, .5, .5)),
        11: OPEN, 17: SWEEP, 23: CAST, 28: {**CAST, 'chest': (22, 5, 0), 'rf': (.70, .60, .38)}, 34: SWEEP, 40: OPEN, 44: {**OPEN, 'chest': (-16, 9, 0)}, 50: SWEEP, 56: CAST, 62: {**CAST, 'chest': (22, 5, 0), 'rf': (.70, .60, .38)}, 68: SWEEP,
        74: dict(pelvis=(-.005, 0, -.035), foot_l=(.120, .127, .135, -4), foot_r=(-.105, -.135, ANKLE, 0), chest=(0, 8, 0), lu=(.20, .48, -.84), lf=(.80, -.12, -.34), ru=(.10, -.48, -.87), rf=(.68, .10, -.68), rt=(.6, .6, .4), bend=(6, 8)), 80: {}}),
    # Sheet d: struck, he throws up his hands, sinks to his knees and falls on his face.
    'Death': dict(loop=False, source='d', settle=30, keys={
        1: {},
        7: dict(pelvis=(-.030, 0, -.030), hips=(-3, -6, 0), chest=(-6, -13, 0), head=(-4, -18, 0), lu=(.42, .72, -.40), lf=(.62, .10, .72), lt=(-.6, -.6, .2), ru=(.40, -.75, -.40), rf=(.62, -.10, .74), rt=(-.6, .6, .2), shoulders=(0, 0, 8, 8)),
        12: dict(pelvis=(.055, 0, -.190), hips=(4, 6, 0), chest=(4, 20, 0), head=(4, 22, 0), foot_l=heel(.050, .130, 22), foot_r=heel(-.040, -.130, 32), lu=(.40, .60, -.62), lf=(.76, -.30, .30), lt=(-.3, -.8, .4), ru=(.42, -.60, -.62), rf=(.76, .30, .24), rt=(-.3, .8, .4)),
        18: dict(pelvis=(.110, 0, -.420), hips=(4, 8, 0), chest=(4, 18, 0), head=(4, 22, 0), foot_l=(-.210, .140, .15, 104), foot_r=(-.235, -.140, .15, 104), lu=(.44, .56, -.68), lf=(.80, .05, -.40), lt=(.1, -.9, .4), ru=(.46, -.56, -.66), rf=(.80, -.05, -.42), rt=(.1, .9, .4)),
        23: dict(pelvis=(.190, 0, -.500), hips=(4, 30, 0), chest=(3, 10, 0), head=(8, 30, 0), foot_l=(-.250, .145, .13, 120), foot_r=(-.270, -.145, .13, 120), lu=(.62, .58, -.52), lf=(.88, .06, -.46), lt=(0, -.9, .4), ru=(.60, -.60, -.52), rf=(.88, -.06, -.46), rt=(0, .9, .4)),
        28: dict(pelvis=(.280, 0, -.700), hips=(4, 70, 0), chest=(2, 5, 0), head=(18, 60, 0), foot_l=(-.450, .15, .12, 130), foot_r=(-.455, -.15, .12, 130), lu=(.66, .70, -.24), lf=(.92, -.12, -.35), lt=(0, -.95, .3), ru=(.62, -.74, -.24), rf=(.92, .14, -.35), rt=(0, .95, .3), shoulders=(0, 0, 8, 8)),
        32: FACE, 35: {**FACE, 'head': (26, 72, 0)}, 38: FACE, 50: FACE}),
}
