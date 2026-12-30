"""What the Titan of the High Elves does his own way; the rest is in ../../../humans/kit/ride_clips.py (T703). A dragon, not a horse: it walks on paws, its back bends in the bounds, its long
tail swings behind, one wing beat goes to each bound. The knight has both hands at the reins and his sword on his back: the dragon strikes with both forefeet, over an area as a titan does."""
from math import cos, sin, tau
SPEED = dict(Walk=125, Run=588)                                                  # Run: his balance speed (pace.of_unit)
HOCK, FOLD = (.5, 190), (-8, 15)                                                # paws: they fold less than hooves
REINS = dict(hold=(.36, -.13, -.20), up=(.30, .25, .90), edge=(.88, .30, -.36), er=(-.5, -1, -.4), left=(.36, .13, -.20), lp=(.30, -.25, .90), le=(-.5, 1, -.4))
UP = (64, -84, -34, 12)                                                          # at rest the arm of the wing stands over his back and the fingers hang from it, as on the approved sheet
STAND = dict(**REINS, wing=UP, tail=(0, 0), seat=(2, 0, 0))
HANDS = dict(hold=REINS['hold'], up=REINS['up'], edge=REINS['edge'])
GAIT = dict(Walk=dict(frames=30, lift=(.12, .08), drop=.04, nod=(2, 3, -1), pitch=(1.2, 2, 1.0), sway=.030, tail=(0, 8), near=(.02, .04), sword=dict(lean=2, **HANDS)),
            Run=dict(frames=16, lift=(.22, .22), nod=(12, 6, -8), bob=(.06, 1, 2.4), drop=.08, near=(.06, .04), tail=(13, 4), sword=dict(lean=20, **HANDS)))


def run(w):
    """The back rounds when the hind legs come under it and stretches when they push; the wings strike down in the leap."""
    r = cos(tau * (w - .84)); b = sin(tau * (w - .10)); c = sin(tau * (w - .24)); d = sin(tau * (w - .36))
    return dict(turn=(0, -5 * r + 2 * sin(tau * w - .3), 0), back=(7 * r, 0), chest=(4 * r, 0), wing=(38 + 28 * b, -26 + 24 * c, -14 + 18 * d, 16 - 6 * c))


BEAT = dict(Walk=lambda w: dict(chest=(0, 2 * sin(tau * w)), neck=(2 + 1.5 * sin(tau * 2 * w), -2 * sin(tau * w)), wing=(64 + 3 * sin(tau * w), -84 + 3 * sin(tau * w - .8), -34 + 2 * sin(tau * w - 1.4), 12)), Run=run)
WIDE = (56, -20, -8, 5)
CLIPS = {
    'Idle': dict(keys={1: {}, 13: dict(body=(0, .003, -.012), wing=(66, -85, -35, 12)), 25: dict(body=(0, .008, -.018), neck=(5, -7), head=(3, -6), tail=(1, 9), seat=(3, 0, 0), look=(0, 5), wing=(67, -86, -36, 13)), 37: dict(neck=(3, -4), head=(1, -4), tail=(0, 2), wing=(64, -84, -33, 12)),
                       49: dict(body=(0, -.006, -.014), neck=(-2, 8), head=(-3, 8), tail=(1, -9), look=(1, -5), wing=(62, -82, -32, 11)), 61: dict(neck=(1, 4), head=(0, 3), tail=(0, -3), body=(0, 0, -.006)), 73: {}}),
    # It draws back, rears with open wings and comes down with both forefeet and all its weight; the ground answers. `hit`: the feet strike.
    'Attack': dict(source='own', loop=False, hit=19, keys={
        1: {}, 6: dict(body=(-.10, 0, -.10), turn=(0, 3, 0), neck=(8, 0), head=(4, 0), tail=(4, 4), seat=(5, 0, 0), wing=(50, -70, -30, 18)),
        12: dict(body=(-.20, 0, .00), turn=(0, -20, 0), back=(-5, 0), chest=(-6, 0), neck=(-2, 0), head=(16, 0), tail=(30, 0), fl=(.26, 0, .62, 8), fr=(.20, 0, .54, 12), seat=(15, 0, 0), look=(-4, 0), wing=(58, -34, -14, 7)),
        15: dict(body=(-.18, 0, .04), turn=(0, -26, 0), back=(-6, 0), chest=(-7, 0), neck=(4, 0), head=(18, 0), tail=(42, 0), fl=(.40, 0, .92, 4), fr=(.36, 0, .86, 8), seat=(20, 0, 0), look=(-4, 0), wing=WIDE),
        17: dict(body=(.0, 0, .02), turn=(0, -15, 0), back=(-3, 0), chest=(-4, 0), neck=(8, 0), head=(8, 0), tail=(26, 0), fl=(.46, 0, .46, 0), fr=(.44, 0, .43, 0), seat=(10, 0, 0), wing=(42, -18, -4, 5)),
        19: dict(body=(.13, 0, -.10), turn=(0, 0, 0), back=(0, 0), chest=(0, 0), neck=(10, 0), head=(2, 0), tail=(6, 0), fl=(.40, 0, 0, 0), fr=(.40, 0, 0, 0), seat=(10, 0, 0), look=(4, 0), wing=(24, -20, -8, 6)),
        23: dict(body=(.18, 0, -.15), turn=(0, 7, 0), back=(3, 0), chest=(4, 0), neck=(18, 0), head=(-6, 0), tail=(2, 0), fl=(.40, 0, 0, 0), fr=(.40, 0, 0, 0), seat=(12, 0, 0), look=(2, 0), wing=(6, -30, -16, 12)),
        31: dict(body=(.07, 0, -.05), turn=(0, 1, 0), neck=(6, 0), head=(-4, 0), fl=(.20, 0, .09, 16), fr=(.40, 0, 0, 0), wing=(42, -66, -28, 14)),
        38: dict(body=(.02, 0, -.02), neck=(1, 0), fr=(.18, 0, .08, 16), wing=(60, -80, -33, 12)), 45: {}}),
    # It lowers its chest, stretches the wings and lifts its head to look round.
    'IdleRear': dict(source='none'),
    'IdleWings': dict(source='own', loop=False, keys={
        1: {}, 10: dict(body=(-.05, 0, -.07), turn=(0, 2, 0), neck=(10, 0), head=(4, 0), tail=(2, 4), wing=(54, -86, -40, 16)),
        22: dict(body=(-.04, 0, -.03), turn=(0, -5, 0), chest=(-4, 0), neck=(-8, 6), head=(-4, 6), tail=(4, -5), seat=(4, 0, 0), look=(0, -4), wing=(48, -24, -8, 6)),
        32: dict(body=(-.04, 0, -.025), turn=(0, -6, 0), chest=(-5, 0), neck=(-10, -8), head=(-6, -8), tail=(4, 6), seat=(5, 0, 0), look=(0, 5), wing=(56, -16, -4, 4)),
        42: dict(body=(-.04, 0, -.03), turn=(0, -4, 0), chest=(-3, 0), neck=(-6, -4), head=(-4, -4), tail=(3, 3), seat=(4, 0, 0), wing=(50, -26, -8, 6)),
        55: dict(body=(-.01, 0, -.02), neck=(2, 0), wing=(66, -80, -34, 12)), 64: {}}),
    'Death': dict(source='none'),                                                # a titan does not fall: it bursts
    'Burst': dict(source='own', loop=False, burst=24, keys={
        1: {}, 6: dict(body=(-.06, 0, -.10), turn=(0, 3, 0), neck=(12, 0), head=(6, 0), seat=(4, 0, 0), wing=(40, -80, -36, 22)),
        14: dict(body=(-.20, 0, .00), turn=(0, -20, 0), back=(-5, 0), chest=(-6, 0), neck=(-8, 0), head=(6, 0), tail=(30, 4), fl=(.20, 0, .60, 12), fr=(.12, 0, .50, 18), seat=(16, 0, 0), look=(-8, 0), wing=(52, -20, -6, 5)),
        20: dict(body=(-.24, 0, .03), turn=(0, -28, 0), back=(-6, 0), chest=(-7, 0), neck=(-12, 5), head=(-2, 4), tail=(46, -4), fl=(.32, 0, .94, 8), fr=(.16, 0, .76, 20), seat=(22, 0, 0), look=(-14, 0), wing=(60, -4, 2, 3)),
        24: dict(body=(-.24, 0, .03), turn=(0, -29, 0), back=(-6, 0), chest=(-7, 0), neck=(-14, 3), head=(-4, 2), tail=(48, 0), fl=(.28, 0, .90, 10), fr=(.20, 0, .82, 16), seat=(24, 0, 0), look=(-16, 0), wing=(63, -2, 4, 3)),
        32: dict(body=(-.24, 0, .03), turn=(0, -29, 0), back=(-6, 0), chest=(-7, 0), neck=(-14, 3), head=(-4, 2), tail=(48, 0), fl=(.28, 0, .90, 10), fr=(.20, 0, .82, 16), seat=(24, 0, 0), look=(-16, 0), wing=(63, -2, 4, 3))}),
}
