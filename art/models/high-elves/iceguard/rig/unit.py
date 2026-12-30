"""Measures of the Iceguard for the kit of the Humans (art/models/humans/kit, T703). Metres, 1.85 m tall, facing -Y, T-pose."""

U = dict(
    wbc2='AEIX', stands=2, sheets={},                                         # captured motion: no frames of WBC2 to follow
    name='Iceguard', slug='iceguard', height=1.85, piece='spear',
    # the spear comes 1 long with its middle at 0: origin at its foot, point +Z, flat side +X; `hold` is where the right hand closes
    fit=dict(spear=(2.35, (0, 0, -.5))), hold=.90, tall=2.35,
    thumb=lambda c: c.y < -.022 and c.x < .800,
    hands=dict(r=dict(wrist=.735, knuckle=.818, mid=.012, r=.0200, slant=12, most=205, thumb=(0, 0), thumb_root=(.740, -.042), cuts=(.006, .036, .068), start=(.735, .765)),
               l=dict(wrist=.735, knuckle=.818, mid=.012, r=.0240, slant=10, most=185, thumb=(48, -14), thumb_root=(.740, -.042), cuts=(.008, .042), start=(.735, .765))),
    over=dict(r=1.35), hollow=(.66, 1.05), face=(1.60, .10),
    joints=dict(knee=.545, ankle=.17, elbow=.470, wrist=.720, el=.470, wr=.738), leg_x=(.04, .36),
    trunk={'pelvis': (0, .010, 1.000), 'spine_01': (0, .005, 1.100), 'spine_02': (0, .005, 1.210), 'spine_03': (0, .020, 1.325), 'neck_01': (0, .035, 1.530), 'head': (0, .015, 1.610), 'clavicle_l': (.035, .020, 1.460), 'upperarm_l': (.190, .040, 1.450), 'thigh_l': (.105, .005, .950)},
    hem=.60, waist=1.06, trousers=lambda c: c[..., 0] < 0, slack=0, low_sleeve=1.28, sleeve_end=.360, arm_top=1.62, pit=((1.22, 1.36), (.18, .23)),
    # breeches and boots; the brown flap before and behind him and the blue ends at his sides are cloth
    legs=lambda x, y, z: (z < .92) & ~((abs(x) < .125) & (z > .55) & ((y < -.105) | (y > .135))),
    fork=(.70, .05), fold=(.60, .010),
)
