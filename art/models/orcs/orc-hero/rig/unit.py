"""Measures of the Hero of the Orcs for the kit (art/models/humans/kit, T607), used with KIT_UNITS=art/models/orcs (T702). Metres, facing -Y, T-pose.

2.00 m with the lock of hair, 1.86 m to the top of the cap; the rig of the Orc (T668), wider. Sword in his right hand, standard in his left one.
"""
import numpy as np


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def bare(rgb):
    """His skin is green; mail, leather and boots are grey or brown."""
    return (rgb[:, 1] > 1.04 * rgb[:, 0]) & (rgb[:, 1] > 1.4 * rgb[:, 2])


def swing(x, y, z):
    """Weights of mail and belly plates by place alone: they hang from the belt and follow both thighs, mixed over the middle."""
    t = ramp(-z, -1.02, -.72) * .97; r = ramp(x, -.13, .13); return dict(pelvis=1 - t, thigh_l=t * r, thigh_r=t * (1 - r))


HAND = dict(wrist=.830, knuckle=.925, mid=.036, r=.0190, slant=8, most=200, thumb=(0, 0), thumb_root=(.850, -.050), cuts=(.006, .038, .072), start=(.845, .875))
U = dict(
    wbc2='AOHX', stands=1, sheets={'w': 18, 'f': 28, 'a': 16, 'd': 18, 'c': 36},   # frames of each WBC2 sheet
    name='OrcHero', slug='orc-hero', height=2.00, piece='sword',
    fit={'sword': (.98, (0, 0, -.5))},                                          # the light sword is 1 long: metres and origin, its pommel
    hold=.110, tall=.98, twist=90, other=dict(piece='standard', hold=1.08, tall=2.20),
    thumb=lambda c: c.y < -.050 and c.x < .905,
    hands=dict(r=HAND, l=dict(HAND, r=.0300)), over=dict(r=1.35, l=1.30), thumb_at=.034, hollow=(.84, 1.04), fold=(.34, .0235), face=(1.68, .11),
    joints=dict(knee=.600, ankle=.17, elbow=.555, wrist=.820, el=.555, wr=.835), leg_x=(.04, .42), broad=1.35, arm_top=1.67, pit=((1.25, 1.42), (.24, .27)),
    trunk={'pelvis': (0, .010, .990), 'spine_01': (0, .010, 1.090), 'spine_02': (0, .010, 1.210), 'spine_03': (0, .025, 1.350), 'neck_01': (0, .040, 1.570), 'head': (0, .015, 1.670), 'clavicle_l': (.040, .030, 1.500), 'upperarm_l': (.275, .055, 1.490), 'thigh_l': (.165, .015, .960)},
    hem=.74, waist=1.05, trousers=lambda c: c[..., 0] < 0, slack=0, low_sleeve=1.33, sleeve_end=.36, tint=True,
    legs=lambda x, y, z, rgb: (z < .60) | ((z < .98) & bare(rgb)),
    stretch=.19, ball=.07, flat=.62,
    rigid=[(lambda x, y, z, rgb: (z > .60) & (z < 1.03) & ~bare(rgb), swing)],
)
