"""Clips of the Giant after the WBC2 unit AOGX (T674), read by art/models/humans/kit/make_clips.py; the words of a key are explained there.
The body is captured motion in every clip, mirrored where the deed is one of his left hand; the keys here carry the mace, held by its lower third."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
from captured import Mocap, Take

FOOT_OUT, ANKLE, LEG = 9, .100, .800
DROPS = 17                                                       # Death: from this frame the mace is out of his hand
SWINGS = True                                                    # the mace comes down over his head instead of thrusting
# Walk: strides so long and quick that a foot stands a third of the time; Attack: 48 frames a second, and the shaft slides through the fist
BLOW = dict(jerk=20, slip=.28, stretch=.33, arm=.62, trunk=.25)
LIMITS = {'Walk': dict(ground=.33, slip=.22), 'AttackChain': BLOW, 'Attack': BLOW, 'AttackBack': BLOW, 'AttackShow': dict(BLOW, cross=35),          # the butt of the mace brushes his thigh as he lifts it out of Idle
          'Death': dict(arm=.45, trunk=.35, spin=55), 'Convert': dict(arm=.32)}
BOTH = {'AttackChain': (1, 105), 'Attack': (1, 53), 'AttackBack': (1, 53)}              # the other hand is on the shaft

# Stand: the mace hangs in his left hand, ball low before him, as on the WBC2 sheet
REST = dict(pelvis=(0, 0, 0), hips=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), foot_l=(0, .28, ANKLE, 0), foot_r=(0, -.28, ANKLE, 0),
            hold=(.140, .580, .900), up=(.74, -.10, -.62), rune=(-.55, .10, -.82), er=(-.7, .75, -.2), loose=(0,), floor=(0,), ride=(1,),
            left=(0,), slide=(0,), palm=(0, 0, -1), el=(-.6, -.9, -.3), lu=(.05, -.40, -.92), lf=(.40, -.10, -.90), lt=(1, 0, .3), ru=(.05, .40, -.92), rf=(.40, .10, -.90), rt=(1, 0, .3), shoulders=(0, 0, 0, 0))
STAND = Mocap(LEG, 'brute-stand', frames=60, reach=.8, side=.8, head=2, upright=32, open=14, up=.05); STAND.press = True
WALK = Mocap(LEG, 'big-steps-walk', frames=23, reach=1.15, head=4, open=14, upright=2)
RUN = Mocap(LEG, 'swing-shoulders-run', frames=19, reach=1.14, head=6, open=14)
PLANTED = Mocap(LEG, 'brute-stand', times=[(1, 0), (105, 0)], reach=.8, side=.8, head=2, upright=32, open=14, up=.05); PLANTED.press = True          # the first moment of STAND, for what begins and ends there
ROAR = Take(LEG, STAND, 'lean-back', [(1, 22), (12, 18), (22, 12), (28, 10), (34, 11.6), (40, 10), (46, 11.6), (52, 10), (62, 15), (76, 22)], into=(1, 14), out=(58, 76), head=-10, open=6, mirror=True)
FALL = Take(LEG, STAND, 'fall-back', [(1, 0), (8, 6), (16, 14), (22, 19.5), (30, 26), (38, 34), (44, 42), (54, 42)], into=(1, 8), open=18, upright=27, mirror=True)
on = lambda c, **k: {1: k, c.frames + 1: k}
BACK = dict(hold=(-.500, .420, 1.690), up=(-.04, -.98, .13), rune=(-.45, .13, .88), er=(.4, 1, .2))      # across his shoulders, behind the head
DOWN = dict(spread=(0, 12), loose=(1,), ride=(0,), hold=(-.850, 1.150, .080), up=(.98, .16, .08), rune=(-.08, 0, 1), floor=(1,))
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
RIGHT = [((.52, .12, 1.22), (.10, .80, .55)), ((.50, .10, 1.26), (-.40, .52, .76)), ((.52, .12, 1.22), (-.10, .84, .52)), ((.60, .10, 1.14), (.72, .36, -.60)), ((.62, .02, 1.14), (.55, -.70, -.35)), ((.56, -.02, 1.20), (.35, -.85, .35))]
LEFT = [((.52, -.06, 1.24), (.10, -.72, .68)), ((.50, -.08, 1.28), (-.35, -.58, .74)), ((.52, -.06, 1.24), (-.05, -.82, .56)), ((.58, .02, 1.14), (.72, -.36, -.60)), ((.60, .10, 1.14), (.55, .70, -.35)), ((.56, .12, 1.20), (.35, .85, .35))]
CHAIN = {**blow(1, 1, RIGHT), **blow(53, -1, LEFT)}; CHAIN[105] = CHAIN[1]
T = dict(hold=(-.16, .62, .80), slip=(.22,), drag=(1,), easy=(1,), er=(-.9, .5, 0))                       # the mace behind him, its ball on the ground
CLIPS = {
    # Long, heavy strides, the way to move in the match; he leans into them and drags the mace behind him over the ground.
    'Walk': dict(loop=True, source='own', mocap=WALK, drop=.02, swing=.25, grip=.45, lock=True, over=True, keys={f: dict(T, **k) for f, k in {
        1: dict(up=(-.76, .22, -.6), pelvis=(0, -.010, .01), hips=(3, 2, 0), chest=(9, 11, -3)), 4: dict(up=(-.76, .18, -.6), pelvis=(0, .005, .01), hips=(3, 2, 1), chest=(16, 11, 0)),
        8: dict(up=(-.76, .15, -.6), pelvis=(0, .030, -.035), hips=(3, 4, 2), chest=(20, 16, 4)), 12: dict(up=(-.76, .18, -.6), pelvis=(0, .035, .01), hips=(3, 2, 2), chest=(14, 11, 5)),
        16: dict(up=(-.76, .24, -.6), pelvis=(0, -.005, .01), hips=(3, 2, -1), chest=(7, 11, 0)), 20: dict(up=(-.76, .26, -.6), pelvis=(0, -.030, -.035), hips=(3, 4, -2), chest=(4, 16, -4)),
        24: dict(up=(-.76, .22, -.6), pelvis=(0, -.010, .01), hips=(3, 2, 0), chest=(9, 11, -3))}.items()}),
    # The way to move at his balance speed: a lumbering jog
    'Run': dict(loop=True, source='own', mocap=RUN, drop=.015, swing=.40, grip=.25, lock=True, keys=on(RUN, hold=(.150, .700, .900))),
    'Idle': dict(loop=True, source='stand', mocap=STAND, keys=on(STAND)),
    # Blow after blow with both hands, flat and low over the ground, 48 frames a second: from behind his left shoulder to his right (hit at 29), and back from there
    # to his left (hit at 81). The way on after a blow lifts the mace for the next one. His feet stay where they are when he stands. Hips go first, then chest, mace and head.
    'AttackChain': dict(loop=True, source='own', mocap=PLANTED, both=True, over=True, calm=5, keys=CHAIN),
    'Attack': dict(loop=False, source='own', hit=29, part=('AttackChain', 1, 53)),
    'AttackBack': dict(loop=False, source='own', hit=29, part=('AttackChain', 53, 105)),
    'AttackShow': dict(loop=False, source='own', row=[('Idle', 0), ('Attack', 10), ('AttackBack', 0), ('Attack', 0), ('AttackBack', 0), ('Idle', 10)]),
    # Sheet c: takes a building: lifts the mace, lays it across his shoulders behind his head and roars, chest out. Plays over and over.
    'Convert': dict(loop=False, source='c', mocap=ROAR, keys={
        1: {}, 9: dict(hold=(.420, .680, 1.250), up=(.55, .25, .80), rune=(.60, .30, -.50), er=(-.4, .9, -.3)), 17: dict(hold=(-.050, .520, 1.900), up=(-.40, -.35, .84), rune=(.40, .45, .50), er=(.4, 1, 0)), 25: BACK, 54: BACK, 58: dict(hold=(-.400, .480, 1.960), up=(-.30, -.72, .62), rune=(.05, .60, .72), er=(.3, 1, 0)),
        61: dict(hold=(-.050, .520, 1.900), up=(-.40, -.35, .84), rune=(.40, .45, .50), er=(.4, 1, 0)), 68: dict(hold=(.420, .680, 1.250), up=(.55, .25, .80), rune=(.60, .30, -.50), er=(-.4, .9, -.3)), 76: {}}),
    # Sheet d: doubles over the blow in his belly, then goes over backwards; the mace drops beside him.
    'Death': dict(loop=False, source='d', settle=38, mocap=FALL, keys={
        1: {}, 9: dict(hold=(.240, .600, .880)), 16: dict(hold=(.260, .640, .860), up=(.90, .10, -.35), spread=(0, 14)), 20: dict(spread=(0, 16), loose=(.8,), ride=(0,), hold=(-.060, .860, .560), up=(.95, .15, -.10), rune=(-.05, .1, 1)),
        27: DOWN, 54: DOWN}),
}
