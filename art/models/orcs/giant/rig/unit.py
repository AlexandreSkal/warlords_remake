"""Measures of the Giant for the kit (art/models/humans/kit, T607), used with KIT_UNITS=art/models/orcs (T674). Metres, facing -Y, T-pose.
He is rigged at the size of a man, 1.85 m to the top of his cap and 2.009 m to the tips of the horns, for the bands of the kit; `size` in
unreal/units/giant.json makes him 3.8 m tall in the game. The mace is in his LEFT hand, as in WBC2."""
import numpy as np


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def flap(x, y, z):
    """The mail before and behind him."""
    return (abs(x) < .24) & ((y < -.130) | (y > .185)) & (z > .55)


def rags(x, y, z, rgb):
    """The torn hem at his sides: mail and blue cloth, not the green skin."""
    return (z > .74) & ((rgb[:, 1] < 1.12 * rgb[:, 2]) | (rgb.max(1) < .22))


def legs(x, y, z, rgb):
    return ((z < .74) | ((z < .90) & ~rags(x, y, z, rgb))) & ~flap(x, y, z)


def swing(x, y, z):
    """Weights of the flaps by place alone."""
    t = ramp(-z, -.93, -.68) * .90; r = ramp(x, -.14, .14); return dict(pelvis=1 - t, thigh_l=t * r, thigh_r=t * (1 - r))


def plate(x, y, z, rgb):
    """The two shoulder plates with their spikes: all that lies over the arm."""
    a = abs(x); return (a > .195) & (a < .56) & (z > 1.475 + .10 * np.clip((a - .46) / .08, 0, 1) * (abs(y - .09) < .085)) & ~((a < .22) & (y > .17) & (rgb.max(1) < .24))


def shell(x, y, z):
    """Each plate is one stiff piece that goes a third of the way of the arm; only its inner edge stays with the collar. With more weight towards the outer
    edge it folded like cloth when an arm crossed his chest (T727)."""
    t = .15 + .15 * ramp(abs(x), .20, .29); left = (x > 0) * 1.
    return dict(clavicle_l=(1 - t) * left, upperarm_l=t * left, clavicle_r=(1 - t) * (1 - left), upperarm_r=t * (1 - left))


def hair(x, y, z, rgb):
    """The mane down to the shoulders goes with the head."""
    return (z > 1.42) & (abs(x) < .20) & (rgb.max(1) < .24)


def barrel(x, y, z):
    """The gold barrel and the sides under his arms: so wide that the bands of the kit would hang them on the arms. Only the armpit follows the arm."""
    a = abs(x); up = [ramp(z, h - .06, h + .06) for h in (1.040, 1.160, 1.300)]; t = .75 * ramp(z, 1.27, 1.43) * ramp(a, .24, .36); left = (x > 0) * 1.
    return dict(pelvis=1 - up[0], spine_01=up[0] - up[1], spine_02=up[1] - up[2], spine_03=up[2] * (1 - t), upperarm_l=up[2] * t * left, upperarm_r=up[2] * t * (1 - left))


LONGER, SLIMMER = .11, .20


def reshape(x, y, z, held):
    """Arms a fifth longer, from under the plates to the wrist, and a belly a fifth less deep: both hands reach the mace before him (owner, T727). Hands and mace only move out."""
    a = abs(x); out = np.where(held, LONGER, LONGER * np.clip((a - .38) / (.845 - .38), 0, 1)); thin = SLIMMER * ramp(z, .76, 1.00) * (1 - ramp(z, 1.28, 1.46)) * ramp(-a, -.46, -.36) * ~held
    return np.stack([np.sign(x) * (a + out), np.where(y < .02, .02 + (y - .02) * (1 - thin), y), z], 1)


HAND = dict(wrist=.850, knuckle=.925, mid=.065, r=.036, slant=8, most=205, thumb=(0, 0), thumb_root=(.865, -.020), cuts=(.006, .048, .092), start=(.855, .885))
U = dict(
    wbc2='AOGX', stands=1, size=2.05, ball=.18, flat=.78, neck=.40, sheets={'w': 16, 'f': 16, 'a': 8, 'c': 20, 'd': 16},          # frames of each WBC2 sheet
    name='Giant', slug='giant', height=2.0086, piece='mace', hand='l',
    fit={'mace': (1.40, (0, 0, -.5))}, hold=.38, tall=1.40,                               # the mace comes 1 long, its knob at the foot
    thumb=lambda c: c.y < -.028 and c.x < .950,
    hands=dict(l=HAND, r={**HAND, 'r': .045, 'most': 95, 'thumb': (12, -8)}),             # the right one is empty, half open
    over=dict(l=1.35), hollow=(.70, .98), fold=(.52, .026), face=(1.58, .10),
    joints=dict(knee=.545, ankle=.17, elbow=.565, wrist=.845, el=.565, wr=.850), leg_x=(.05, .45), slice=.045, broad=1.55, arm_top=1.78,
    trunk={'pelvis': (0, .010, .940), 'spine_01': (0, .010, 1.040), 'spine_02': (0, .010, 1.160), 'spine_03': (0, .020, 1.300), 'neck_01': (0, .060, 1.510), 'head': (0, .030, 1.590), 'clavicle_l': (.050, .070, 1.470), 'upperarm_l': (.300, .085, 1.455), 'thigh_l': (.185, .030, .900)},
    hem=.76, waist=.950, trousers=lambda c: c[..., 0] < 0, slack=0, low_sleeve=1.33, sleeve_end=.33, tint=True, legs=legs,
    stretch=.27, reshape=reshape,
    rigid=[(lambda x, y, z, rgb: flap(x, y, z) & (z < .93), swing), (lambda x, y, z, rgb: (z > .98) & (z < 1.43) & (abs(x) < .365), barrel),
           (plate, shell), (hair, 'head'), (lambda x, y, z, rgb: z > 1.745, 'head')],
)
