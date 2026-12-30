"""Measures of the Reaver for the kit (art/models/humans/kit, T607), used with KIT_UNITS=art/models/barbarians (T643). Metres, 1.90 m tall, facing -Y, T-pose."""


def blue(rgb):
    """His trousers; skirt, belt and the wraps round the trousers are brown."""
    return rgb[:, 2] > .85 * rgb[:, 0]


def hair(x, y, z, rgb):
    """The mane down to the shoulders: near black, all of it goes with the head."""
    return (z > 1.40) & (abs(x) < .27) & (rgb.max(1) < .27)


U = dict(
    wbc2='ABGX', stands=2, sheets={'w': 20, 'f': 18, 'a': 18, 'c': 37, 'd': 17},          # frames of each WBC2 sheet
    name='Reaver', slug='reaver', height=1.90, piece='axe',
    # the axe comes 1 long: metres and origin, the ball at its foot. Two hands: the right one under the blade, the left one slides on the shaft.
    fit={'axe': (1.95, (0, 0, -.5))}, hold=.95, tall=1.95, twist=90,
    thumb=lambda c: c.y < -.088 and c.x < .785,
    hands=dict(r=dict(wrist=.690, knuckle=.758, mid=-.030, r=.0225, slant=8, most=215, thumb=(0, 0), thumb_root=(.707, -.090), cuts=(.006, .044, .082), start=(.700, .730)),
               l=dict(wrist=.690, knuckle=.758, mid=-.030, r=.0225, slant=8, most=215, thumb=(0, 0), thumb_root=(.707, -.090), cuts=(.006, .044, .082), start=(.700, .730))),
    over=dict(r=1.5, l=1.5), hollow=(.84, 1.10), fold=(1.12, .030), face=(1.54, .10),
    joints=dict(knee=.600, ankle=.17, elbow=.455, wrist=.690, el=.455, wr=.700), leg_x=(.04, .42), slice=.055, broad=1.2, arm_top=1.56,
    trunk={'pelvis': (0, -.005, 1.010), 'spine_01': (0, -.015, 1.110), 'spine_02': (0, -.015, 1.215), 'spine_03': (0, -.005, 1.330), 'neck_01': (0, .020, 1.490), 'head': (0, .012, 1.575), 'clavicle_l': (.035, 0, 1.445), 'upperarm_l': (.215, .035, 1.430), 'thigh_l': (.130, 0, .970)},
    hem=.86, waist=1.10, trousers=lambda c: c[..., 0] < 0, slack=0, low_sleeve=1.33, sleeve_end=.33, tint=True,
    legs=lambda x, y, z, rgb: (z < .80) | ((z < 1.0) & blue(rgb)),
    ball=.14,                                                                   # half the spiked ball at the foot of the axe: lying down, the shaft is that high there
    stretch=.17,                                                                # long strides and a deep stoop
    rigid=[(hair, 'head')],
)
