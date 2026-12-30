"""Measures of the Orc for the kit (art/models/humans/kit, T607), used with KIT_UNITS=art/models/orcs (T668). Metres, facing -Y, T-pose.

1.90 m in the T-pose; he stands 1.85 m tall, because he always stoops. The other bodies of the race start from this rig.
"""
import numpy as np


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def bare(rgb):
    """His skin is green; mail, leather and boots are grey or brown."""
    return (rgb[:, 1] > 1.04 * rgb[:, 0]) & (rgb[:, 1] > 1.4 * rgb[:, 2])


def swing(x, y, z):
    """Weights of the mail by place alone: it hangs from the belt and follows both thighs, mixed over the middle."""
    t = ramp(-z, -1.05, -.78) * .97; r = ramp(x, -.13, .13); return dict(pelvis=1 - t, thigh_l=t * r, thigh_r=t * (1 - r))


HAND = dict(wrist=.745, knuckle=.842, mid=.008, r=.0190, slant=8, most=200, thumb=(0, 0), thumb_root=(.775, -.056), cuts=(.006, .038, .072), start=(.770, .800))
U = dict(
    wbc2='AOIX', stands=2, sheets={'w': 16, 'f': 16, 'd': 16},                   # frames of each WBC2 sheet
    name='Orc', slug='orc', height=1.90, piece='sword',
    fit={'sword': (.92, (0, 0, -.5))},                                          # the light sword is 1 long: metres and origin, its pommel
    hold=.096, tall=.92, twist=90,
    thumb=lambda c: c.y < -.054 and c.x < .870,
    hands=dict(r=HAND, l=dict(HAND, cuts=(.018, .058))), over=dict(r=1.35, l=1.25), thumb_at=.034, hollow=(.84, 1.04), fold=(.34, .0235), face=(1.58, .11),
    joints=dict(knee=.590, ankle=.17, elbow=.495, wrist=.730, el=.495, wr=.750), leg_x=(.04, .42), broad=1.35, arm_top=1.66, pit=((1.25, 1.42), (.23, .26)),
    trunk={'pelvis': (0, .010, 1.010), 'spine_01': (0, .010, 1.105), 'spine_02': (0, .010, 1.220), 'spine_03': (0, .025, 1.350), 'neck_01': (0, .050, 1.530), 'head': (0, .015, 1.620), 'clavicle_l': (.040, .030, 1.495), 'upperarm_l': (.250, .050, 1.480), 'thigh_l': (.150, .015, .975)},
    hem=.80, waist=1.07, trousers=lambda c: c[..., 0] < 0, slack=0, low_sleeve=1.33, sleeve_end=.33, tint=True,
    legs=lambda x, y, z, rgb: (z < .60) | ((z < 1.02) & bare(rgb)),
    stretch=.19,
    ball=.07, flat=.62,                                                         # the round guard keeps the sword off the ground; a belly this thick lies higher
    rigid=[(lambda x, y, z, rgb: (z > .60) & (z < 1.06) & ~bare(rgb), swing)],
)
