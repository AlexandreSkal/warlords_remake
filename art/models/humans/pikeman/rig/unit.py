"""Measures of the Pikeman for the kit of the Humans (art/models/humans/kit, T607). Metres, 1.70 m tall, facing -Y, T-pose."""
U = dict(
    wbc2='AHIX', stands=2, sheets={'w': 23, 'f': 19, 'a': 19, 'd': 19},          # frames of each WBC2 sheet
    name='Pikeman', slug='pikeman', height=1.70, piece='pike',
    # the pike: origin at its foot, blade +Z, flat side +X; `hold` is where the right hand closes
    hold=.93, tall=2.60,
    thumb=lambda c: c.y < -.014 and c.x < .748,
    hands=dict(r=dict(wrist=.650, knuckle=.752, mid=.052, r=.0205, slant=12, most=205, thumb=(0, 0), thumb_root=(.680, -.014), cuts=(.006, .036, .068), start=(.672, .702)),
               l=dict(wrist=.650, knuckle=.752, mid=.052, r=.0250, slant=10, most=185, thumb=(48, -14), thumb_root=(.680, -.014), cuts=(.008, .042), start=(.672, .702))),
    over=dict(r=1.35), hollow=(.74, .97), fold=(.60, .0155), face=(1.44, .10),
    joints=dict(knee=.475, ankle=.16, elbow=.430, wrist=.650, el=.425, wr=.665),
    trunk={'pelvis': (0, .010, .930), 'spine_01': (0, .008, 1.025), 'spine_02': (0, .006, 1.130), 'spine_03': (0, .012, 1.245), 'neck_01': (0, .034, 1.400), 'head': (0, .026, 1.480), 'clavicle_l': (.030, .010, 1.345), 'upperarm_l': (.180, .030, 1.310), 'thigh_l': (.098, .008, .880)},
    hem=.755, waist=.985, trousers=lambda c: c[..., 0] > c[..., 2] * 1.15, slack=.25, low_sleeve=1.235, sleeve_end=.455,
)
