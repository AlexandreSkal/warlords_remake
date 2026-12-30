"""Measures of the Ogre for the kit (art/models/humans/kit, T607), used with KIT_UNITS=art/models/orcs (T678). Metres, facing -Y, T-pose.
He is rigged 1.80 m tall, for the bands of the kit; `size` in unreal/units/ogre.json makes him 2.6 m in the game. The club is in his LEFT
hand, as in WBC2. Short legs, a belly wider than his hips, no neck: started from the Giant (T674)."""
import numpy as np


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def blue(rgb, k=1.12):
    """Skin and cloth are blue, hide, rope and shoes are grey or brown."""
    return rgb[:, 2] > k * rgb[:, 0]


def legs(x, y, z, rgb):
    """Breeches, shins and shoes; the hem of the tunic hangs before and behind them."""
    return (z < .56) | ((z < .86) & blue(rgb))


def tunic(x, y, z, rgb):
    return (z > .56) & (z < .96) & ~blue(rgb) & (abs(x) < .50)


def swing(x, y, z):
    """Weights of the hem by place alone: from the rope down it follows both thighs, mixed over the middle."""
    t = ramp(-z, -.90, -.64) * .90; r = ramp(x, -.15, .15); return dict(pelvis=1 - t, thigh_l=t * r, thigh_r=t * (1 - r))


def barrel(x, y, z):
    """Belly and sides, wider than where the kit starts his arms. The belly with its rope is one firm mass between two wide bends, or it folds through
    itself when he stoops. Only the armpit follows the arm a little."""
    a = abs(x); up = [ramp(z, .86, 1.04), .5 * ramp(z, .88, 1.08) + .5 * ramp(z, 1.04, 1.26), ramp(z, 1.06, 1.36)]; t = .45 * ramp(z, 1.18, 1.34) * ramp(a, .24, .34); left = (x > 0) * 1.
    return dict(pelvis=1 - up[0], spine_01=up[0] - up[1], spine_02=up[1] - up[2], spine_03=up[2] * (1 - t), upperarm_l=up[2] * t * left, upperarm_r=up[2] * t * (1 - left))


def pit(x, y, z):
    """The skin of the armpit goes from the chest over to the arm."""
    t = ramp(abs(x), .27, .43) * (.5 + .5 * ramp(z, 1.20, 1.40)); left = (x > 0) * 1.; return dict(spine_03=1 - t, upperarm_l=t * left, upperarm_r=t * (1 - left))


def cap(x, y, z, rgb):
    """The blue cloth over the shoulders, with the ends that hang before and behind the armpit."""
    return (z > 1.06) & (z < 1.62) & (abs(x) > .235) & (abs(x) < .50) & (rgb[:, 2] > 1.48 * rgb[:, 0])


def drape(x, y, z):
    """On the shoulder it goes with the arm, the hanging ends stay with the chest; behind, where he lies on it, more so."""
    t = (.18 + .67 * ramp(abs(x), .26, .44)) * (.35 + .65 * ramp(z, 1.16, 1.40)) * (1 - .35 * ramp(y, .12, .27)); left = (x > 0) * 1.; b = .5 * (1 - ramp(y, .12, .27)); c = (1 - t) * b
    cloth = dict(spine_03=(1 - t) * (1 - b), clavicle_l=c * left, upperarm_l=t * left, clavicle_r=c * (1 - left), upperarm_r=t * (1 - left))
    k = .92 * ramp(z, 1.04, 1.46); body = barrel(x, y, z); return {n: cloth.get(n, 0) * k + body.get(n, 0) * (1 - k) for n in {*cloth, *body}}      # the free ends lie on the tunic and move as it does


def hair(x, y, z, rgb):
    """The mane down to the shoulders goes with the head."""
    return (z > 1.34) & (abs(x) < .27) & (rgb.max(1) < .27) & ~blue(rgb, 1.3)


HAND = dict(wrist=.880, knuckle=.928, mid=.085, r=.0335, slant=8, most=205, thumb=(0, 0), thumb_root=(.905, -.005), cuts=(.006, .055, .105), start=(.890, .920))
U = dict(
    wbc2='AOJX', stands=2, size=1.45, ball=.13, flat=.76, neck=.40, sheets={'w': 24, 'f': 16, 'a': 16, 'd': 16},          # frames of each WBC2 sheet
    name='Ogre', slug='ogre', height=1.80, piece='club', hand='l',
    fit={'club': (.92, (0, 0, -.5))}, hold=.155, tall=.92,                                # the club comes 1 long, its knob at the foot
    thumb=lambda c: c.y < .012 and c.x < 1.0,
    hands=dict(l=dict(HAND, finger=(1.357, .019)), r=dict(HAND, finger=(1.357, .019), r=.011, most=250, cuts=(.006, .050))),           # the right one is empty, a closed fist with the thumb over the fingers
    over=dict(r=1.35), under=dict(r=.036), round=dict(l=dict(stretch=3.3, along_at=.072, start=145)), hollow=(.50, .80), fold=(.40, .022), face=(1.44, .13),
    joints=dict(knee=.470, ankle=.13, elbow=.600, wrist=.860, el=.600, wr=.880), leg_x=(.08, .45), slice=.045, broad=1.55, arm_top=1.60,
    trunk={'pelvis': (0, .030, .800), 'spine_01': (0, .040, .900), 'spine_02': (0, .050, 1.030), 'spine_03': (0, .070, 1.180), 'neck_01': (0, .070, 1.390), 'head': (0, .030, 1.480), 'clavicle_l': (.060, .080, 1.370), 'upperarm_l': (.320, .095, 1.385), 'thigh_l': (.190, .040, .750)},
    hem=.62, waist=.860, trousers=lambda c: c[..., 0] < 0, slack=0, low_sleeve=1.15, sleeve_end=.33, tint=True, legs=legs,
    stretch=.25,
    rigid=[(tunic, swing), (lambda x, y, z, rgb: (z > .86) & (z < 1.32) & (abs(x) < .43) & ~((abs(x) > .33) & blue(rgb)), barrel),
           (lambda x, y, z, rgb: (z > 1.12) & (z < 1.38) & (abs(x) > .27) & (abs(x) < .43) & blue(rgb) & ~cap(x, y, z, rgb), pit), (cap, drape), (hair, 'head'), (lambda x, y, z, rgb: z > 1.60, 'head')],
)
