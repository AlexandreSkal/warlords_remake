"""Clips of the Troll after the WBC2 unit AOMX (T679), read by art/models/humans/kit/make_clips.py; the words of a key are explained there.
The body is captured motion in every clip, the throw mirrored because the boulder is in his left hand. `hold` is the middle of the boulder,
`rune` where the fingers point; the palm looks up and in, so that the boulder sits on his hip as in the concept."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
from captured import Mocap, Take

FOOT_OUT, ANKLE, LEG = 9, .100, .760                             # LEG: hip to ankle, straight
DROPS = 4                                                        # Death: from this frame the boulder is out of his hand
OVERHAND = True                                                  # the throw is checked to pass over his shoulder
LIMITS = {'Attack': dict(arm=.60, trunk=.30, spin=65, wrist=88), 'Death': dict(arm=.45, trunk=.30, spin=65)}      # metres and degrees between two frames: a real throw and a real fall

REST = dict(pelvis=(0, 0, 0), hips=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), foot_l=(0, .28, ANKLE, 0), foot_r=(0, -.28, ANKLE, 0),
            hold=(.300, .375, 1.095), up=(.36, .52, .54), rune=(.80, -.45, -.10), er=(-.7, .75, -.1), loose=(0,), floor=(0,), ride=(1,),
            left=(0,), slide=(0,), palm=(0, 0, -1), el=(-.6, -.9, -.3), lu=(.05, -.40, -.92), lf=(.40, -.10, -.90), lt=(1, 0, .3), ru=(.05, .40, -.92), rf=(.40, .10, -.90), rt=(1, 0, .3), shoulders=(0, 0, 0, 0))
STAND = Mocap(LEG, 'brute-stand', frames=56, reach=.8, side=.80, head=0, upright=60, open=12, up=.07, bob=.6); STAND.press = True
WALK = Mocap(LEG, 'heavyset-walk', frames=30, reach=1.08, lift=1.1, head=4, open=14, upright=16)
RUN = Mocap(LEG, 'swing-shoulders-run', frames=18, reach=1.10, head=4, open=14, upright=14)
THROW = Take(LEG, STAND, 'overhand-throw', [(1, 0), (8, 4), (14, 6), (18, 7.1), (23, 8.8), (26, 10.4), (30, 12.5), (36, 17), (42, 22), (48, 27), (56, 31)], into=(1, 9), out=(39, 56), head=4, open=6, upright=14, mirror=True)
FALL = Take(LEG, STAND, 'fall-on-face', [(1, 17), (5, 19), (9, 21), (13, 23.4), (17, 26), (21, 29), (25, 32), (29, 36), (33, 40), (38, 44.5), (42, 50), (54, 50)], into=(1, 10), planted=(23, 31), head=-40, open=4)
on = lambda c, **k: {1: k, c.frames + 1: k}
OVER = dict(trace=(1,), own=(1,), ride=(0,))
LIES = dict(loose=(1,), ride=(0,), floor=(1,), hold=(.340, 1.140, .170), up=(-.20, .95, .20), rune=(.90, .20, -.10))
RADIUS, DOWN, STOPS = .18, 18, 29                                 # of the boulder; the frames in which it comes down and lies still
FORTH, LEFT = .080, .018                                         # metres a frame on its way down
RESTS = .05                                                      # Death: belly, hands and thighs end no higher than this over the ground
def rolls(f, way=.36):
    """The boulder on the ground, on its way to his left: it turns as far as it goes."""
    left = way * ((STOPS - f) / (STOPS - DOWN)) ** 1.5; a = -left / RADIUS; c, s = math.cos(a), math.sin(a); t = lambda v: (v[0], v[1] * c + v[2] * s, v[2] * c - v[1] * s)
    return {**LIES, 'hold': (.260 + 15 * FORTH, .300 + 15 * LEFT + .36 - left, .170), 'up': t(LIES['up']), 'rune': t(LIES['rune'])}
def drops(f):
    """The boulder in the air: it rolls off his fingers ahead and to his left before the arm goes up, and falls faster and faster."""
    n = f - 3; return dict(ride=(0,), hold=(.260 + FORTH * n, .300 + LEFT * n, .990 + .032 * n - .0056 * n * n), loose=(1,))
CLIPS = {
    # Sheet w: a slow, heavy stride, the boulder on his hip.
    'Walk': dict(loop=True, source='w', mocap=WALK, drop=.020, swing=.12, keys=on(WALK)),
    # The way to move at his balance speed: a lumbering jog, the boulder held tight
    'Run': dict(loop=True, source='own', mocap=RUN, drop=.015, swing=.12, grip=.25, lock=True, keys=on(RUN)),
    'Idle': dict(loop=True, source='stand', reach=1, mocap=STAND, keys=on(STAND)),
    # Sheet f: heaves the boulder up behind his head and hurls it over the shoulder; his weight takes him down after it, and there his hand finds the next one.
    'Attack': dict(loop=False, source='f', reach=1, release=23, gone=(24, 35), mocap=THROW, keys={
        1: {}, 9: OVER, 23: OVER, 28: {**OVER, 'spread': (22, 0)}, 40: {**OVER, 'spread': (22, 0)}, 45: dict(own=(.6,), trace=(.35,), ride=(.5,), hold=(.560, .720, .860), er=(-.3, 1, .1)), 51: dict(own=(.15,), trace=(.15,), hold=(.370, .500, 1.010)), 56: {}}),
    # Sheet d: rears up, the boulder slips out of his hand and drops beside him; his knees give way and he goes down on his face.
    'Death': dict(loop=False, source='d', settle=37, reach=1, go=(22, 33, .42), steps={'_l': [(1, 54)], '_r': [(1, 54)]}, splay=(25, 37, .8, .5), lay=(28, 37, .04), thick=(.15, .13, .18), late=(4, 15), nod=[(1, 0), (30, 0), (40, 20), (54, 20)], mocap=FALL, keys={
        1: {}, 3: {}, **{f: drops(f) for f in range(4, DOWN)}, **{f: rolls(f) for f in range(DOWN, STOPS + 1)}, 54: rolls(STOPS)}),
}
