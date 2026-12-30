"""Measures of the Longbow for the kit of the Humans (art/models/humans/kit, T703). Metres, 1.88 m tall, facing -Y, T-pose."""

U = dict(
    wbc2='AEAX', stands=2, sheets={},                                         # captured motion: no frames of WBC2 to follow
    name='Longbow', slug='longbow', height=1.88, piece='bow', hand='l',
    # the bow: origin at the hand, upper end +Z, its back +X (units/make_bow.py); the arrow waits in the quiver from its mouth to its foot
    hold=0, tall=.86, bow=dict(shelf=.070, brace=.187, quiver=((-.158, .225, 1.700), (.060, .215, 1.080))),
    worn=dict(quiver=dict(size=.70, long=1.01, pin=(.5, .5, .5), at=(-.040, .215, 1.370), turn=((180, 'Z'), (-19, 'Y')), bone={'spine_02': .3, 'spine_03': .7})),
    thumb=lambda c: c.y < -.018 and c.x < .755,
    hands=dict(l=dict(wrist=.670, knuckle=.755, mid=.022, r=.0230, slant=10, most=205, thumb=(0, 0), thumb_root=(.690, -.035), cuts=(.006, .034, .062), start=(.680, .710)),
               r=dict(wrist=.670, knuckle=.762, mid=.022, r=.0160, slant=6, most=140, thumb=(38, -30), thumb_root=(.690, -.035), cuts=(.006, .034), start=(.680, .710))),
    over=dict(l=1.25), hollow=(.66, 1.06), face=(1.62, .10),
    joints=dict(knee=.560, ankle=.17, elbow=.440, wrist=.655, el=.440, wr=.672), leg_x=(.04, .36),
    trunk={'pelvis': (0, .005, 1.020), 'spine_01': (0, .005, 1.120), 'spine_02': (0, .008, 1.230), 'spine_03': (0, .020, 1.345), 'neck_01': (0, .040, 1.560), 'head': (0, .020, 1.640), 'clavicle_l': (.035, .020, 1.480), 'upperarm_l': (.190, .040, 1.465), 'thigh_l': (.110, .005, .970)},
    hem=.68, waist=1.07, trousers=lambda c: c[..., 0] > c[..., 2] * 1.5, slack=0, low_sleeve=1.30, sleeve_end=.360, arm_top=1.64, pit=((1.24, 1.38), (.18, .23)),
)
