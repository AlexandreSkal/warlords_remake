"""Measures of the Mercenary (AHCX) for the kit (T607). U: the rider on foot, 1.85 m to the top of his plume, facing -Y, T-pose. RIDE: his horse, 2.0 m to its ears (kit/ride.py)."""
import numpy as np


def cloak(x, y, z):
    """The long cloak behind him, below the shoulders."""
    a = abs(x); high = (y > .125) | ((a > .16) & (y > 0) & ((a / .24) ** 2 + ((y + .05) / .165) ** 2 > 1.1)); low = (y > 0) & (np.hypot(a - .17, y + .03) > .1)
    return (z < 1.32) & np.where(z > .68, high, low)


U = dict(
    wbc2='AHCX', stands=2, sheets={'w': 16, 'f': 19, 'd': 19},
    name='Mercenary', slug='mercenary', height=1.85, piece='sword', twist=90, hold=.140, tall=1.05,
    thumb=lambda c: c.y < -.050 and c.x < .790,
    hands=dict(r=dict(wrist=.660, knuckle=.752, mid=-.010, r=.0180, slant=10, most=205, thumb=(0, 0), thumb_root=(.690, -.045), cuts=(.006, .034, .064), start=(.675, .705)),
               l=dict(wrist=.660, knuckle=.752, mid=-.010, r=.0180, slant=10, most=205, thumb=(0, 0), thumb_root=(.690, -.045), cuts=(.006, .034, .064), start=(.675, .705))),
    over=dict(r=1.2, l=1.2), face=(1.52, .11), cloak=cloak,
    joints=dict(knee=.490, ankle=.16, elbow=.430, wrist=.650, el=.430, wr=.672), leg_x=(.06, .30), arm_top=1.47,
    trunk={'pelvis': (0, -.040, .950), 'spine_01': (0, -.045, 1.040), 'spine_02': (0, -.045, 1.145), 'spine_03': (0, -.030, 1.260), 'neck_01': (0, 0, 1.470), 'head': (0, -.005, 1.540), 'clavicle_l': (.030, -.010, 1.390), 'upperarm_l': (.195, -.005, 1.365), 'thigh_l': (.125, -.035, .900)},
    hem=.72, waist=.95, trousers=lambda c: c[..., 0] < 0, slack=.15, low_sleeve=1.29, sleeve_end=.40,
    legs=lambda x, y, z: (z < .86) & ~cloak(x, y, z) & (np.hypot(abs(x) - .10, y + .045) < .118) | (z < .70) & ~cloak(x, y, z),
)
RIDE = dict(
    name='Mercenary', seat=(.175, .625), knee=(.62, .60, -.50), shin=(-.02, -.28, -.96),
    drop=('r_hand_l',), cape=dict(is_=cloak, top=1.20, length=.86, path=[(.30, 1.825), (.41, 1.70), (.49, 1.57), (.60, 1.47)]),
    J=dict(pelvis=(0, .66, 1.18), spine_01=(0, .25, 1.16), spine_02=(0, -.15, 1.18), neck_01=(0, -.45, 1.35), head=(0, -.84, 1.72), tail_01=(0, .95, 1.22), tail_02=(0, 1.05, .85), tail_03=(0, 1.06, .50),
           upperarm=(.14, -.37, 1.15), lowerarm_l=(.11, -.42, .53), lowerarm_r=(.11, -.285, .53), hand_l=(.12, -.455, .15), hand_r=(.12, -.26, .15),
           thigh=(.15, .65, 1.14), calf_l=(.16, .65, .87), calf_r=(.16, .56, .87), foot_l=(.15, .84, .57), foot_r=(.15, .67, .57), ball_l=(.155, .84, .15), ball_r=(.155, .60, .15)),
    cloth=lambda x, y, z: (z > .52) & (z < 1.25) & ((abs(x) > .235) & (y < .1) | (y < -.575)),
)
