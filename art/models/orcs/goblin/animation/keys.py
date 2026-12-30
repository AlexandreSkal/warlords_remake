"""Clips of the Goblin after the WBC2 unit AOSX (T669), read by art/models/humans/kit/make_clips.py; the words of a key are explained there.
The body is captured motion in every clip; the keys here carry the club in his right hand. Built 1.80 m tall and drawn at .75 (`size` in rig/unit.py)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
from captured import Mocap, Take

FOOT_OUT, ANKLE, LEG = 9, .100, .820                             # LEG: hip to ankle, straight
DROPS = 9                                                        # Death: from this frame the club is out of his hand
SWINGS = True                                                    # the club comes down over his head instead of thrusting
LIMITS = {'Run': dict(trunk=.34, spin=60), 'Attack': dict(arm=.55, trunk=.27, spin=65), 'Death': dict(arm=.40, trunk=.30, spin=65)}      # metres and degrees between two frames: a real blow and a real fall

# Stand: stooped, long arms hanging, the club low and ahead
REST = dict(pelvis=(0, 0, 0), hips=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), foot_l=(0, .19, ANKLE, 0), foot_r=(0, -.19, ANKLE, 0),
            hold=(.150, -.420, .960), up=(.90, .06, -.18), rune=(-.18, -.15, -.95), er=(-.7, -.7, .1), loose=(0,), floor=(0,), ride=(1,), left=(0,), slide=(0,), palm=(0, 1, 0), el=(-.4, .7, -.7),
            lu=(.05, .40, -.92), lf=(.40, .10, -.90), lt=(1, 0, .3), ru=(.05, -.40, -.92), rf=(.40, -.10, -.90), rt=(1, 0, .3), shoulders=(0, 0, 0, 0))
STAND = Mocap(LEG, 'brute-stand', frames=44, reach=.70, side=.80, head=2, upright=9, open=8); STAND.press = True
WALK = Mocap(LEG, 'heavyset-walk', 'swing-shoulders-walk', mix=.6, frames=22, reach=1.0, lift=1.1, head=4, upright=-10, open=4)
RUN = Mocap(LEG, 'athlete-run', frames=13, reach=1.10, head=4, upright=-6, open=6)
SMASH = Take(LEG, STAND, 'sword-combo', [(1, 34.6), (10, 35), (13, 35.8), (16, 37), (18, 38.2), (21, 40), (28, 48), (32, 51), (39, 57)], into=(1, 10), out=(26, 39), follow=.25, wide=(.8, .9, 1), head=4)
FALL = Take(LEG, STAND, 'fall-on-face', [(1, 17), (6, 20), (10, 23), (14, 26), (18, 29.5), (22, 33), (26, 37), (30, 41), (35, 44.5), (39, 50), (48, 50)], into=(1, 7), head=-30, at=(-.45, 0))
LOW = dict(hold=(.060, -.420, .960), up=(.90, -.10, -.30), rune=(-.30, -.10, -.92))
RACE = dict(hold=(.060, -.420, 1.020), up=(.90, -.20, .20), rune=(.20, -.10, -.95))
CUT = dict(trace=(1,), own=(1,))
CLIPS = {
    # Sheet w: a stooped, swaying stride, the club hanging low at his side.
    'Walk': dict(loop=True, source='w', mocap=WALK, drop=.020, swing=.5, keys={1: LOW, WALK.frames + 1: LOW}),
    # The way to move at his balance speed (T189)
    'Run': dict(loop=True, source='own', mocap=RUN, drop=.010, swing=.6, grip=.25, lock=True, keys={1: RACE, RUN.frames + 1: RACE}),
    'Idle': dict(loop=True, source='stand', mocap=STAND, keys={1: {}, STAND.frames + 1: {}}),
    # Sheet f: draws the club back over his right shoulder and smashes it down ahead of him.
    'Attack': dict(loop=False, source='f', hit=18, mocap=SMASH, keys={
        1: {}, 4: dict(trace=(.7,), up=(.88, .10, .30), rune=(.25, -.55, -.75)), 6: dict(trace=(1,), up=(.45, .30, .85), rune=(0, -.93, .35)), 8: dict(trace=(1,), up=(-.10, .90, .20), rune=(-.45, -.20, .85)), 11: CUT,
        21: CUT, 26: dict(trace=(1,), up=(.92, .30, .10), rune=(-.25, .85, -.45)), 32: dict(hold=(.440, -.200, .940), up=(.95, .15, .10), rune=(.10, .10, -.98)), 39: {}}),
    # Sheet d: arm and club fly up, he falls on his face, the club drops ahead of him.
    'Death': dict(loop=False, source='d', settle=33, splay=(22, 34, .50), mocap=FALL, keys={
        1: {}, 7: CUT, 9: CUT, 11: dict(CUT, loose=(1,), ride=(0,), hold=(.050, -.600, 1.900)), 15: dict(loose=(1,), ride=(0,), hold=(-.150, -.760, 1.800), up=(-.50, -.30, .80), rune=(-.80, 0, -.50)), 19: dict(loose=(1,), ride=(0,), hold=(-.300, -.820, 1.250), up=(-.95, -.30, .10), rune=(-.10, 0, -.99)),
        25: dict(spread=(35, 0), loose=(1,), ride=(0,), hold=(-.420, -.900, .200), up=(-.90, -.30, -.25), rune=(.25, 0, -.95)), **{f: dict(spread=(-45, 0), loose=(1,), ride=(0,), hold=(-.440, -.920, .050), up=(-.94, -.34, 0), rune=(0, 0, -1), floor=(1,)) for f in (28, 48)}}),
}
