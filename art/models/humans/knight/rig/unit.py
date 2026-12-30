"""Measures of the Knight (AHDX) for the kit (T607). U: the rider on foot, 1.85 m to the top of his plume, facing -Y, T-pose. RIDE: his horse, 2.0 m to its ears (kit/ride.py)."""
U = dict(
    wbc2='AHDX', stands=2, sheets={'w': 13, 'a': 19, 'f': 19, 'd': 19},
    name='Knight', slug='knight', height=1.85, piece='sword', twist=90, hold=.150, tall=1.12, other=dict(piece='shield', hold=.62, strap=(.545, -.005, 1.425)),
    thumb=lambda c: c.y < -.058 and c.x < .785,
    hands=dict(r=dict(wrist=.655, knuckle=.765, mid=.010, r=.0190, slant=10, most=205, thumb=(0, 0), thumb_root=(.690, -.050), cuts=(.006, .036, .068), start=(.680, .710)),
               l=dict(wrist=.655, knuckle=.765, mid=.010, r=.0190, slant=10, most=205, thumb=(0, 0), thumb_root=(.690, -.050), cuts=(.006, .036, .068), start=(.680, .710))),
    over=dict(r=1.2, l=1.2), face=(1.46, .11),
    joints=dict(knee=.500, ankle=.16, elbow=.430, wrist=.640, el=.430, wr=.665), leg_x=(.06, .30), broad=1.08, arm_top=1.47,
    trunk={'pelvis': (0, -.030, .950), 'spine_01': (0, -.035, 1.040), 'spine_02': (0, -.045, 1.145), 'spine_03': (0, -.035, 1.260), 'neck_01': (0, -.010, 1.430), 'head': (0, -.020, 1.490), 'clavicle_l': (.030, -.010, 1.370), 'upperarm_l': (.200, -.005, 1.340), 'thigh_l': (.120, -.030, .900)},
    hem=.86, waist=.95, trousers=lambda c: c[..., 0] < 0, slack=0, low_sleeve=1.2, sleeve_end=.40,
    legs=lambda x, y, z: (z < .87) & (y > -.150) & ~((z > .82) & (y > .066)), fork=(.70, .05),
)
RIDE = dict(
    name='Knight', seat=(.115, .655), knee=(.64, .60, -.48), shin=(.0, -.28, -.96),
    J=dict(pelvis=(0, .60, 1.18), spine_01=(0, .22, 1.16), spine_02=(0, -.17, 1.18), neck_01=(0, -.47, 1.35), head=(0, -.80, 1.74), tail_01=(0, .88, 1.24), tail_02=(0, .98, .85), tail_03=(0, 1.00, .52),
           upperarm=(.155, -.42, 1.15), lowerarm_l=(.15, -.49, .53), lowerarm_r=(.16, -.345, .53), hand_l=(.15, -.535, .15), hand_r=(.155, -.30, .15),
           thigh=(.17, .60, 1.14), calf_l=(.20, .60, .87), calf_r=(.20, .50, .87), foot_l=(.19, .725, .57), foot_r=(.195, .61, .57), ball_l=(.21, .74, .15), ball_r=(.21, .55, .15)),
    cloth=lambda x, y, z: (z > .66) & (z < 1.10) & ((abs(x) > .255) | (y < -.64) | ((y > .765) & (abs(x) > .02))),
)
