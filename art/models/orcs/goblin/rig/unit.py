"""Measures of the Goblin for the kit (art/models/humans/kit, T607), used with KIT_UNITS=art/models/orcs (T669). Facing -Y, T-pose.

The kit knows people of about 1.8 m, so he is built 1.80 m tall and drawn at `size` .75 in the game: 1.35 m, as the guide of the race says.
All measures here are those of the 1.80 m."""


def green(rgb):
    """His skin; the leather is far redder."""
    return rgb[:, 1] > .88 * rgb[:, 0]


def throat(y, z):
    """Weights under the chin: more of the head the nearer to the jaw, more of the chest the lower."""
    t, s = ((-.035 - y) / .110).clip(0, 1), ((1.445 - z) / .070).clip(0, 1); return {'head': t * (1 - s), 'neck_01': (1 - t) * (1 - s), 'spine_03': s}


U = dict(
    wbc2='AOSX', stands=2, sheets={'w': 16, 'f': 16, 'a': 16, 'd': 16}, size=.75, flat=.55,   # frames of each WBC2 sheet; lying on his face his big head is higher than the .50 m of others
    name='Goblin', slug='goblin', height=1.80, piece='club',
    fit={'club': (.90, (0, 0, -.5))}, hold=.15, tall=.90,                        # metres and origin of the light club: its foot
    thumb=lambda c: c.y < .014 and c.x < .812,
    hands=dict(r=dict(wrist=.690, knuckle=.812, mid=.090, r=.0230, slant=6, most=215, thumb=(0, 0), thumb_root=(.712, .020), cuts=(.012, .058), start=(.700, .735)),
               l=dict(wrist=.690, knuckle=.812, mid=.090, r=.0300, slant=6, most=150, thumb=(0, 0), thumb_root=(.712, .020), cuts=(.020, .062), start=(.700, .735))),
    over=dict(r=1.2), hollow=(.72, 1.0), fold=(1.30, .0165), face=(1.46, .15),
    joints=dict(knee=.555, ankle=.17, elbow=.450, wrist=.655, el=.450, wr=.670), leg_x=(.04, .38), arm_top=1.53, broad=1.1, slice=.04,
    trunk={'pelvis': (0, .075, .965), 'spine_01': (0, .070, 1.060), 'spine_02': (0, .070, 1.170), 'spine_03': (0, .080, 1.295), 'neck_01': (0, .070, 1.455), 'head': (0, .015, 1.530), 'clavicle_l': (.035, .080, 1.415), 'upperarm_l': (.225, .105, 1.410), 'thigh_l': (.130, .075, .920)},
    hem=.70, waist=.97, trousers=lambda c: c[..., 0] < 0, slack=0, low_sleeve=1.33, sleeve_end=.28, tint=True,
    legs=lambda x, y, z, rgb: (z < .70) | ((z < 1.0) & green(rgb)),
    rigid=[(lambda x, y, z, rgb: (abs(x) < .16) & (y < -.142) & (z > 1.40), 'head'),                        # the long jaw hangs before the chest
           (lambda x, y, z, rgb: (abs(x) < .075) & (y > -.142) & (y < -.045) & (z > 1.375) & (z < 1.475), lambda x, y, z: throat(y, z)),   # shares the way between chest and jaw when he lifts his head
           (lambda x, y, z, rgb: (abs(x) > .10) & (z > 1.535), 'head')],                                    # ears
)
