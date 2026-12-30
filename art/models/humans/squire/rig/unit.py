"""Measures of the Squire for the kit of the Humans (art/models/humans/kit, T607). Metres, 1.70 m tall with the plume, facing -Y, T-pose."""
import numpy as np


def quiver(x, y, z):
    """The quiver with its arrows on his back: near the line from its mouth to its foot."""
    a, b = np.array((-.150, 1.440)), np.array((.036, 1.030)); d = (b - a) / np.linalg.norm(b - a); q = np.stack([x, z], -1) - a; along = q @ d
    feathers = (z > 1.352) & (x < -.095) & (x > -.30)
    return feathers | (y > .088) & (along > -.12) & (along < .47) & (abs(q @ np.array((-d[1], d[0]))) < .062) & ((y > .118) | (z > 1.36))


U = dict(
    wbc2='AHMX', stands=2, sheets={'w': 20, 'f': 19, 'a': 19, 'd': 19},          # frames of each WBC2 sheet
    name='Squire', slug='squire', height=1.70, piece='bow', hand='l',
    # the bow: origin at the hand, upper end +Z, its back +X; the arrow waits in the quiver from its mouth to its foot
    hold=0, tall=.63, bow=dict(shelf=.070, brace=.165, quiver=((-.182, .128, 1.500), (.036, .135, 1.030))),
    thumb=lambda c: c.y < -.020 and c.x < .712,
    hands=dict(l=dict(wrist=.625, knuckle=.705, mid=.030, r=.0195, slant=10, most=205, thumb=(0, 0), thumb_root=(.645, -.018), cuts=(.006, .034, .062), start=(.636, .664)),
               r=dict(wrist=.625, knuckle=.712, mid=.030, r=.0150, slant=6, most=140, thumb=(38, -30), thumb_root=(.645, -.018), cuts=(.006, .034), start=(.636, .664))),
    over=dict(l=1.25), hollow=(.74, .97), face=(1.38, .085),
    joints=dict(knee=.475, ankle=.16, elbow=.400, wrist=.600, el=.400, wr=.622),
    trunk={'pelvis': (0, .000, .905), 'spine_01': (0, .000, 1.000), 'spine_02': (0, .004, 1.100), 'spine_03': (0, .012, 1.205), 'neck_01': (0, .030, 1.345), 'head': (0, .018, 1.415), 'clavicle_l': (.030, .010, 1.300), 'upperarm_l': (.165, .030, 1.262), 'thigh_l': (.105, .000, .860)},
    hem=.82, waist=.965, trousers=lambda c: c[..., 2] > c[..., 0], slack=0, low_sleeve=1.18, sleeve_end=.370,
    legs=lambda x, y, z: (z < .80) & ~((abs(x) < .085) & (z > .58) & ((y < -.108) | (y > .112))),
    fork=(.58, .05),
    rigid=[(quiver, {'spine_02': .5, 'spine_03': .5})],
)
