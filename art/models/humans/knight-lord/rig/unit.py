"""Measures of the Knight Lord (AHEX) for the kit (T607). U: the rider on foot, 1.85 m to the top of his plume, facing -Y, T-pose. RIDE: his horse, 2.0 m to its ears (kit/ride.py)."""
U = dict(
    wbc2='AHEX', stands=2, sheets={'w': 13, 'a': 19, 'f': 19, 'd': 19},
    name='KnightLord', slug='knight-lord', height=1.85, piece='sword', twist=90, hold=.150, tall=1.12, other=dict(piece='shield', hold=.62, strap=(.560, .040, 1.430)),
    thumb=lambda c: c.y < -.004 and c.x < .800,
    hands=dict(r=dict(wrist=.685, knuckle=.785, mid=.052, r=.0190, slant=10, most=205, thumb=(0, 0), thumb_root=(.715, .002), cuts=(.006, .036, .068), start=(.705, .735)),
               l=dict(wrist=.685, knuckle=.785, mid=.052, r=.0190, slant=10, most=205, thumb=(0, 0), thumb_root=(.715, .002), cuts=(.006, .036, .068), start=(.705, .735))),
    over=dict(r=1.2, l=1.2), face=(1.46, .11),
    joints=dict(knee=.500, ankle=.16, elbow=.445, wrist=.670, el=.445, wr=.695), leg_x=(.06, .30), broad=1.08, arm_top=1.47,
    trunk={'pelvis': (0, .000, .950), 'spine_01': (0, -.005, 1.040), 'spine_02': (0, -.015, 1.145), 'spine_03': (0, 0, 1.260), 'neck_01': (0, .020, 1.430), 'head': (0, .010, 1.490), 'clavicle_l': (.030, .030, 1.370), 'upperarm_l': (.205, .040, 1.345), 'thigh_l': (.120, .005, .900)},
    hem=.66, waist=.98, trousers=lambda c: c[..., 0] < 0, slack=0, low_sleeve=1.2, sleeve_end=.40,
    legs=lambda x, y, z: (z < .80) & (((abs(x) - .115) ** 2 + (y - .0) ** 2) ** .5 < .112) | (z < .64), fork=(.70, .05),
)
RIDE = dict(
    name='KnightLord', seat=(.145, .690), knee=(.64, .60, -.48), shin=(.0, -.28, -.96),
    J=dict(pelvis=(0, .62, 1.18), spine_01=(0, .24, 1.16), spine_02=(0, -.17, 1.18), neck_01=(0, -.47, 1.36), head=(0, -.82, 1.72), tail_01=(0, .92, 1.26), tail_02=(0, 1.03, .87), tail_03=(0, 1.05, .54),
           upperarm=(.17, -.47, 1.15), lowerarm_l=(.19, -.41, .53), lowerarm_r=(.18, -.62, .53), hand_l=(.19, -.43, .15), hand_r=(.19, -.685, .15),
           thigh=(.17, .63, 1.14), calf_l=(.18, .67, .87), calf_r=(.18, .56, .87), foot_l=(.18, .775, .57), foot_r=(.18, .625, .57), ball_l=(.185, .785, .15), ball_r=(.185, .555, .15)),
    cloth=lambda x, y, z: (z > .80) & (z < 1.10) & ((abs(x) > .285) | (y < -.66) | ((y > .80) & (abs(x) > .02))),
)
