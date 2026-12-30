"""Key poses of the Barbarian after the WBC2 unit ABIX (T638), read by art/models/humans/kit/make_clips.py; the words of a key are explained there.
The spear is in his right hand, the tall shield in the fist of the left one (hold2, up2, rune2: the bar, its top, where its face looks)."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
from captured import Mocap

FOOT_OUT, ANKLE, LEG = 9, .100, .865                             # LEG: hip to ankle, straight
BALL, DROP = .135, .070                                          # from the ankle to the ball of the foot: ahead, down
DROPS = 11                                                       # Death: from this frame the spear is out of his hand


def heel(forward, left, pitch):
    """Ankle of a planted foot whose heel lifts: the ball of the foot stays where it is."""
    a = math.radians(pitch); return forward + BALL - (BALL * math.cos(a) - DROP * math.sin(a)), left, ANKLE - DROP + BALL * math.sin(a) + DROP * math.cos(a), pitch


# Stand: the spear upright on the ground beside him, the shield before his left shoulder
REST = dict(pelvis=(0, 0, -.022), hips=(-8, 0, 0), chest=(-6, 2, 0), head=(0, 2, 0), foot_l=(.090, .185, ANKLE, 0), foot_r=(-.090, -.190, ANKLE, 0),
            hold=(.225, -.345, 1.010), up=(.02, .02, 1), rune=(1, -.10, -.02), er=(-1, -.35, -.3), loose=(0,), floor=(1,),
            hold2=(.420, .330, 1.180), up2=(-.12, .02, 1), rune2=(1, .30, .10), el=(-.4, .7, -.7), loose2=(0,), left=(0,), slide=(0,), palm=(0, 1, 0),
            lu=(.05, .40, -.92), lf=(.40, .10, -.90), lt=(1, 0, .3), ru=(.2, -.9, -.3), rf=(.5, -.8, -.1), rt=(0, 0, 1), shoulders=(0, 0, 0, 0))
WALK = Mocap(LEG, 'proud-walk', 'swing-shoulders-walk', mix=.3, frames=26, reach=1.06, lift=1.15, head=2, open=8)
RUN = Mocap(LEG, 'long-run', frames=20, reach=.62, roll=1.14, bob=.6, start=3, head=5, open=8, upright=5, calm=.6)
# On the way: the spear level at his side, the shield ahead
LEVEL = dict(hold=(.080, -.420, 1.080), up=(.98, .06, .16), rune=(.16, .05, -.98), er=(-.9, -.5, .3), floor=(0,), hold2=(.430, .300, 1.200), up2=(-.14, .04, 1), rune2=(1, .25, .12))
RACE = {**LEVEL, 'hold': (.060, -.440, 1.060), 'up': (.98, .06, .20), 'rune': (.20, .05, -.98), 'hold2': (.430, .320, 1.180), 'up2': (-.24, .04, .97), 'rune2': (.97, .20, .22)}
STEP = dict(foot_l=(.330, .180, ANKLE, 0), foot_r=heel(-.130, -.190, 28))
# The throw: right side drawn far back, then the whole body behind the spear
DRAWN = dict(pelvis=(-.070, 0, -.070), hips=(-26, -3, 0), chest=(-30, -8, 0), head=(4, 0, 0), foot_l=(.250, .180, .150, -12), foot_r=(-.170, -.190, ANKLE, 0), hold=(-.290, -.360, 1.370), up=(.95, .10, .28), rune=(.28, .12, -.95), er=(-.6, -.6, 1.2), floor=(0,), hold2=(.520, .260, 1.360), up2=(-.10, .10, 1), rune2=(1, .20, .08), shoulders=(4, -10, 4, 10))
THROW = dict(pelvis=(.150, 0, -.120), hips=(10, 10, 0), chest=(22, 14, 0), head=(0, 4, 0), **STEP, hold=(.720, -.260, 1.260), up=(.94, .19, .30), rune=(.30, .06, -.95), er=(-.4, -.9, .2), floor=(0,), hold2=(.280, .500, 1.060), up2=(-.10, .28, .95), rune2=(.90, .45, 0), el=(-.7, .6, -.4), shoulders=(-6, 16, 2, 6))
SPENT = {**THROW, 'pelvis': (.170, 0, -.150), 'hips': (17, 12, 0), 'chest': (30, 20, 0), 'head': (0, 8, 0), 'hold': (.640, .060, .980), 'up': (.86, .30, -.40), 'rune': (-.36, -.10, -.93)}
FLAT = dict(pelvis=(-.50, 0, -.840), hips=(0, -88, 0), chest=(0, 0, 0), head=(-14, -84, 0), foot_l=(.335, .24, .11, -72), foot_r=(.345, -.22, .11, -74), hold=(.05, -1.000, .04), up=(.96, -.28, 0), rune=(0, 0, -1), loose=(1,), floor=(1,), hold2=(-1.840, .560, .075), up2=(-.90, .43, 0), rune2=(0, 0, 1), loose2=(1,),
            lu=(-.15, .98, -.10), lf=(-.55, .83, -.02), lt=(-.8, -.5, .2), ru=(.45, -.88, -.12), rf=(.80, -.60, -.04), rt=(0, 0, 1), shoulders=(0, 0, 0, 0))
CLIPS = {
    # Sheet w: strides with the spear level at his side and the shield ahead. Motion captured.
    'Walk': dict(loop=True, source='w', mocap=WALK, drop=.020, swing=.20, swing2=.10, keys={1: LEVEL, WALK.frames + 1: LEVEL}),
    # The way to move at his balance speed (T189)
    'Run': dict(loop=True, source='own', mocap=RUN, drop=.010, swing=.20, swing2=.10, grip=.25, keys={1: RACE, RUN.frames + 1: RACE}),
    # Standing: WBC2 holds one frame; ours breathes.
    'Idle': dict(loop=True, source='stand', keys={1: {}, 33: dict(pelvis=(0, .006, -.030), chest=(-6, 4, 0), head=(0, 1, 0), hold2=(.424, .332, 1.168), up2=(-.14, .02, 1), shoulders=(0, 0, 2, 2)), 65: {}}),
    # Sheet f: draws the spear back behind his shoulder, steps in and throws it; the hand stays empty until he has turned back and takes the next one behind him.
    'Attack': dict(loop=False, source='f', release=18, gone=(19, 32), keys={
        1: {},
        5: dict(pelvis=(-.030, 0, -.050), hips=(-20, -1, 0), chest=(-22, -3, 0), head=(2, 1, 0), hold=(.000, -.430, 1.260), up=(.80, .04, .60), rune=(.60, .06, -.80), er=(-.8, -.7, .3), floor=(0,), hold2=(.480, .300, 1.280), shoulders=(2, -5, 2, 5), foot_l=(.170, .183, .150, -4)),
        10: DRAWN, 12: {**DRAWN, 'pelvis': (-.030, 0, -.085), 'foot_l': (.310, .180, .115, -4), 'hold': (-.270, -.370, 1.380)},
        15: dict(pelvis=(.070, 0, -.100), hips=(-8, 4, 0), chest=(-4, 4, 0), head=(0, 3, 0), foot_l=(.330, .180, ANKLE, 0), foot_r=heel(-.150, -.190, 12), hold=(.220, -.430, 1.400), up=(.95, .06, .30), rune=(.30, .06, -.95), er=(-.6, -.8, .7), floor=(0,), hold2=(.420, .400, 1.220), up2=(-.10, .18, .98), rune2=(.95, .30, .04), shoulders=(-2, 4, 3, 8)),
        18: THROW, 21: SPENT, 24: {**SPENT, 'pelvis': (.150, 0, -.140), 'chest': (24, 18, 0), 'hold': (.520, .000, .900)},
        31: dict(pelvis=(.040, 0, -.060), hips=(-10, 3, 0), chest=(-14, 4, 0), head=(0, 3, 0), hold=(-.020, -.480, .960), up=(.55, -.10, .83), rune=(.83, .10, -.55), er=(-.8, -.6, 0), floor=(0,), hold2=(.390, .380, 1.150), up2=(-.12, .10, 1), foot_l=(.200, .183, .150, -3), foot_r=heel(-.100, -.190, 10)),
        38: {}}),
    # Sheet a: now and then he lifts the shield over his head and leans on the spear.
    'IdleShield': dict(loop=False, source='a', keys={
        1: {},
        9: dict(chest=(-10, 0, 0), hips=(-10, 0, 0), head=(6, -4, 0), hold2=(.480, .360, 1.460), up2=(-.40, .04, .92), rune2=(.92, .22, .40), el=(-.3, .9, -.4), shoulders=(0, 0, 8, 0)),
        18: dict(chest=(-14, -4, 0), hips=(-12, -1, 0), head=(12, -12, 0), hold2=(.440, .400, 1.720), up2=(-.80, .02, .60), rune2=(.60, .12, .80), el=(-.1, 1, -.2), shoulders=(0, 0, 16, 0)),
        28: dict(chest=(-8, -4, 0), hips=(-8, -1, 0), head=(-10, -12, 0), hold2=(.470, .360, 1.740), up2=(-.78, -.06, .62), rune2=(.62, .02, .78), el=(-.1, 1, -.2), shoulders=(0, 0, 16, 0)),
        38: dict(chest=(-14, -4, 0), hips=(-12, -1, 0), head=(12, -12, 0), hold2=(.440, .400, 1.720), up2=(-.80, .02, .60), rune2=(.60, .12, .80), el=(-.1, 1, -.2), shoulders=(0, 0, 16, 0)),
        48: dict(chest=(-9, 2, 0), head=(4, 0, 0), hold2=(.470, .350, 1.380), up2=(-.30, .04, .95), rune2=(.95, .24, .30), el=(-.3, .9, -.5), shoulders=(0, 0, 6, 0)),
        57: {}}),
    # Sheet d: thrown back, he falls on his back with his arms wide; the shield flies over his head, the spear drops beside him.
    'Death': dict(loop=False, source='d', settle=27, limp=True, keys={
        1: {},
        5: dict(pelvis=(-.060, 0, -.050), hips=(-4, -8, 0), chest=(0, -16, 0), head=(0, -14, 0), hold=(.200, -.480, 1.080), up=(.10, .04, 1), rune=(1, .10, -.10), floor=(0,), hold2=(.380, .420, 1.380), up2=(-.30, .06, .95), rune2=(.95, .20, .30), shoulders=(-4, -4, 6, 6)),
        10: dict(pelvis=(-.180, 0, -.140), hips=(0, -20, 0), chest=(0, -18, 0), head=(0, -20, 0), hold=(.020, -.600, 1.080), up=(.10, -.20, .97), rune=(.97, .10, -.10), floor=(0,), hold2=(.140, .420, 1.560), up2=(-.72, .06, .68), rune2=(.68, .14, .72), foot_l=(.170, .190, .170, -12), foot_r=(-.040, -.195, ANKLE, 0), shoulders=(-4, -4, 10, 6)),
        15: dict(pelvis=(-.330, 0, -.380), hips=(0, -42, 0), chest=(0, -8, 0), head=(0, -34, 0), foot_l=(.260, .200, .270, -34), foot_r=(.110, -.200, .130, -18), hold=(-.050, -.840, .760), up=(.45, -.40, .80), rune=(.80, .10, -.20), loose=(1,), floor=(0,), hold2=(-.560, .420, 1.500), up2=(-.98, .10, .10), rune2=(.10, .06, 1), loose2=(1,), lu=(.10, .80, .58), lf=(-.10, .72, .68), lt=(-.9, 0, .2), ru=(.40, -.88, .20), rf=(.60, -.74, .28), rt=(0, .3, 1)),
        20: dict(pelvis=(-.450, 0, -.670), hips=(0, -66, 0), chest=(0, -2, 0), head=(-4, -56, 0), foot_l=(.330, .220, .290, -58), foot_r=(.300, -.210, .200, -54), hold=(.000, -.960, .340), up=(.82, -.38, .42), rune=(.42, 0, -.90), loose=(1,), floor=(0,), hold2=(-1.340, .480, .800), up2=(-.95, .24, -.20), rune2=(-.20, 0, .98), loose2=(1,), lu=(-.05, .94, .30), lf=(-.36, .84, .38), lt=(-.8, -.4, .3), ru=(.44, -.88, .10), rf=(.76, -.62, .14), rt=(0, 0, 1)),
        25: {**FLAT, 'pelvis': (-.490, 0, -.820), 'hips': (0, -82, 0), 'head': (-10, -74, 0), 'foot_l': (.325, .235, .20, -68), 'foot_r': (.335, -.22, .14, -70), 'hold': (.045, -.995, .08), 'hold2': (-1.780, .545, .19), 'up2': (-.92, .38, -.06)},
        29: FLAT, 32: {**FLAT, 'head': (-14, -80, 0)}, 36: FLAT, 48: FLAT}),
}
