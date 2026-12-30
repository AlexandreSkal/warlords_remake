"""Key poses of the Hero of the Humans after the WBC2 unit AHHX (T607), read by ../../kit/make_clips.py; the words of a key are explained there.
The sword is in his right hand, the standard of the lion in his left one (hold2, up2, rune2: where the lion looks)."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
from captured import Mocap

FOOT_OUT, ANKLE, LEG = 7, .100, .800                             # LEG: hip to ankle, straight
BALL, DROP = .125, .070                                          # from the ankle to the ball of the foot: ahead, down
DROPS = 13                                                       # Death: from this frame the sword is out of his hand


def heel(forward, left, pitch):
    """Ankle of a planted foot whose heel lifts: the ball of the foot stays where it is."""
    a = math.radians(pitch); return forward + BALL - (BALL * math.cos(a) - DROP * math.sin(a)), left, ANKLE - DROP + BALL * math.sin(a) + DROP * math.cos(a), pitch


# Stand: the foot of the standard on the ground beside him, the sword low before him
REST = dict(pelvis=(0, 0, -.016), hips=(6, 0, 0), chest=(4, 1, 0), head=(0, 2, 0), foot_l=(.080, .150, ANKLE, 0), foot_r=(-.080, -.155, ANKLE, 0),
            hold=(.260, -.330, .930), up=(.62, .10, .78), rune=(.78, .02, -.62), er=(-.8, -.6, -.2), loose=(0,),
            hold2=(.270, .400, 1.060), up2=(-.03, .04, 1), rune2=(1, .10, .03), el=(-.6, .8, -.3), loose2=(0,), floor=(0,), left=(0,), slide=(0,), palm=(0, 1, 0),
            lu=(.05, .40, -.92), lf=(.40, .10, -.90), lt=(1, 0, .3), ru=(.2, -.9, -.3), rf=(.5, -.8, -.1), rt=(0, 0, 1), shoulders=(0, 0, 2, 0))
WALK = Mocap(LEG, 'proud-walk', 'swing-shoulders-walk', mix=.3, frames=26, reach=1.06, lift=1.15, head=2, open=8)
RUN = Mocap(LEG, 'long-run', frames=20, reach=.66, roll=1.115, bob=.7, start=3, head=5, open=8, upright=5, calm=.6)
# Marching: the standard leans back over his left shoulder, the banner behind him
OVER = dict(hold=(.250, -.330, .960), up=(.70, .08, .70), rune=(.70, .02, -.70), hold2=(.300, .350, 1.130), up2=(-.42, .20, .88), rune2=(.88, .16, .42), el=(-.5, .9, -.4))
RACE = {**OVER, 'hold': (.270, -.350, 1.000), 'up': (.80, .06, .60), 'rune': (.60, .02, -.80), 'hold2': (.340, .400, 1.130), 'up2': (-.38, .22, .90), 'rune2': (.90, .16, .36)}
STEP = dict(foot_r=(.330, -.150, ANKLE, 0), foot_l=heel(.010, .150, 26))
CUT = dict(pelvis=(.120, 0, -.110), hips=(18, 5, 0), chest=(20, 8, 0), head=(0, 4, 0), hold=(.690, -.090, 1.060), up=(1, .10, .02), rune=(.03, .40, -.92), er=(-.4, -.9, -.2), hold2=(.340, .600, 1.130), up2=(-.06, .12, 1), rune2=(1, .06, .06), shoulders=(6, 14, 4, 0), **STEP)
WAVE = dict(pelvis=(0, 0, -.360), hips=(4, 2, 0), chest=(4, 4, 0), head=(0, 2, 0), foot_l=(-.300, .150, .150, 46), foot_r=(.270, -.155, ANKLE, 0), hold=(.330, -.390, .800), up=(.25, .22, .94), rune=(.95, .02, -.25), er=(-.7, -.7, 0), hold2=(.430, .560, .930), up2=(.05, .06, 1), rune2=(1, .05, -.05), el=(-.4, .9, -.2), shoulders=(4, 4, 4, 0))
FACE = dict(pelvis=(.34, 0, -.830), hips=(4, 90, 0), chest=(2, 3, 0), head=(24, 78, 0), foot_l=(-.540, .18, .10, 134), foot_r=(-.535, -.17, .10, 134), hold=(.30, -.640, .05), up=(.95, -.30, 0), rune=(.30, .95, 0), loose=(1,), floor=(1,), hold2=(.660, .680, .0), up2=(.99, .10, 0), rune2=(0, 0, 1), loose2=(1,),
            lu=(.62, .76, -.20), lf=(.90, -.20, -.05), lt=(0, -1, .1), ru=(.60, -.76, -.20), rf=(.88, .30, -.04), rt=(0, 1, .1), shoulders=(0, 0, 10, 10))
CLIPS = {
    # Sheet w: marches with the standard over his shoulder and the sword before him. Motion captured.
    'Walk': dict(loop=True, source='w', mocap=WALK, drop=.020, swing=.25, swing2=.08, keys={1: OVER, WALK.frames + 1: OVER}),
    # The way to move at his balance speed (T189)
    'Run': dict(loop=True, source='own', mocap=RUN, drop=.010, swing=.25, swing2=.08, grip=.25, keys={1: RACE, RUN.frames + 1: RACE}),
    # Standing: WBC2 holds one frame; ours breathes.
    'Idle': dict(loop=True, source='stand', keys={1: {}, 33: dict(pelvis=(0, .006, -.022), chest=(4, 3, 0), head=(0, 1, 0), hold=(.262, -.332, .922), up=(.63, .10, .77), shoulders=(0, 0, 3.5, 1.5)), 65: {}}),
    # Sheet f: lifts the sword back over the shoulder, steps in and cuts across before him; the standard stays up in the other hand.
    'Attack': dict(loop=False, source='f', hit=15, keys={
        1: {},
        5: dict(pelvis=(-.020, 0, -.030), hips=(-8, 0, 0), chest=(-14, -1, 0), head=(0, 2, 0), hold=(.200, -.420, 1.280), up=(.10, -.20, .97), rune=(.97, .10, -.08), er=(-.4, -1, 0), hold2=(.260, .420, 1.120), up2=(-.08, .08, 1), shoulders=(4, -6, 4, 6)),
        9: dict(pelvis=(-.030, 0, -.045), hips=(-16, -2, 0), chest=(-24, -4, 0), head=(2, 2, 0), hold=(.100, -.420, 1.500), up=(-.52, -.50, .70), rune=(.80, -.20, .50), er=(-.2, -1, .2), hold2=(.280, .400, 1.150), up2=(-.12, .10, 1), foot_r=(.060, -.155, .170, -4), shoulders=(8, -10, 4, 12)),
        12: dict(pelvis=(.060, 0, -.080), hips=(2, 2, 0), chest=(2, 2, 0), head=(0, 4, 0), hold=(.420, -.260, 1.400), up=(.42, -.42, .80), rune=(.85, .30, -.42), er=(-.2, -1, 0), hold2=(.300, .540, 1.130), up2=(-.08, .12, .99), shoulders=(6, 4, 4, 6), foot_r=(.320, -.150, .110, 0), foot_l=heel(.040, .150, 14)),
        15: CUT, 18: dict(CUT, hold=(.600, .060, .940), up=(.80, .58, -.12), rune=(.20, .10, -.97), hips=(22, 5, 0), chest=(26, 8, 0)),
        24: dict(pelvis=(.070, 0, -.070), hips=(14, 3, 0), chest=(14, 5, 0), head=(0, 3, 0), hold=(.440, -.120, .950), up=(.74, .40, .54), rune=(.55, .10, -.83), hold2=(.330, .570, 1.110), up2=(-.10, .10, 1), foot_r=(.330, -.150, ANKLE, 0), foot_l=heel(.010, .150, 10), shoulders=(4, 6, 3, 0)),
        29: dict(pelvis=(.020, 0, -.035), hips=(8, 1, 0), chest=(7, 2, 0), head=(0, 2, 0), hold=(.320, -.280, .950), up=(.66, .18, .73), rune=(.73, .04, -.66), hold2=(.250, .420, 1.080), foot_r=(.090, -.152, .160, -3), foot_l=heel(.070, .150, 3)),
        34: {}}),
    # Sheet a: now and then he lifts the standard high and shows the lion to both sides.
    'IdleStandard': dict(loop=False, source='a', keys={
        1: {},
        10: dict(chest=(0, 0, 0), hips=(2, 0, 0), head=(6, -2, 0), hold2=(.360, .330, 1.330), up2=(.05, .02, 1), rune2=(1, .05, -.05), el=(-.3, .9, -.4), shoulders=(0, 0, 10, 0)),
        20: dict(chest=(-6, -2, 0), hips=(-2, 0, 0), head=(14, -4, 0), hold2=(.360, .360, 1.480), up2=(-.02, .22, .98), rune2=(1, .10, .02), el=(-.2, .9, -.5), shoulders=(0, 0, 16, 0)),
        32: dict(chest=(4, -2, 0), hips=(2, 0, 0), head=(-8, -4, 0), hold2=(.380, .240, 1.480), up2=(.02, -.18, .98), rune2=(1, -.05, -.03), el=(-.2, .9, -.5), shoulders=(2, 0, 16, 0)),
        44: dict(chest=(-4, -2, 0), hips=(0, 0, 0), head=(8, -4, 0), hold2=(.360, .350, 1.470), up2=(-.02, .18, .98), rune2=(1, .10, .02), el=(-.2, .9, -.5), shoulders=(0, 0, 16, 0)),
        56: dict(hold2=(.330, .370, 1.200), up2=(0, .06, 1), head=(4, 0, 0), shoulders=(0, 0, 6, 0)),
        66: {}}),
    # Sheet c: on one knee he sways the standard from side to side before the mine he converts. Plays over and over.
    'Convert': dict(loop=False, source='c', keys={
        1: {},
        8: dict(pelvis=(0, 0, -.170), hips=(5, 3, 0), chest=(4, 3, 0), head=(0, 3, 0), foot_l=(-.150, .150, .120, 22), foot_r=(.190, -.155, .130, -4), hold=(.310, -.370, .860), up=(.40, .18, .90), rune=(.90, .02, -.40), hold2=(.370, .470, 1.020), shoulders=(2, 2, 3, 0)),
        15: WAVE, 24: {**WAVE, 'up2': (.02, .34, .94), 'rune2': (1, .10, .02), 'hold2': (.420, .640, .950), 'chest': (10, 3, -3), 'head': (6, -2, 0)},
        36: {**WAVE, 'up2': (.08, -.06, .99), 'rune2': (1, -.05, -.12), 'hold2': (.450, .560, .950), 'chest': (0, 5, 3), 'head': (-4, -2, 0)},
        48: {**WAVE, 'up2': (.02, .34, .94), 'rune2': (1, .10, .02), 'hold2': (.420, .640, .950), 'chest': (10, 3, -3), 'head': (6, -2, 0)},
        60: {**WAVE, 'up2': (.08, -.06, .99), 'rune2': (1, -.05, -.12), 'hold2': (.450, .560, .950), 'chest': (0, 5, 3), 'head': (-4, -2, 0)},
        70: WAVE,
        78: dict(pelvis=(0, 0, -.160), hips=(5, 3, 0), chest=(4, 3, 0), head=(0, 3, 0), foot_l=(-.150, .150, .120, 20), foot_r=(.190, -.155, ANKLE, 0), hold=(.310, -.370, .860), up=(.42, .18, .89), rune=(.89, .02, -.42), hold2=(.370, .470, 1.020), shoulders=(2, 2, 3, 0)),
        86: {}}),
    # Sheet d: struck, he drops the sword, sinks to his knees holding on to the standard and falls on his face; the standard falls ahead of him.
    'Death': dict(loop=False, source='d', settle=31, keys={
        1: {},
        6: dict(pelvis=(-.040, 0, -.050), hips=(2, 8, 0), chest=(-4, 18, 0), head=(0, 24, 0), hold=(.260, -.340, .900), up=(.78, -.10, .60), rune=(.60, .10, -.78), hold2=(.340, .450, 1.040), up2=(.05, .06, 1), shoulders=(4, 4, 2, 0)),
        12: dict(pelvis=(.040, 0, -.200), hips=(4, 8, 0), chest=(2, 20, 0), head=(4, 26, 0), foot_l=heel(.060, .150, 24), foot_r=heel(-.080, -.155, 36), hold=(.300, -.380, .720), up=(.90, -.16, .38), rune=(.38, .10, -.90), hold2=(.440, .500, 1.000), up2=(.12, .10, 1), rune2=(1, .10, -.10), shoulders=(4, 4, 4, 0)),
        17: dict(pelvis=(.100, 0, -.430), hips=(4, 10, 0), chest=(4, 20, 0), head=(4, 26, 0), foot_l=(-.220, .155, .15, 104), foot_r=(-.260, -.155, .15, 104), hold=(.330, -.560, .280), up=(.96, -.24, .10), rune=(.24, .96, 0), loose=(1,), ru=(.38, -.62, -.70), rf=(.70, .05, -.60), rt=(.1, .9, .3), hold2=(.540, .500, .860), up2=(.30, .10, .95), rune2=(.97, .10, -.24)),
        23: dict(pelvis=(.190, 0, -.520), hips=(4, 32, 0), chest=(3, 12, 0), head=(8, 30, 0), foot_l=(-.260, .160, .13, 120), foot_r=(-.280, -.155, .13, 120), hold=(.300, -.640, .06), up=(.95, -.30, 0), rune=(.30, .95, 0), loose=(1,), floor=(1,), hold2=(.700, .700, .480), up2=(.86, .16, .48), rune2=(.60, .02, -.80), loose2=(.5,), lu=(.62, .60, -.50), lf=(.88, .05, -.46), lt=(0, -.9, .4), ru=(.60, -.62, -.50), rf=(.88, .05, -.46), rt=(0, .9, .4)),
        29: dict(pelvis=(.300, 0, -.720), hips=(4, 70, 0), chest=(2, 6, 0), head=(18, 60, 0), foot_l=(-.450, .17, .12, 130), foot_r=(-.455, -.16, .12, 130), hold=(.30, -.640, .05), up=(.95, -.30, 0), rune=(.30, .95, 0), loose=(1,), floor=(1,), hold2=(.650, .670, .10), up2=(.99, .10, .06), rune2=(-.06, 0, 1), loose2=(1,), lu=(.64, .72, -.24), lf=(.91, -.12, -.35), lt=(0, -.95, .3), ru=(.62, -.74, -.24), rf=(.90, .24, -.35), rt=(0, .95, .3), shoulders=(0, 0, 8, 8)),
        33: FACE, 36: {**FACE, 'head': (24, 74, 0)}, 39: FACE, 52: FACE}),
}
