"""Measures of the White Mage for the kit of the Humans (art/models/humans/kit, T607). Metres, 1.75 m tall, facing -Y, T-pose, bare hands.
Red and Black Mage are the same man in other cloth and take this file."""
import numpy as np

grey = lambda c: (c.min(-1) > .36) & (np.ptp(c, axis=-1) < .085)                  # hair and beard; the wool of the robe is warmer
blue = lambda c: c[..., 2] > c[..., 0] * 1.2


def ease(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def shoulder(side):
    """Leather collar and shoulder piece: the chest at the neck, the upper arm at the tip."""
    q = 'l' if side > 0 else 'r'

    def share(x, y, z): d = x * side; c, a = ease(d, .06, .15), .80 * ease(d, .11, .27); return {'spine_03': 1 - c, 'clavicle_' + q: c - a, 'upperarm_' + q: a}
    return lambda x, y, z, c: ~grey(c) & (z < 1.56) & (((x * side > .10) & (x * side <= .26) & (z > 1.35)) | (blue(c) & (x * side > .12) & (x * side < .40) & (z > 1.35))), share


U = dict(
    wbc2='AHGW', stands=2, sheets={'w': 20, 'f': 19, 'a': 21, 'd': 27, 'c': 37},          # frames of each WBC2 sheet
    name='WhiteMage', slug='white-mage', height=1.75, piece=None, robe=.72,
    thumb=lambda c: c.y < -.045 and c.x < .760,
    hands={q: dict(wrist=.700, knuckle=.765, mid=.020, r=.080, slant=6, most=32, thumb=(0, 0), thumb_root=(.690, -.040), cuts=(.020,), start=(.690, .720)) for q in 'lr'},
    over={}, hollow=(.60, 1.00), face=(1.50, .10),
    joints=dict(knee=.490, ankle=.17, elbow=.440, wrist=.665, el=.435, wr=.685),
    trunk={'pelvis': (0, -.020, .950), 'spine_01': (0, -.022, 1.045), 'spine_02': (0, -.020, 1.150), 'spine_03': (0, -.005, 1.265), 'neck_01': (0, .015, 1.420), 'head': (0, .005, 1.500), 'clavicle_l': (.030, .005, 1.375), 'upperarm_l': (.180, .020, 1.340), 'thigh_l': (.095, -.010, .895)},
    hem=.62, waist=1.000, trousers=lambda c: c[..., 0] > c[..., 2] * 1.15, slack=.20, low_sleeve=1.27, sleeve_end=.470,
    legs=lambda x, y, z, c: (z < .135) | ((z < .90) & (c[:, 0] < .40)),
    dim=.62, lining=.060, fork=(.48, .075),
    rigid=[shoulder(1), shoulder(-1),
           (lambda x, y, z, c: grey(c) & (z > 1.24) & (abs(x) < .11) & (y < -.07), lambda x, y, z: {'head': ease(z, 1.33, 1.44), 'spine_03': 1 - ease(z, 1.33, 1.44)}),
           (lambda x, y, z, c: grey(c) & (z > 1.24) & (abs(x) < .17) & (y > .03), lambda x, y, z: {'head': .3 + .7 * ease(z, 1.32, 1.50), 'spine_03': .7 - .7 * ease(z, 1.32, 1.50)})],
)
