"""What the Wolfrider does his own way; the rest is in ../../../humans/kit/ride_clips.py (T677). A wolf, not a horse: it carries its head low, bends its back in the
gallop, bites while its rider cuts, and howls now and then."""
from math import cos, sin, tau

SPEED = dict(Walk=125, Run=606)                                                  # Run: his balance speed (pace.of_unit)
STAND = dict(jaw=(-13,), neck=(4, 0), body=(0, 0, -.02), seat=(6, 0, 0), left=(.30, .40, -.16), lp=(.2, -.3, 1), le=(-.2, 1, -.5))     # the shield held over his thigh
EAGER = dict(lean=42, hold=(.27, -.52, .10), up=(.10, -.25, .96), edge=(.99, .1, -.05))      # leaning over its neck, the sword high, as on the approved sheet
GAIT = dict(Walk=dict(frames=27, lift=(.12, .09), nod=(9, 3, -2), pitch=(1.4, 2, 1.0), sway=.026, tail=(4, 7), near=(-.02, 0)),
            Run=dict(frames=14, lift=(.26, .20), nod=(8, 5, -4), bob=(.05, 1, 2.4), drop=.07, near=(.0, .02), tail=(34, 5), sword=EAGER))


def run(w):
    """The back rounds when the hind legs come under it and stretches when they push."""
    r = cos(tau * (w - .84)); return dict(turn=(0, -5 * r + 3 * sin(tau * w - .3), .25 * sin(tau * w)), back=(9 * r, 0), chest=(5 * r, 0), neck=(6 - 9 * cos(tau * (w - .88)), 0), jaw=(-4 + 4 * cos(tau * (w - .3)),))


BEAT = dict(Walk=lambda w: dict(jaw=(-12 + 2 * cos(tau * w * 2),), chest=(0, 1.5 * sin(tau * w))), Run=run)
UP = dict(hold=(.20, -.36, .26), up=(.10, -.12, .99), edge=(1, 0, 0))
CLIPS = {
    'Attack': dict(source='own'), 'Death': dict(lie=((.80, -.60, -.10), (.6, .8, 0)), trunk=True, toss=(-.15, -1.95)),
    'Idle': dict(keys={1: {}, 13: dict(jaw=(-9,), body=(0, .004, -.026)), 25: dict(body=(0, .008, -.022), neck=(8, -7), head=(3, -6), jaw=(-13,), tail=(3, 8), seat=(7, 0, 0), hold=(.302, -.30, -.186), look=(0, 3)), 37: dict(jaw=(-9,), neck=(6, -5), head=(2, -4), body=(0, .002, -.027)),
                       49: dict(body=(0, -.006, -.021), neck=(3, 8), head=(-3, 9), jaw=(-13,), tail=(2, -9), look=(1, -4)), 61: dict(neck=(5, 4), head=(0, 3), jaw=(-9,), body=(0, 0, -.026), tail=(1, 5)), 73: {}}),
    # The wolf lowers its chest, throws its head up and howls; he sits back and lifts the sword to it.
    'IdleHowl': dict(source='own', loop=False, keys={
        1: {}, 9: dict(body=(-.03, 0, -.06), turn=(0, 2, 0), neck=(16, 0), head=(10, 0), jaw=(-20,), seat=(3, 0, 0), tail=(2, 4)),
        20: dict(body=(-.05, 0, -.05), turn=(0, -4, 0), chest=(-5, 0), neck=(-24, 2), head=(-30, 2), jaw=(-6,), seat=(-3, 0, 0), look=(-4, 0), tail=(-6, -4), **UP),
        29: dict(body=(-.055, 0, -.05), turn=(0, -5, 0), chest=(-6, 0), neck=(-28, -3), head=(-34, -3), jaw=(-9,), seat=(-4, 0, 0), look=(-6, 0), tail=(-8, 4), **UP),
        38: dict(body=(-.05, 0, -.055), turn=(0, -5, 0), chest=(-6, 0), neck=(-27, 3), head=(-35, 3), jaw=(-5,), seat=(-4, 0, 0), look=(-6, 0), tail=(-8, -4), **UP),
        47: dict(body=(-.05, 0, -.05), turn=(0, -4, 0), chest=(-5, 0), neck=(-24, 0), head=(-30, 0), jaw=(-10,), seat=(-3, 0, 0), look=(-4, 0), tail=(-6, 4), **UP),
        57: dict(body=(-.01, 0, -.035), neck=(8, 0), head=(4, 0), jaw=(-18,), seat=(2, 0, 0)), 66: {}}),
}
def limp(a=0, b=0):
    """On its left side: the lower legs flat on the ground, the upper ones sunk over them; a, b: how far they still kick."""
    return dict(fl=(.20 + a, -.13, .10, 30), fr=(.06 + b, -.30, .16, 46), hl=(.06 + b, -.14, .08, 26), hr=(-.08 + a, -.30, .14, 34))


# While he draws the sword back the wolf crouches with open jaws; it lunges with the cut and its teeth close just after it.
KEYS = {
    'Attack': {5: dict(body=(-.06, 0, -.07), neck=(6, 0), head=(2, 0), jaw=(-6,)), 10: dict(body=(-.11, .01, -.11), turn=(0, 2, 1), chest=(0, 0), neck=(-4, 4), head=(-10, 2), jaw=(5,), fr=(.12, 0, .12, 30), fl=(.02, 0, 0, 0)),
               13: dict(body=(.02, .01, -.07), turn=(0, -3, 2), neck=(-6, 5), head=(-8, 2), jaw=(7,), fr=(.24, 0, .07, 6)), 15: dict(body=(.12, .01, -.07), turn=(0, 2, 2), neck=(8, 5), head=(2, 0), jaw=(2,), fr=(.24, 0, 0, 0), hold=(.30, -.58, -.28), up=(.80, -.56, -.24)),
               18: dict(body=(.12, .01, -.075), neck=(14, -3), head=(6, -4), jaw=(-24,), fr=(.24, 0, 0, 0), hold=(.08, -.58, -.40), up=(.42, -.80, -.42)), 25: dict(body=(.04, 0, -.05), neck=(8, 4), head=(2, 3), jaw=(-17,), fr=(.14, 0, .06, 12))},
    # Its forelegs do not fold under it as those of a horse: they slide ahead and the chest falls between them.
    'Death': {4: dict(jaw=(4,)), 9: dict(jaw=(5,), fl=(.02, 0, .08, 30), fr=(.06, 0, .10, 30)), 14: dict(jaw=(0,), fl=(.16, 0, .02, 8), fr=(.26, 0, .01, 4)),               18: dict(fl=(.30, .02, .02, 0), fr=(.40, .02, .02, 0), left=(.36, .44, .10)),
              22: dict(fl=(.24, -.04, .15, 16), fr=(.32, 0, .14, 20), hl=(.16, -.08, .14, 34), rp=(1.04, -.76, -.34), left=(.38, .40, .12)), 27: dict(jaw=(-2,), fl=(.12, -.20, .28, 34), fr=(.20, -.08, .22, 34), hl=(.14, -.18, .30, 34), hr=(.10, -.06, .16, 34), left=(.30, .34, -.06), rp=(1.40, -1.06, -1.36), neck=(10, 3)),
              32: dict(jaw=(-3,), **limp(.10, .06), turn=(-8, 1, 90), back=(0, -6.5), chest=(0, 4), neck=(8, 9), head=(2, 9), tail=(16, -10)), 36: dict(jaw=(-3,), **limp(.06, .10), turn=(-8, 0, 88), back=(0, -6.5), chest=(0, 6), neck=(8, 9), head=(2, 5), tail=(12, -15)), 41: dict(jaw=(-5,), **limp(.0, .02), turn=(-8, -.5, 90), back=(0, -6.5), chest=(0, 7), neck=(6, 14), head=(0, 12), tail=(10, -14)),
              47: dict(jaw=(-6,), **limp(.02, .0), turn=(-8, -.5, 90), back=(0, -6.5), chest=(0, 7), neck=(6, 14), head=(0, 16), tail=(8, -18)), 57: dict(jaw=(-10,), **limp(), turn=(-8, -.5, 90), back=(0, -6.5), chest=(0, 7), neck=(8, 14), head=(2, 16), tail=(8, -18)), 72: dict(jaw=(-10,), **limp(), turn=(-8, -.5, 90), back=(0, -6.5), chest=(0, 7), neck=(8, 14), head=(2, 16), tail=(8, -18))},
}
