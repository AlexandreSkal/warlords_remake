"""Key poses of the Squire after the WBC2 unit AHMX (T607), read by ../../kit/make_clips.py; the words of a key are explained there.
The bow is in his left hand: er belongs to that arm, el, lu, lf and lt to the right one, which draws."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
from captured import Mocap

FOOT_OUT, ANKLE, LEG = 7, .100, .755                             # LEG: hip to ankle, straight
BALL, DROP = .120, .070                                          # from the ankle to the ball of the foot: ahead, down
DROPS = 11                                                       # Death: from this frame the bow is out of his hand
BOTH = {'Attack': (19, 24)}                                      # frames in which the right hand is on the string


def heel(forward, left, pitch):
    """Ankle of a planted foot whose heel lifts: the ball of the foot stays where it is."""
    a = math.radians(pitch); return forward + BALL - (BALL * math.cos(a) - DROP * math.sin(a)), left, ANKLE - DROP + BALL * math.sin(a) + DROP * math.cos(a), pitch


# Stand: the bow level beside him in the left hand, the string up, the right arm hangs
REST = dict(pelvis=(0, 0, -.014), hips=(4, 0, 0), chest=(6, 3, 0), head=(0, 2, 0), foot_l=(.050, .145, ANKLE, 0), foot_r=(-.080, -.150, ANKLE, 0),
            hold=(.110, .345, .800), up=(.95, .10, .28), rune=(.27, .02, -.96), er=(-.8, .6, -.2), el=(-.3, -.9, -.4), left=(0,), slide=(.070,), palm=(0, 1, 0),
            lu=(-.05, -.34, -.94), lf=(.34, -.12, -.93), lt=(1, .1, .3), ru=(.2, .9, -.3), rf=(.5, .8, -.1), rt=(0, 0, 1), loose=(0,), floor=(0,), shoulders=(0, 0, 0, 0), draw=(.165,), tip=(.3, .2, .93))
WALK = Mocap(LEG, 'proud-walk', 'swing-shoulders-walk', mix=.3, frames=26, reach=1.06, lift=1.15, head=2, open=8)
RUN = Mocap(LEG, 'long-run', frames=18, reach=.64, roll=1.21, bob=.7, start=3, head=5, open=8, upright=4, calm=.75)
CARRY = dict(hold=(.130, .345, .815), up=(.93, .10, .34), rune=(.33, .02, -.94))
RACE = dict(hold=(.180, .350, .870), up=(.86, .10, .50), rune=(.49, .02, -.87))
# He turns his left side to the enemy
SIDE = dict(foot_l=(.150, .110, ANKLE, 0), foot_r=(-.170, -.150, ANKLE, 0))
AIM = dict(pelvis=(-.010, 0, -.045), hips=(-34, 0, 0), chest=(-36, -2, 0), head=(-6, 3, 0), hold=(.585, .040, 1.290), up=(0, -.10, 1), rune=(1, 0, 0), er=(-.1, .7, -.7), el=(-.5, -.8, .25), left=(1,), nock=(1,), arrow=(1,), draw=(.430,), shoulders=(4, -12, 2, 2), **SIDE)
FACE = dict(pelvis=(.32, 0, -.790), hips=(4, 90, 0), chest=(2, 3, 0), head=(24, 78, 0), foot_l=(-.520, .16, .10, 134), foot_r=(-.515, -.15, .10, 134), hold=(.700, .620, .05), up=(.55, .83, 0), rune=(.83, -.55, 0), loose=(1,), floor=(1,), left=(0,),
            lu=(.62, -.75, -.20), lf=(.90, .30, -.05), lt=(0, 1, .1), ru=(.60, .76, -.20), rf=(.88, .40, -.04), rt=(0, -1, .1), shoulders=(0, 0, 10, 10))
CLIPS = {
    # Sheet w: easy steps, the bow level at his side. Motion captured.
    'Walk': dict(loop=True, source='w', mocap=WALK, drop=.020, swing=.25, keys={1: CARRY, WALK.frames + 1: CARRY}),
    # The way to move at his balance speed (T189); he is the fastest man on foot
    'Run': dict(loop=True, source='own', mocap=RUN, drop=.012, swing=.25, grip=.25, keys={1: RACE, RUN.frames + 1: RACE}),
    # Standing: WBC2 holds one frame; ours breathes.
    'Idle': dict(loop=True, source='stand', keys={1: {}, 29: dict(pelvis=(0, .006, -.020), chest=(6, 5, 0), head=(0, 1, 0), hold=(.112, .350, .794), lu=(-.04, .02 - .38, -.93), shoulders=(0, 0, 1.5, 1.5)), 57: {}}),
    # Sheet f: the right hand goes back to the quiver, brings an arrow, draws to the cheek and lets go.
    'Attack': dict(loop=False, source='f', release=25, keys={
        1: {},
        7: dict(pelvis=(0, 0, -.025), hips=(-6, 0, 0), chest=(-6, 1, 0), head=(-2, 2, 0), foot_l=(.090, .130, .135, -5), foot_r=(-.110, -.150, ANKLE, 0), hold=(.260, .320, .890), up=(.62, -.02, .78), rune=(.78, .05, -.62), lu=(.20, -.86, .46), lf=(.02, -.10, .99), lt=(.5, .8, .2), shoulders=(0, 0, 0, 6)),
        11: dict(pelvis=(0, 0, -.035), hips=(-14, 0, 0), chest=(-10, 0, 0), head=(-4, 2, 0), hold=(.400, .200, 1.030), up=(-.10, -.20, .97), rune=(.99, .05, -.10), lu=(.06, -.62, .78), lf=(-.62, .42, .66), lt=(-.5, .5, -.6), shoulders=(0, -4, 0, 14), **SIDE),
        12: dict(pelvis=(0, 0, -.036), hips=(-16, 0, 0), chest=(-12, 0, 0), head=(-4, 2, 0), hold=(.420, .185, 1.050), up=(-.09, -.18, .98), rune=(.99, .05, -.08), lu=(.08, -.62, .78), lf=(-.58, .40, .70), lt=(-.5, .5, -.6), arrow=(1,), tip=(-.2, -.35, -.9), shoulders=(0, -4, 0, 14), **SIDE),
        15: dict(pelvis=(0, 0, -.040), hips=(-22, 0, 0), chest=(-18, 0, 0), head=(-5, 3, 0), hold=(.480, .130, 1.140), up=(-.04, -.14, .99), rune=(1, .02, -.04), lu=(.42, -.80, .30), lf=(.62, .40, .62), lt=(-.3, .8, .4), left=(.35,), arrow=(1,), tip=(.55, .25, .60), el=(-.2, -.9, .2), shoulders=(2, -4, 0, 8), **SIDE),
        18: {**AIM, 'hips': (-28, 0, 0), 'chest': (-26, 0, 0), 'hold': (.540, .080, 1.230), 'draw': (.175,), 'el': (-.2, -.9, .1), 'shoulders': (3, 2, 0, 0)},
        22: AIM, 24: {**AIM, 'draw': (.433,)},
        25: {**AIM, 'nock': (0,), 'arrow': (0,), 'draw': (.433,), 'hold': (.590, .040, 1.292)},
        27: {**AIM, 'nock': (0,), 'arrow': (0,), 'draw': (.433,), 'hold': (.592, .040, 1.280), 'up': (.10, -.10, .99), 'rune': (.99, 0, -.10)},
        31: {**AIM, 'nock': (0,), 'arrow': (0,), 'draw': (.433,), 'hold': (.560, .060, 1.230), 'up': (.04, -.14, .99), 'left': (.7,), 'lu': (.05, -.70, -.70), 'lf': (.55, .10, .50), 'lt': (-.3, .8, .4)},
        36: dict(pelvis=(0, 0, -.028), hips=(-12, 0, 0), chest=(-10, 1, 0), head=(-2, 2, 0), foot_l=(.110, .125, .130, -4), foot_r=(-.140, -.150, ANKLE, 0), hold=(.300, .290, .930), up=(.55, 0, .83), rune=(.83, .05, -.55), lu=(.02, -.46, -.88), lf=(.55, -.02, -.60), lt=(.6, .5, .5)),
        42: {}}),
    # Sheet a: now and then he plants the bow before him and looks along it, the right hand up to shade his eyes.
    'IdleScout': dict(loop=False, source='a', keys={
        1: {},
        10: dict(hips=(8, 0, 0), chest=(8, 2, 0), head=(6, 1, 0), hold=(.300, .300, .970), up=(-.02, -.06, 1), rune=(.98, .10, -.02), lu=(.36, -.52, -.62), lf=(.60, .22, .72), lt=(-.6, .7, .2)),
        18: dict(hips=(8, 0, 0), chest=(12, 1, 0), head=(14, -2, 0), hold=(.300, .300, .970), up=(-.06, -.08, 1), rune=(.98, .10, -.06), lu=(.52, -.70, .50), lf=(.02, .72, .70), lt=(-.75, -.2, -.3), shoulders=(0, 4, 0, 8)),
        30: dict(hips=(6, 0, 0), chest=(6, 1, 0), head=(-4, -2, 0), hold=(.300, .300, .970), up=(-.06, -.08, 1), rune=(.98, .10, -.06), lu=(.52, -.70, .50), lf=(.02, .72, .70), lt=(-.75, -.2, -.3), shoulders=(0, 4, 0, 8)),
        42: dict(hips=(2, 0, 0), chest=(-4, 1, 0), head=(-26, -1, 0), hold=(.300, .300, .970), up=(-.06, -.08, 1), rune=(.98, .10, -.06), lu=(.52, -.70, .50), lf=(.02, .72, .70), lt=(-.75, -.2, -.3), shoulders=(0, 4, 0, 8)),
        52: dict(hips=(4, 0, 0), chest=(2, 2, 0), head=(-8, 1, 0), hold=(.290, .300, .960), up=(-.04, -.08, 1), rune=(.98, .10, -.04), lu=(.36, -.52, -.62), lf=(.60, .22, .60), lt=(-.6, .7, .2)),
        64: {}}),
    # Sheet d: struck, he straightens and turns, drops to his knees and falls on his face, the bow beside him.
    'Death': dict(loop=False, source='d', settle=27, keys={
        1: {},
        5: dict(pelvis=(-.030, 0, -.030), hips=(-4, -6, 0), chest=(-8, -14, 0), head=(-4, -18, 0), hold=(.220, .430, .960), up=(.70, .10, .70), rune=(.70, .15, -.70), lu=(.40, -.80, -.30), lf=(.62, -.50, .50), lt=(0, .4, 1), shoulders=(0, 0, 6, 6)),
        10: dict(pelvis=(.060, 0, -.180), hips=(4, 4, 0), chest=(4, 14, 0), head=(4, 16, 0), foot_l=heel(.050, .145, 22), foot_r=heel(-.080, -.150, 34), hold=(.330, .430, .760), up=(.75, .30, .58), rune=(.60, .10, -.79), lu=(.46, -.70, -.50), lf=(.80, -.20, -.10), lt=(0, .4, 1)),
        15: dict(pelvis=(.110, 0, -.400), hips=(4, 8, 0), chest=(4, 16, 0), head=(4, 20, 0), foot_l=(-.200, .150, .15, 104), foot_r=(-.240, -.150, .15, 104), hold=(.470, .480, .520), up=(.80, .10, .58), rune=(.58, 0, -.80), loose=(1,), lu=(.30, -.72, -.60), lf=(.60, -.40, -.60), lt=(.4, .4, .4), ru=(.42, .70, -.60), rf=(.78, .40, -.45)),
        20: dict(pelvis=(.190, 0, -.480), hips=(4, 28, 0), chest=(3, 10, 0), head=(8, 30, 0), foot_l=(-.240, .155, .13, 120), foot_r=(-.260, -.150, .13, 120), hold=(.640, .620, .240), up=(.90, .36, .22), rune=(.36, -.93, 0), loose=(1,), lu=(.60, -.60, -.55), lf=(.84, -.10, -.50), lt=(.1, .7, .5), ru=(.62, .60, -.50), rf=(.86, .20, -.45)),
        25: dict(pelvis=(.290, 0, -.680), hips=(4, 68, 0), chest=(2, 6, 0), head=(16, 60, 0), foot_l=(-.415, .16, .12, 130), foot_r=(-.420, -.15, .12, 130), hold=(.690, .610, .08), up=(.55, .83, .06), rune=(.83, -.55, 0), loose=(1,), floor=(1,), lu=(.66, -.72, -.20), lf=(.90, .10, -.35), lt=(0, .9, .3), ru=(.64, .74, -.20), rf=(.88, .30, -.35), rt=(0, -.6, .6), shoulders=(0, 0, 8, 8)),
        29: FACE, 32: {**FACE, 'head': (24, 74, 0)}, 35: FACE, 48: FACE}),
}
