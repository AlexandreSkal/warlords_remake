"""Key poses of the Titan of the Humans after the WBC2 unit ATHX (T607), read by ../../kit/make_clips.py; the words of a key are explained there."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
from captured import Mocap

FOOT_OUT, ANKLE, LEG = 9, .100, .820                             # LEG: hip to ankle, straight
BALL, DROP = .130, .070                                          # from the ankle to the ball of the foot: ahead, down
DROPS = 17                                                       # Death: from this frame the sword is out of his hands
BOTH = {'Walk': (1, 29), 'Run': (1, 21), 'Idle': (1, 73), 'Attack': (1, 40), 'Death': (1, 11), 'Burst': (1, 28)}


def heel(forward, left, pitch):
    """Ankle of a planted foot whose heel lifts: the ball of the foot stays where it is."""
    a = math.radians(pitch); return forward + BALL - (BALL * math.cos(a) - DROP * math.sin(a)), left, ANKLE - DROP + BALL * math.sin(a) + DROP * math.cos(a), pitch


def fist(up, fore):
    """Where the left palm looks when its forearm comes from `fore` and the thumb lies towards `up`."""
    (a, b, c), (x, y, z) = fore, up; return b * z - c * y, c * x - a * z, a * y - b * x


# Stand: the sword upright in both hands before his right shoulder, legs wide
REST = dict(pelvis=(0, 0, -.020), hips=(-4, 0, 0), chest=(-8, 2, 0), head=(0, 4, 0), foot_l=(.070, .200, ANKLE, 0), foot_r=(-.090, -.210, ANKLE, 0),
            hold=(.330, -.210, 1.100), up=(.30, -.16, .94), rune=(.92, .22, -.26), er=(-.6, -.8, -.3), el=(-.3, .8, -.5), left=(1,), slide=(-.150,), palm=(-.30, -.90, -.05),
            lu=(.10, .40, -.90), lf=(.60, .10, -.70), lt=(1, 0, .3), ru=(.2, -.9, -.3), rf=(.5, -.8, -.1), rt=(0, 0, 1), loose=(0,), floor=(0,), shoulders=(4, 2, 0, 0))
CARRY = dict(hold=(.340, -.200, 1.120), up=(.34, -.14, .93), rune=(.90, .20, -.30))
WALK = Mocap(LEG, 'heavyset-walk', 'proud-walk', mix=.4, frames=28, reach=1.10, lift=1.1, head=4, open=6)
RUN = Mocap(LEG, 'swing-shoulders-walk', frames=20, reach=1.24, lift=1.2, head=5, open=6, calm=.4)      # a giant does not run: long quick strides
LOW = dict(hold=(.385, -.200, 1.150), up=(.52, -.16, .84), rune=(.82, .20, -.47))
STEP = dict(foot_r=(.400, -.200, ANKLE, 0), foot_l=heel(-.060, .200, 34))
CHOP = dict(pelvis=(.170, 0, -.190), hips=(12, 14, 0), chest=(14, 18, 0), head=(0, 8, 0), hold=(.690, -.050, .830), up=(1, .04, -.04), rune=(-.04, 0, -1), er=(-.4, -.9, -.1), el=(-.2, .9, -.3), palm=fist((1, .04, -.04), (.35, -.35, -.85)), shoulders=(14, 12, 0, 0), **STEP)
KNEEL = dict(pelvis=(-.020, 0, -.325), hips=(0, 6, 0), chest=(0, 12, 0), head=(0, 26, 0), foot_l=(.250, .195, ANKLE, 0), foot_r=(-.300, -.210, .150, 44), hold=(.400, -.150, .860), up=(.22, -.10, .97), rune=(.95, .15, -.20), palm=fist((.22, -.10, .97), (.45, -.80, -.15)), shoulders=(8, 8, 0, 0))
FLAT = dict(pelvis=(-.46, 0, -.830), hips=(0, -88, 0), chest=(0, 0, 0), head=(0, -80, 0), foot_l=(.330, .25, .12, -72), foot_r=(.340, -.24, .12, -74), hold=(.30, -.72, .04), up=(1, -.10, 0), rune=(.10, 1, 0), loose=(1,), floor=(1,), left=(0,),
            lu=(.42, .90, -.10), lf=(.86, .45, -.02), lt=(0, 0, 1), ru=(.40, -.90, -.12), rf=(.62, -.78, -.04), rt=(0, 0, 1), shoulders=(0, 0, 0, 0))
HIGH = dict(pelvis=(-.050, 0, -.050), hips=(-14, -4, 0), chest=(-22, -8, 0), head=(4, 2, 0), hold=(.180, -.290, 1.640), up=(-.50, -.46, .74), rune=(.80, .10, .58), er=(-.2, -1, .3), el=(.4, .8, .2), palm=fist((-.50, -.46, .74), (-.10, -.75, .55)), shoulders=(10, -6, 10, 16))
CLIPS = {
    # Sheet w: heavy strides, the sword upright in both hands. Motion captured.
    'Walk': dict(loop=True, source='w', mocap=WALK, drop=.020, swing=.10, keys={1: CARRY, WALK.frames + 1: CARRY}),
    # The way to move at his balance speed (T189)
    'Run': dict(loop=True, source='own', mocap=RUN, drop=.010, swing=.10, grip=.25, keys={1: LOW, RUN.frames + 1: LOW}),
    # Standing: WBC2 holds one frame; ours breathes, slowly for his size.
    'Idle': dict(loop=True, source='stand', keys={1: {}, 37: dict(pelvis=(0, .006, -.028), chest=(-8, 4, 0), head=(0, 3, 0), hold=(.332, -.210, 1.092), up=(.31, -.16, .935), shoulders=(4, 2, 1.5, 1.5)), 73: {}}),
    # Sheet f: heaves the sword up over the right shoulder, steps in and brings it down before him with his whole weight.
    'Attack': dict(loop=False, source='f', hit=22, keys={
        1: {},
        6: dict(pelvis=(-.025, 0, -.045), hips=(-9, -1, 0), chest=(-14, -2, 0), head=(2, 4, 0), hold=(.300, -.260, 1.330), up=(-.05, -.28, .96), rune=(.99, .10, .06), er=(-.4, -1, 0), el=(0, .8, -.3), palm=fist((-.05, -.28, .96), (.30, -.85, .25)), shoulders=(8, -2, 4, 8)),
        12: HIGH, 15: {**HIGH, 'hold': (.150, -.300, 1.660), 'up': (-.58, -.48, .66), 'rune': (.74, .08, .66), 'foot_r': (.060, -.205, .200, -4)},
        18: dict(pelvis=(.080, 0, -.110), hips=(0, 6, 0), chest=(-2, 6, 0), head=(2, 6, 0), hold=(.520, -.170, 1.560), up=(.34, -.26, .90), rune=(.93, .05, -.34), er=(-.3, -1, .1), el=(.1, .9, 0), palm=fist((.34, -.26, .90), (.40, -.70, .30)), shoulders=(12, 4, 6, 8), foot_r=(.390, -.200, .110, 0), foot_l=heel(-.060, .200, 18)),
        22: CHOP, 26: {**CHOP, 'pelvis': (.172, 0, -.200), 'hold': (.684, -.050, .815), 'up': (1, .04, -.06), 'rune': (-.06, 0, -1)},
        31: dict(pelvis=(.110, 0, -.120), hips=(5, 6, 0), chest=(5, 8, 0), head=(0, 6, 0), hold=(.560, -.110, .930), up=(.88, -.06, .46), rune=(.47, .08, -.88), palm=fist((.88, -.06, .46), (.45, -.50, -.60)), shoulders=(10, 8, 0, 0), foot_r=(.400, -.200, ANKLE, 0), foot_l=heel(-.060, .200, 14)),
        36: dict(pelvis=(.030, 0, -.055), hips=(-1, 2, 0), chest=(-3, 4, 0), head=(0, 5, 0), hold=(.400, -.180, 1.070), up=(.52, -.14, .84), rune=(.82, .16, -.50), shoulders=(6, 4, 0, 0), foot_r=(.120, -.205, .170, -3), foot_l=heel(.040, .200, 4)),
        42: {}}),
    # WBC2 has only the burst. Ours for the sheet of deaths: struck, he staggers back and falls full length on his back, the sword beside him.
    'Death': dict(loop=False, source='own', settle=30, limp=True, keys={
        1: {},
        6: dict(pelvis=(-.050, 0, -.070), hips=(-2, 10, 0), chest=(-6, 24, 0), head=(0, 30, 0), hold=(.330, -.200, .960), up=(.50, -.20, .84), rune=(.84, .20, -.45), shoulders=(8, 6, 0, 0)),
        11: dict(pelvis=(-.100, 0, -.150), hips=(-2, 6, 0), chest=(-4, 24, 0), head=(0, 26, 0), hold=(.360, -.300, .900), up=(.66, -.24, .70), rune=(.70, .20, -.62), shoulders=(8, 6, 0, 0)),
        16: dict(pelvis=(-.200, 0, -.250), hips=(-2, -8, 0), chest=(-4, 20, 0), head=(0, 6, 0), hold=(.240, -.420, .860), up=(.84, -.28, .46), rune=(.45, .20, -.87), left=(.4,), lu=(.50, .80, -.20), lf=(.75, .55, -.20), lt=(.2, 0, 1), foot_l=(.110, .205, .150, -8)),
        20: dict(pelvis=(-.320, 0, -.460), hips=(0, -28, 0), chest=(0, 18, 0), head=(0, -12, 0), foot_l=(.220, .220, .180, -22), foot_r=(.050, -.220, ANKLE, 0), hold=(.260, -.600, .560), up=(.96, -.16, .12), rune=(.12, .70, -.70), loose=(1,), left=(0,), lu=(.62, .76, .05), lf=(.85, .50, .10), lt=(0, 0, 1), ru=(.42, -.86, -.20), rf=(.70, -.70, .05)),
        24: dict(pelvis=(-.420, 0, -.700), hips=(0, -55, 0), chest=(0, 14, 0), head=(0, -36, 0), foot_l=(.280, .235, .250, -45), foot_r=(.230, -.230, .170, -38), hold=(.290, -.690, .260), up=(1, -.12, .02), rune=(.12, .95, -.25), loose=(1,), left=(0,), lu=(.60, .78, .05), lf=(.86, .48, .12), lt=(0, 0, 1), ru=(.42, -.90, -.10), rf=(.66, -.74, .06)),
        28: {**FLAT, 'pelvis': (-.450, 0, -.800), 'hips': (0, -80, 0), 'chest': (0, 6, 0), 'head': (0, -64, 0), 'foot_l': (.310, .24, .23, -66), 'foot_r': (.320, -.24, .16, -68), 'hold': (.300, -.715, .10)},
        32: FLAT, 35: {**FLAT, 'head': (0, -76, 0)}, 38: FLAT, 50: FLAT}),
    # Sheet d: he bursts. Struck, he sinks on one knee behind his sword and bows his head; he throws it back, and then nothing is left of him.
    'Burst': dict(loop=False, source='d', burst=28, keys={
        1: {},
        5: dict(pelvis=(-.040, 0, -.060), hips=(-2, 8, 0), chest=(-6, 20, 0), head=(0, 28, 0), hold=(.350, -.190, .990), up=(.50, -.24, .83), rune=(.84, .20, -.45), shoulders=(8, 6, 0, 0)),
        10: dict(pelvis=(-.050, 0, -.160), hips=(0, 6, 0), chest=(-2, 14, 0), head=(0, 20, 0), hold=(.390, -.170, .950), up=(.36, -.16, .92), rune=(.90, .18, -.34), shoulders=(8, 7, 0, 0), foot_l=(.170, .200, .130, -4), foot_r=(-.170, -.210, .120, 12)),
        16: KNEEL, 21: {**KNEEL, 'head': (0, 30, 0), 'pelvis': (-.020, 0, -.330)}, 26: {**KNEEL, 'hips': (0, 0, 0), 'chest': (0, -8, 0), 'head': (0, -22, 0), 'hold': (.390, -.150, .960), 'shoulders': (-6, -6, 6, 6)}, 28: {**KNEEL, 'hips': (0, 0, 0), 'chest': (0, -10, 0), 'head': (0, -26, 0), 'hold': (.390, -.150, .980), 'shoulders': (-8, -8, 8, 8)}, 58: {**KNEEL}}),
}
