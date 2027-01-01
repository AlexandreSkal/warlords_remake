"""Clips of the Giant after the WBC2 unit AOGX (T674), read by art/models/humans/kit/make_clips.py; the words of a key are explained there.
The body is captured motion in every clip, mirrored where the deed is one of his left hand; the keys here carry the mace, held by its lower third."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
from captured import Mocap, Take

FOOT_OUT, ANKLE, LEG = 9, .100, .800
DROPS = 14                                                       # Death: from this frame the mace is out of his hand
SWINGS = True                                                    # the mace comes down over his head instead of thrusting
# Walk: strides so long and quick that a foot stands a third of the time; Attack: 48 frames a second, and the shaft slides through the fist
BLOW = dict(jerk=20, slip=.28, stretch=.33, arm=.62, trunk=.25)
LIMITS = {'Walk': dict(ground=.33, slip=.22), 'AttackChain': BLOW, 'Attack': BLOW, 'AttackBack': BLOW, 'AttackShow': dict(BLOW, cross=35),          # the butt of the mace brushes his thigh as he lifts it out of Idle
          'Death': dict(arm=.45, trunk=.35, spin=55, stretch=.33, inside=.4), 'Convert': dict(arm=.32, slip=.25), 'Run': dict(slip=.23)}
BOTH = {'AttackChain': (1, 105), 'Attack': (1, 53), 'AttackBack': (1, 53)}              # the other hand is on the shaft

# Stand: the mace hangs in his left hand, ball low before him, as on the WBC2 sheet
REST = dict(pelvis=(0, 0, 0), hips=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), foot_l=(0, .28, ANKLE, 0), foot_r=(0, -.28, ANKLE, 0),
            hold=(.140, .580, .900), up=(.74, -.10, -.62), rune=(-.55, .10, -.82), er=(-.7, .75, -.2), loose=(0,), floor=(0,), ride=(1,),
            left=(0,), slide=(0,), palm=(0, 0, -1), el=(-.6, -.9, -.3), lu=(.05, -.40, -.92), lf=(.40, -.10, -.90), lt=(1, 0, .3), ru=(.05, .40, -.92), rf=(.40, .10, -.90), rt=(1, 0, .3), shoulders=(0, 0, 0, 0))
STAND = Mocap(LEG, 'brute-stand', frames=96, reach=.8, side=.8, head=2, upright=32, open=14, up=.05); STAND.press = True
WALK = Mocap(LEG, 'big-steps-walk', frames=23, reach=1.15, head=4, open=14, upright=2)
RUN = Mocap(LEG, 'angry-run', frames=18, reach=1.35, head=6, open=14)
PLANTED = Mocap(LEG, 'brute-stand', times=[(1, 0), (105, 0)], reach=.8, side=.8, head=2, upright=32, open=14, up=.05); PLANTED.press = True          # the first moment of STAND, for what begins and ends there
FALL = Take(LEG, STAND, 'knees-then-face', [(1, 6), (10, 8), (22, 24), (36, 36), (44, 48), (50, 60), (55, 66), (60, 72), (68, 72)], into=(3, 16), at=(0, .24))
on = lambda c, **k: {1: k, c.frames + 1: k}
DOWN = dict(loose=(1,), ride=(0,), floor=(1,))
G = dict(ride=(0,), easy=(1,), slip=(.22,), er=(-.5, .9, -.3), ru=(.05, .40, -.92))          # one hand, near the end of the shaft
H2 = dict(turn=(1,), easy=(1,), left=(1,), slip=(.20,), slide=(-.15,), er=(-.2, .6, -.75), el=(-.2, -.6, -.75))          # both hands on the shaft all the time, the left one above; seen from his chest


def blow(at, o, swing):
    """Half of the chain from frame `at`; o: 1 = to his right, -1 = back to his left, the same seen in a mirror. swing: hold and up at each step."""
    side = lambda v: (v[0], v[1] * o, v[2]); turned = lambda v, yaw=0, roll=0: (v[0] * o + yaw, v[1], v[2] * o + roll); k = {}          # yaw, roll: he stands turned to his right; both blows begin from the middle
    for (f, pelvis, hips, chest, head), (hold, up) in zip(BODY, swing): k[at + f] = dict(H2, pelvis=side(pelvis), hips=turned(hips), chest=turned(chest, 20), head=turned(head, 3, 6), hold=hold, up=up)
    return k


# frame, pelvis (forward, left, up), hips, chest and head (yaw, pitch, roll): what differs from how he stands, for a blow to his right
BODY = [(0, (-.01, .04, -.01), (24, 0, 0), (36, -14, 0), (14, -8, 5)), (11, (-.03, .06, .00), (30, 0, 0), (44, -19, 0), (12, -14, 8)), (19, (-.01, .04, -.01), (20, 0, 0), (46, -15, 0), (0, -2, 5)),
        (28, (.05, -.03, -.06), (-16, 4, 0), (-6, -4, 0), (-14, 15, -3)), (35, (.04, -.05, -.05), (-26, 2, 0), (-24, -7, 0), (-22, 6, -8)), (43, (.01, -.05, -.02), (-26, 0, 0), (-32, -11, 0), (-18, -5, -7))]
RIGHT = [((.52, .12, 1.22), (.10, .80, .55)), ((.50, .10, 1.26), (-.40, .52, .76)), ((.52, .12, 1.22), (-.10, .84, .52)), ((.60, .10, 1.13), (.72, .36, -.67)), ((.62, .02, 1.14), (.55, -.70, -.39)), ((.56, -.02, 1.20), (.35, -.85, .35))]
LEFT = [((.52, -.06, 1.24), (.10, -.72, .68)), ((.50, -.08, 1.28), (-.35, -.58, .74)), ((.52, -.06, 1.24), (-.05, -.82, .56)), ((.58, .02, 1.13), (.72, -.36, -.67)), ((.60, .10, 1.14), (.55, .70, -.39)), ((.56, .12, 1.20), (.35, .85, .35))]
CHAIN = {**blow(1, 1, RIGHT), **blow(53, -1, LEFT)}; CHAIN[105] = CHAIN[1]
T = dict(hold=(-.16, .62, .80), slip=(.22,), drag=(1,), easy=(1,), er=(-.9, .5, 0))                       # the mace behind him, its ball on the ground
C_ = dict(hold=(-.10, .68, .92), up=(-.80, .25, -.35), slip=(.22,), easy=(1,), er=(-.9, .5, 0))          # the charge
PROP = dict(ride=(0,), drag=(1,), easy=(1,), hold=(.16, .62, .88))          # he leans on the mace: its ball on the ground, his hand stays where it is while he breathes
M1 = dict(easy=(1,), slip=(.22,), er=(-.5, .9, -.2))          # one hand, seen from his chest
ARM = lambda share, lu, lf: dict(arms=(0, share), lu=lu, lf=lf)          # the free arm balances the mace
ARC = [dict(ARM(.4, (-.1, -.50, -.85), (.2, -.45, -.85)), er=(-.9, .4, -.3), hold=(.28, .80, .98), up=(.86, .38, -.34), pelvis=(0, .02, -.05), hips=(4, 0, 0), chest=(8, 8, 3), head=(8, 8, 0)),
       dict(ARM(.8, (.0, -.70, -.70), (.35, -.60, -.65)), er=(-.7, .2, -.7), hold=(.56, .74, 1.24), up=(.25, .95, .15), pelvis=(0, .03, -.03), hips=(5, 0, 0), chest=(10, 2, 3), head=(10, 0, 0)),
       dict(ARM(1, (.05, -.80, -.55), (.40, -.75, -.45)), er=(-.4, .1, -.9), hold=(.44, .72, 1.66), up=(.25, .58, .78), pelvis=(0, .02, .01), hips=(3, 0, 0), chest=(6, -5, 1), head=(6, -8, 0)),
       dict(ARM(1, (.0, -.80, -.60), (.35, -.75, -.55)), er=(-.3, .3, -.9), hold=(.48, .48, 1.86), up=(.15, .02, .98), chest=(0, -8, 0), head=(0, -10, 0), pelvis=(0, 0, .02)),
       dict(ARM(1, (-.15, -.70, -.70), (.15, -.70, -.70)), er=(-.2, .75, -.6), hold=(.56, .30, 1.62), up=(.15, -.72, .67), pelvis=(0, -.02, .0), hips=(-4, 0, 0), chest=(-10, -3, -2), head=(-6, -4, 0)),
       dict(ARM(1, (-.35, -.55, -.75), (-.15, -.60, -.80)), er=(-.3, .9, .4), hold=(.66, .34, 1.30), up=(.15, -.98, -.10), pelvis=(0, -.03, -.03), hips=(-6, 0, 0), chest=(-18, 4, -3), head=(-10, 4, 0)),
       dict(ARM(1, (-.40, -.50, -.75), (-.20, -.55, -.80)), er=(-.3, .7, .6), hold=(.66, .34, 1.14), up=(.15, -.88, -.44), pelvis=(0, -.035, -.05), hips=(-7, 0, 0), chest=(-20, 7, -3), head=(-10, 6, 0))]          # the arc of the mace from his left to his right, and his body under it; the elbow stays across from the ball, so that the hand need not turn
CLIPS = {
    # Long, heavy strides, the way to move in the match; he leans into them and drags the mace behind him over the ground.
    'Walk': dict(loop=True, source='own', mocap=WALK, drop=.02, swing=.25, grip=.45, lock=True, over=True, keys={f: dict(T, **k) for f, k in {
        1: dict(up=(-.76, .22, -.6), pelvis=(0, -.010, .01), hips=(3, 2, 0), chest=(9, 11, -3)), 4: dict(up=(-.76, .18, -.6), pelvis=(0, .005, .01), hips=(3, 2, 1), chest=(16, 11, 0)),
        8: dict(up=(-.76, .15, -.6), pelvis=(0, .030, -.035), hips=(3, 4, 2), chest=(20, 16, 4)), 12: dict(up=(-.76, .18, -.6), pelvis=(0, .035, .01), hips=(3, 2, 2), chest=(14, 11, 5)),
        16: dict(up=(-.76, .24, -.6), pelvis=(0, -.005, .01), hips=(3, 2, -1), chest=(7, 11, 0)), 20: dict(up=(-.76, .26, -.6), pelvis=(0, -.030, -.035), hips=(3, 4, -2), chest=(4, 16, -4)),
        24: dict(up=(-.76, .22, -.6), pelvis=(0, -.010, .01), hips=(3, 2, 0), chest=(9, 11, -3))}.items()}),
    # A charge: trunk far forward, the mace trails off the ground behind him and swings with his strides.
    'Run': dict(loop=True, source='own', mocap=RUN, drop=.03, swing=.35, grip=.25, lock=True, over=True, flow=True, keys={f: dict(C_, **k) for f, k in {
        1: dict(up=(-.80, .27, -.32), chest=(6, 14, -3)), 5: dict(up=(-.80, .20, -.42), chest=(12, 18, 0)), 10: dict(up=(-.80, .30, -.30), chest=(6, 14, 3)), 14: dict(up=(-.80, .36, -.42), chest=(0, 18, 0)), 19: dict(up=(-.80, .27, -.32), chest=(6, 14, -3))}.items()}),
    'Idle': dict(loop=True, source='stand', mocap=STAND, over=True, flow=True, keys={
        1: PROP, 25: dict(PROP, pelvis=(0, -.03, -.01), hips=(0, 0, 1.5), chest=(4, -5, 1), head=(10, -3, 2)), 49: dict(PROP, pelvis=(0, -.01, 0), chest=(2, 1, 0), head=(18, 2, 3)),
        73: dict(PROP, pelvis=(.01, .03, -.015), hips=(0, 0, -1.5), chest=(-4, 4, -1), head=(-14, 3, -2)), 97: PROP}),
    # Blow after blow with both hands, flat and low over the ground, 48 frames a second: from behind his left shoulder to his right (hit at 29), and back from there
    # to his left (hit at 81). The way on after a blow lifts the mace for the next one. His feet stay where they are when he stands. Hips go first, then chest, mace and head.
    'AttackChain': dict(loop=True, source='own', mocap=PLANTED, both=True, over=True, calm=5, keys=CHAIN),
    'Attack': dict(loop=False, source='own', hit=29, part=('AttackChain', 1, 53)),
    'AttackBack': dict(loop=False, source='own', hit=29, part=('AttackChain', 53, 105)),
    'AttackShow': dict(loop=False, source='own', row=[('Idle', 0), ('Attack', 10), ('AttackBack', 0), ('Attack', 0), ('AttackBack', 0), ('Idle', 10)]),
    # Takes a building: the mace goes from the ground at his left over his head in one wide arc, down at his right, rests there a moment and comes back the same way. Plays over and over.
    'Convert': dict(loop=False, source='own', mocap=PLANTED, calm=5, over=True, flow=True, keys={1: PROP, **{f: dict(M1, **ARC[n]) for f, n in ((12, 0), (20, 1), (27, 2), (33, 3), (39, 4), (46, 5), (53, 6), (61, 6), (68, 5), (75, 4), (81, 3), (87, 2), (94, 1), (102, 0))}, 113: PROP}),
    # Reels back from the blow, lets go of the mace, drops to his knees, sways there and goes over on his face.
    'Death': dict(loop=False, source='own', settle=56, lay=(36, 46, 0, .03), thick=(.13, .10, .10), mocap=FALL, over=True, flow=True, keys={
        1: PROP, 7: dict(PROP, ride=(1,), pelvis=(-.10, 0, 0), chest=(-10, -16, -4), head=(-10, -20, -6)), 13: dict(easy=(1,), er=(-.5, .9, -.2), hold=(.20, .75, .85), chest=(0, -6, 0)),
        17: dict(DOWN, loose=(.7,), hold=(.25, .95, .60), up=(.90, .10, -.35)), 22: dict(DOWN, hold=(.10, 1.15, .10), up=(.95, .30, .11), hips=(0, -8, 0), chest=(4, -22, 0), head=(0, 10, 0)), 31: dict(DOWN, hold=(.10, 1.25, .08), up=(.90, .42, .11), hips=(0, -22, 0), chest=(-6, -34, 5), head=(0, -24, 8)),
        40: dict(DOWN, hold=(.10, 1.25, .08), up=(.90, .42, .11), hips=(0, -10, 0), chest=(4, -20, -3), head=(6, 0, -5)), 52: dict(DOWN, spread=(0, 38), hold=(.10, 1.25, .08), up=(.90, .42, .11)), 59: dict(DOWN, spread=(0, 38), hold=(.10, 1.25, .08), up=(.90, .42, .11)), 68: dict(DOWN, spread=(0, 38), hold=(.10, 1.25, .08), up=(.90, .42, .11))}),
}
