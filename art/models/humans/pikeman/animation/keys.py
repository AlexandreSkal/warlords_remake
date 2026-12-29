"""Key poses of the Pikeman after the WBC2 unit AHIX (T607), read by ../../kit/make_clips.py; the words of a key are explained there."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
from captured import Mocap

FOOT_OUT, ANKLE, LEG = 7, .100, .775                             # LEG: hip to ankle, straight
BALL, DROP = .120, .070                                          # from the ankle to the ball of the foot: ahead, down
DROPS = 16                                                       # Death: from this frame the pike is out of his hands
BOTH = {'Walk': (1, 27), 'Run': (1, 21), 'Idle': (1, 65), 'Attack': (1, 36), 'Death': (1, 10)}


def heel(forward, left, pitch):
    """Ankle of a planted foot whose heel lifts: the ball of the foot stays where it is."""
    a = math.radians(pitch); return forward + BALL - (BALL * math.cos(a) - DROP * math.sin(a)), left, ANKLE - DROP + BALL * math.sin(a) + DROP * math.cos(a), pitch


# Stand: the pike level at his hip in both hands, the blade ahead of him
REST = dict(pelvis=(0, 0, -.018), hips=(-8, 0, 0), chest=(-10, 4, 0), head=(0, 2, 0), foot_l=(.075, .140, ANKLE, 0), foot_r=(-.115, -.150, ANKLE, 0),
            hold=(-.075, -.275, .915), up=(1, .13, .10), rune=(.12, .12, -1), er=(-.9, -.5, .1), el=(.1, .8, -.7), left=(1,), slide=(.365,), palm=(-.10, -.45, .88),
            lu=(.06, .43, -.90), lf=(.62, .04, -.78), lt=(1, 0, .3), ru=(.2, -.9, -.3), rf=(.5, -.8, -.1), rt=(0, 0, 1), loose=(0,), floor=(0,), shoulders=(6, 0, 0, 0))
# Marching: the pike slants up before his chest
UP = dict(hold=(.200, -.235, .960), up=(.40, .20, .90), rune=(.90, .15, -.40), er=(-.7, -.7, -.2), el=(-.1, .8, -.6), slide=(.27,), palm=(-.80, -.30, .40), shoulders=(4, 2, 0, 0))
LOW = {**UP, 'hold': (.190, -.245, .960), 'up': (.62, .20, .76), 'rune': (.76, .12, -.62), 'slide': (.20,)}
WALK = Mocap(LEG, 'proud-walk', 'swing-shoulders-walk', mix=.3, frames=26, reach=1.06, lift=1.15, head=2, open=6)
RUN = Mocap(LEG, 'long-run', frames=20, reach=.62, roll=1.13, bob=.7, start=3, head=5, open=6, upright=6, calm=.4)
STEP = dict(foot_r=(.430, -.150, ANKLE, 0), foot_l=heel(.075, .140, 42))
THRUST = dict(pelvis=(.240, 0, -.175), hips=(10, 7, 0), chest=(12, 9, 0), head=(0, 5, 0), hold=(.500, -.235, .850), up=(1, .08, .10), rune=(.30, .10, -.95), er=(-.9, -.6, .1), slide=(.130,), shoulders=(22, 18, 0, 0), **STEP)
FLAT = dict(pelvis=(-.46, 0, -.790), hips=(0, -88, 0), chest=(0, 0, 0), head=(0, -84, 0), foot_l=(.285, .20, .11, -72), foot_r=(.295, -.19, .11, -74), hold=(.16, -.56, .04), up=(1, .10, 0), rune=(0, 0, -1), loose=(1,), floor=(1,), left=(0,),
            lu=(.42, .90, -.10), lf=(.86, .45, -.02), lt=(0, 0, 1), ru=(.40, -.90, -.12), rf=(.62, -.78, -.04), rt=(0, 0, 1), shoulders=(0, 0, 0, 0))
CLIPS = {
    # Sheet w: marches with the pike slanting up in both hands. Motion captured.
    'Walk': dict(loop=True, source='w', mocap=WALK, drop=.020, swing=.12, keys={1: UP, WALK.frames + 1: UP}),
    # The second way to move, at his balance speed (T189)
    'Run': dict(loop=True, source='own', mocap=RUN, swing=.12, grip=.25, keys={1: LOW, RUN.frames + 1: LOW}),
    # Standing: WBC2 holds one frame; ours breathes.
    'Idle': dict(loop=True, source='stand', keys={1: {}, 33: dict(pelvis=(0, .006, -.025), chest=(-10, 6, 0), head=(0, 1, 0), hold=(-.075, -.275, .908), up=(1, .13, .112), shoulders=(6, 0, 1.5, 1.5)), 65: {}}),
    # Sheet f: lifts the pike level to his shoulder, then a long step with the right foot and drives it home from the hip; the shaft runs through the left hand.
    'Attack': dict(loop=False, source='f', hit=18, keys={
        1: {},
        5: dict(pelvis=(-.020, 0, -.030), hips=(-14, 2, 0), chest=(-20, 2, 0), head=(0, 3, 0), hold=(-.160, -.300, 1.030), up=(1, .11, .10), rune=(.10, .22, -.97), er=(-.8, -.8, .2), slide=(.36,), shoulders=(10, -8, 0, 4)),
        10: dict(pelvis=(-.045, 0, -.060), hips=(-20, 0, 0), chest=(-28, -2, 0), head=(0, 4, 0), hold=(-.250, -.290, 1.180), up=(1, .12, .01), rune=(.12, .40, -.90), er=(-.8, -1, .5), slide=(.42,), palm=(-.35, -.30, .88), shoulders=(14, -12, 0, 14)),
        13: dict(pelvis=(.010, 0, -.085), hips=(-14, 4, 0), chest=(-18, 4, 0), head=(0, 5, 0), foot_r=(.050, -.150, .190, -4), hold=(-.160, -.290, 1.150), up=(1, .10, -.01), rune=(.12, .38, -.92), er=(-.8, -1, .5), slide=(.38,), palm=(-.35, -.30, .88), shoulders=(12, -6, 0, 12)),
        16: dict(pelvis=(.160, 0, -.150), hips=(3, 6, 0), chest=(4, 7, 0), head=(0, 5, 0), foot_r=(.430, -.150, ANKLE, 0), foot_l=heel(.075, .140, 24), hold=(.270, -.255, .950), up=(1, .09, .05), rune=(.22, .20, -.95), er=(-.9, -.7, .2), slide=(.22,), shoulders=(18, 12, 0, 4)),
        18: THRUST, 21: {**THRUST, 'pelvis': (.244, 0, -.180), 'hold': (.497, -.235, .845)},
        26: dict(pelvis=(.150, 0, -.120), hips=(2, 5, 0), chest=(2, 7, 0), head=(0, 4, 0), foot_r=(.430, -.150, ANKLE, 0), foot_l=heel(.075, .140, 20), hold=(.230, -.255, .870), up=(1, .10, .09), rune=(.20, .12, -.97), er=(-.9, -.6, .1), slide=(.26,), shoulders=(14, 10, 0, 0)),
        31: dict(pelvis=(.030, 0, -.055), hips=(-5, 3, 0), chest=(-6, 6, 0), head=(0, 3, 0), foot_r=(.110, -.150, .165, -3), foot_l=heel(.075, .140, 4), hold=(-.010, -.265, .950), up=(1, .12, .07), slide=(.36,)),
        36: {}}),
    # Sheet a twirls the pike before him; ours sets its foot on the ground, stands at ease and looks to both sides.
    'IdleGuard': dict(loop=False, source='a', keys={
        1: {},
        10: dict(hips=(-4, 0, 0), chest=(-5, 2, 0), head=(0, 1, 0), hold=(.120, -.290, .985), up=(.62, .02, .78), rune=(.75, .20, -.60), er=(-.8, -.6, 0), slide=(.24,), palm=(-.70, -.45, .40)),
        20: dict(hips=(-2, 0, 0), chest=(-2, 0, 0), head=(4, 0, 0), hold=(.230, -.310, .935), up=(.03, -.02, 1), rune=(.92, .38, 0), er=(-.7, -.7, -.3), left=(0,), floor=(1,), lu=(.10, .36, -.93), lf=(.45, .10, -.88), shoulders=(0, 0, 0, 0)),
        32: dict(hips=(0, 0, 0), chest=(4, 0, 0), head=(38, 2, 0), hold=(.230, -.310, .935), up=(.03, -.02, 1), rune=(.92, .38, 0), er=(-.7, -.7, -.3), left=(0,), floor=(1,), lu=(.10, .36, -.93), lf=(.45, .10, -.88), shoulders=(0, 0, 0, 0)),
        44: dict(hips=(0, 0, 0), chest=(4, 0, 0), head=(34, 3, 0), hold=(.230, -.310, .935), up=(.03, -.02, 1), rune=(.92, .38, 0), er=(-.7, -.7, -.3), left=(0,), floor=(1,), lu=(.10, .36, -.93), lf=(.45, .10, -.88), shoulders=(0, 0, 0, 0)),
        58: dict(hips=(-4, 0, 0), chest=(-6, 0, 0), head=(-36, 2, 0), hold=(.230, -.310, .935), up=(.03, -.02, 1), rune=(.92, .38, 0), er=(-.7, -.7, -.3), left=(0,), floor=(1,), lu=(.10, .36, -.93), lf=(.45, .10, -.88), shoulders=(0, 0, 0, 0)),
        70: dict(hips=(-3, 0, 0), chest=(-5, 0, 0), head=(-12, 1, 0), hold=(.230, -.310, .935), up=(.03, -.02, 1), rune=(.92, .38, 0), er=(-.7, -.7, -.3), left=(0,), floor=(1,), lu=(.10, .36, -.93), lf=(.45, .10, -.88), shoulders=(0, 0, 0, 0)),
        80: dict(hips=(-5, 0, 0), chest=(-7, 3, 0), head=(0, 2, 0), hold=(.120, -.290, .985), up=(.62, .02, .78), rune=(.75, .20, -.60), er=(-.8, -.6, 0), slide=(.24,), palm=(-.70, -.45, .40)),
        90: {}}),
    # Sheet d: doubles over the pike, staggers back, the knees give way and he falls on his back; the pike drops beside him, the blade still ahead.
    'Death': dict(loop=False, source='d', settle=29, limp=True, keys={
        1: {},
        5: dict(pelvis=(-.050, 0, -.070), hips=(-4, 14, 0), chest=(-8, 30, 0), head=(0, 36, 0), hold=(-.020, -.290, .800), up=(1, .10, .16), shoulders=(8, 4, 0, 0)),
        10: dict(pelvis=(-.090, 0, -.150), hips=(-4, 16, 0), chest=(-6, 36, 0), head=(0, 46, 0), hold=(.000, -.290, .700), up=(1, .08, .24), shoulders=(8, 6, 0, 0)),
        15: dict(pelvis=(-.190, 0, -.230), hips=(-2, -4, 0), chest=(-4, 34, 0), head=(0, 20, 0), hold=(-.060, -.340, .740), up=(1, .04, .22), left=(.4,), lu=(.50, .80, -.20), lf=(.75, .55, -.20), lt=(.2, 0, 1), foot_l=(.090, .150, .150, -8)),
        19: dict(pelvis=(-.310, 0, -.440), hips=(0, -24, 0), chest=(0, 26, 0), head=(0, -4, 0), foot_l=(.190, .170, .170, -22), foot_r=(.020, -.170, ANKLE, 0), hold=(.000, -.450, .560), up=(1, .04, .10), rune=(0, 0, -1), loose=(1,), left=(0,), lu=(.62, .76, .05), lf=(.85, .50, .10), lt=(0, 0, 1), ru=(.42, -.86, -.20), rf=(.70, -.70, .05)),
        23: dict(pelvis=(-.410, 0, -.670), hips=(0, -52, 0), chest=(0, 20, 0), head=(0, -30, 0), foot_l=(.240, .180, .240, -45), foot_r=(.190, -.180, .160, -38), hold=(.080, -.520, .280), up=(1, .06, .02), rune=(0, 0, -1), loose=(1,), left=(0,), lu=(.60, .78, .05), lf=(.86, .48, .12), lt=(0, 0, 1), ru=(.42, -.90, -.10), rf=(.66, -.74, .06)),
        27: {**FLAT, 'pelvis': (-.450, 0, -.770), 'hips': (0, -80, 0), 'chest': (0, 8, 0), 'head': (0, -66, 0), 'foot_l': (.270, .19, .22, -66), 'foot_r': (.280, -.19, .15, -68), 'hold': (.140, -.550, .10)},
        31: FLAT, 34: {**FLAT, 'head': (0, -80, 0)}, 37: FLAT, 48: FLAT}),
}
