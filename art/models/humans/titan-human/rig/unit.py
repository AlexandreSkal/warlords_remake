"""Measures of the Titan of the Humans for the kit (art/models/humans/kit, T607). Metres at the size of a man, 1.75 m to the top of his helmet and 2.02 m with the
wings on it, facing -Y, T-pose; `size` makes him 6 m in the game."""
import numpy as np


def sash(x, y, z):
    """The two ends of the sash, before and behind him."""
    return (abs(x) < .135) & (z < 1.0) & (z > .34) & ((y < -.095) | (y > .115))


U = dict(
    wbc2='ATHX', stands=2, sheets={'w': 16, 'f': 16, 'd': 12}, size=3,          # frames of each WBC2 sheet
    name='TitanHuman', slug='titan-human', height=2.02, piece='sword', twist=90,
    # the sword: origin at its pommel, point +Z, its edge where the fingers point; both hands close round the grip
    hold=.285, tall=1.60,
    thumb=lambda c: c.y < -.022 and c.x < .880,
    hands=dict(r=dict(wrist=.770, knuckle=.872, mid=.050, r=.0230, slant=10, most=205, thumb=(0, 0), thumb_root=(.795, -.018), cuts=(.006, .040, .076), start=(.785, .820)),
               l=dict(wrist=.770, knuckle=.872, mid=.050, r=.0230, slant=10, most=205, thumb=(0, 0), thumb_root=(.795, -.018), cuts=(.006, .040, .076), start=(.785, .820))),
    over=dict(r=1.3, l=1.3), hollow=(.74, 1.0), face=(1.56, .11),
    joints=dict(knee=.520, ankle=.16, elbow=.500, wrist=.765, el=.495, wr=.780), leg_x=(.137, .36), broad=1.25, arm_top=1.56,
    trunk={'pelvis': (0, .015, .980), 'spine_01': (0, .012, 1.075), 'spine_02': (0, .010, 1.180), 'spine_03': (0, .020, 1.300), 'neck_01': (0, .040, 1.490), 'head': (0, .035, 1.560), 'clavicle_l': (.035, .025, 1.425), 'upperarm_l': (.215, .045, 1.400), 'thigh_l': (.130, .010, .925)},
    hem=.52, waist=1.0, trousers=lambda c: c[..., 0] < 0, slack=0, low_sleeve=1.2, sleeve_end=.40,
    legs=lambda x, y, z: (z < .97) & ~sash(x, y, z), fork=(.62, .06),
    single='cd', stretch=.13, flat=.56,                                                      # sheet d has one direction; he is broader than a man, with plates and wings: verify.py
)
