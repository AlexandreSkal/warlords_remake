"""Measures of the Moonguard for the kit of the Humans (art/models/humans/kit, T703). Metres, 1.90 m tall, 2.02 m with the wings of his helmet, facing -Y, T-pose."""

U = dict(
    wbc2='AEGX', stands=2, sheets={},                                         # captured motion: no frames of WBC2 to follow
    name='Moonguard', slug='moonguard', height=2.015, body=1.90, piece='bow', hand='l',
    hold=0, tall=.75, bow=dict(shelf=.070, brace=.108, quiver=((-.158, .245, 1.715), (.060, .235, 1.095))),
    worn=dict(helmet=dict(size=.390, pin=(.5, .5, 0), at=(0, .000, 1.625), wide=(1.04, 1.10, 1), bone='head'),
              quiver=dict(size=.70, long=1.01, pin=(.5, .5, .5), at=(-.040, .235, 1.385), turn=((180, 'Z'), (-19, 'Y')), bone={'spine_02': .3, 'spine_03': .7})),
    cut=lambda c: c.z > 1.665 and not (c.y < -.030 and abs(c.x) < .082),                 # hair and ears are in the helmet
    hidden=lambda c: c.z > 1.66,
    thumb=lambda c: c.y < -.018 and c.x < .850,
    hands=dict(l=dict(wrist=.762, knuckle=.862, mid=.026, r=.0230, slant=10, most=205, thumb=(0, 0), thumb_root=(.775, -.032), cuts=(.006, .036, .070), start=(.765, .800)),
               r=dict(wrist=.762, knuckle=.872, mid=.026, r=.0160, slant=6, most=140, thumb=(38, -30), thumb_root=(.775, -.032), cuts=(.006, .036), start=(.765, .800))),
    over=dict(l=1.25), hollow=(.66, 1.06), face=(1.62, .10),
    joints=dict(knee=.560, ankle=.17, elbow=.480, wrist=.745, el=.480, wr=.765), leg_x=(.04, .38),
    trunk={'pelvis': (0, .005, 1.030), 'spine_01': (0, .000, 1.130), 'spine_02': (0, .005, 1.240), 'spine_03': (0, .015, 1.355), 'neck_01': (0, .035, 1.590), 'head': (0, .010, 1.665), 'clavicle_l': (.035, .025, 1.500), 'upperarm_l': (.200, .040, 1.490), 'thigh_l': (.115, .005, .975)},
    hem=.74, waist=1.08, trousers=lambda c: c[..., 0] < 0, slack=0, low_sleeve=1.30, sleeve_end=.360, arm_top=1.66, pit=((1.25, 1.39), (.19, .24)),
    legs=lambda x, y, z: (z < .76) & ~((abs(x) < .060) & (y < -.115) & (z > .42)),
    fork=(.70, .05),
)
