"""Measures of the Barbarian for the kit (art/models/humans/kit, T607), used with KIT_UNITS=art/models/barbarians (T638). Metres, 1.85 m tall, facing -Y, T-pose."""
import numpy as np


def bare(rgb):
    """His skin; the leather of the loincloth is dark red."""
    return rgb[:, 1] > .5 * rgb[:, 0]


def flap(x, y, z):
    """The ends of the loincloth, before and behind him."""
    return (abs(x) < .19) & ((y < -.090) | (y > .105)) & (z > .73)


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def swing(x, y, z):
    """Weights of the flaps by place alone: with the usual smoothing their lining came through them."""
    t = ramp(-z, -1.05, -.80) * .97; r = ramp(x, -.115, .115); return dict(pelvis=1 - t, thigh_l=t * r, thigh_r=t * (1 - r))


U = dict(
    wbc2='ABIX', stands=2, sheets={'w': 24, 'f': 13, 'a': 14, 'd': 19},          # frames of each WBC2 sheet
    name='Barbarian', slug='barbarian', height=1.85, piece='spear',
    # the light pieces are 1 long: metres and origin. Spear: its foot. Shield: the middle of the bar behind it.
    fit={'spear': (1.93, (0, 0, -.5)), 'shield': (1.26, (-.036, -.001, -.003))},
    hold=1.00, tall=1.93, other=dict(piece='shield', tilt=45),
    thumb=lambda c: c.y < -.012 and c.x < .825,
    hands=dict(r=dict(wrist=.740, knuckle=.842, mid=.048, r=.0205, slant=10, most=205, thumb=(0, 0), thumb_root=(.765, -.012), cuts=(.006, .038, .072), start=(.755, .785)),
               l=dict(wrist=.740, knuckle=.842, mid=.048, r=.0280, slant=8, most=205, thumb=(0, 0), thumb_root=(.765, -.012), cuts=(.006, .038, .072), start=(.755, .785))),
    over=dict(r=1.3, l=1.3), hollow=(.74, 1.08), fold=(.58, .019), face=(1.58, .10),
    joints=dict(knee=.595, ankle=.16, elbow=.470, wrist=.730, el=.470, wr=.750), leg_x=(.04, .36), broad=1.2, arm_top=1.58,
    trunk={'pelvis': (0, .020, 1.000), 'spine_01': (0, .015, 1.095), 'spine_02': (0, .015, 1.205), 'spine_03': (0, .025, 1.330), 'neck_01': (0, .045, 1.500), 'head': (0, .035, 1.590), 'clavicle_l': (.035, .025, 1.455), 'upperarm_l': (.215, .050, 1.440), 'thigh_l': (.120, .020, .965)},
    hem=.80, waist=1.07, trousers=lambda c: c[..., 0] < 0, slack=0, low_sleeve=1.33, sleeve_end=.33, tint=True, tuck=(.145, -.092, .77, .95, .050),
    legs=lambda x, y, z, rgb: (z < .73) | ((z < 1.0) & ~flap(x, y, z) & bare(rgb)),
    stretch=.17,                                                                # long strides and a deep stoop
    rigid=[(lambda x, y, z, rgb: (abs(x) < .145) & ((y < -.092) | (y > .115)) & (z > .73) & (z < 1.04), swing),
           (lambda x, y, z, rgb: (z > .44) & (z < .580), lambda x, y, z: dict(calf_l=(x > 0) * 1., calf_r=(x < 0) * 1.))],
)
