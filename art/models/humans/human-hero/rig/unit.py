"""Measures of the Hero of the Humans for the kit (art/models/humans/kit, T607). Metres, 1.83 m tall with the plume, facing -Y, T-pose."""


def cloak(x, y, z):
    """The short cloak on his back, below the shoulders."""
    return (y > .088) & (z < 1.30) & (z > .70)


def bib(x, y, z):
    """The end of the blue sash that hangs before him."""
    return (abs(x) < .075) & (z < .98) & (y < -.10)


U = dict(
    wbc2='AHHX', stands=2, sheets={'w': 26, 'f': 23, 'a': 28, 'd': 17, 'c': 37},  # frames of each WBC2 sheet
    name='HumanHero', slug='human-hero', height=1.83, piece='sword', twist=90,
    # the sword: origin at its pommel, its edge where the fingers point; the standard in his left hand: origin at its foot, the lion where the fingers point
    hold=.150, tall=1.10, other=dict(piece='standard', hold=1.05, tall=2.86),
    thumb=lambda c: c.y < -.022 and c.x < .785,
    hands=dict(r=dict(wrist=.675, knuckle=.780, mid=.040, r=.0190, slant=10, most=205, thumb=(0, 0), thumb_root=(.710, -.018), cuts=(.006, .036, .068), start=(.695, .730)),
               l=dict(wrist=.675, knuckle=.780, mid=.040, r=.0260, slant=8, most=205, thumb=(0, 0), thumb_root=(.710, -.018), cuts=(.006, .036, .068), start=(.695, .730))),
    over=dict(r=1.3, l=1.3), hollow=(.66, .98), face=(1.50, .10),
    joints=dict(knee=.480, ankle=.16, elbow=.440, wrist=.665, el=.440, wr=.690), leg_x=(.04, .32), broad=1.12, arm_top=1.50,
    trunk={'pelvis': (0, .010, .950), 'spine_01': (0, .008, 1.040), 'spine_02': (0, .006, 1.145), 'spine_03': (0, .015, 1.260), 'neck_01': (0, .030, 1.440), 'head': (0, .025, 1.515), 'clavicle_l': (.030, .015, 1.380), 'upperarm_l': (.195, .035, 1.345), 'thigh_l': (.115, .005, .900)},
    hem=.64, waist=1.0, trousers=lambda c: c[..., 0] < 0, slack=.15, low_sleeve=1.27, sleeve_end=.405,
    legs=lambda x, y, z: (z < .635) & ~((abs(x) < .075) & (y < -.095) & (z > .44)),
    fork=(.58, .05), stretch=.135,                                               # the cloak on his back when he lies: verify.py
)
