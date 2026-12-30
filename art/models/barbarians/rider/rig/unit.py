"""Measures of the Rider (ABCX) for the kit (art/models/humans/kit), used with KIT_UNITS=art/models/barbarians (T651). U: the man on foot, 1.85 m, facing -Y, T-pose. RIDE: his horse (kit/ride.py)."""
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
    wbc2='ABCX', stands=2, sheets=dict(w=0, f=0, a=0, d=0),      # no frames of WBC2 to follow: his clips are not made after its sprites (owner, T651)
    name='Rider', slug='rider', height=1.85, piece='spear',
    # the light pieces are 1 long: metres and origin. Spear: its foot. Shield: the middle of the bar behind it.
    fit={'spear': (2.30, (0, 0, -.5))},
    hold=1.00, tall=2.30,
    thumb=lambda c: c.y < -.028 and c.x < .735,
    hands=dict(r=dict(wrist=.685, knuckle=.765, mid=.025, r=.0200, slant=10, most=205, thumb=(0, 0), thumb_root=(.695, -.028), cuts=(.006, .030, .055), start=(.690, .720)),
               l=dict(wrist=.685, knuckle=.765, mid=.025, r=.0200, slant=10, most=205, thumb=(0, 0), thumb_root=(.695, -.028), cuts=(.006, .030, .055), start=(.690, .720))),
    over=dict(r=1.3, l=1.3), hollow=(.74, 1.08), fold=(.58, .027), face=(1.58, .10),
    joints=dict(knee=.600, ankle=.15, elbow=.440, wrist=.675, el=.440, wr=.690), leg_x=(.04, .36), broad=1.2, arm_top=1.53,
    trunk={'pelvis': (0, .020, 1.000), 'spine_01': (0, .015, 1.095), 'spine_02': (0, .015, 1.205), 'spine_03': (0, .025, 1.330), 'neck_01': (0, .045, 1.500), 'head': (0, .035, 1.590), 'clavicle_l': (.035, .025, 1.455), 'upperarm_l': (.205, .050, 1.430), 'thigh_l': (.120, .020, .965)},
    hem=.80, waist=1.07, trousers=lambda c: c[..., 0] < 0, slack=0, low_sleeve=1.33, sleeve_end=.33, tint=True, tuck=(.145, -.092, .77, .95, .050),
    legs=lambda x, y, z, rgb: (z < .73) | ((z < 1.0) & ~flap(x, y, z) & bare(rgb)),
    rigid=[(lambda x, y, z, rgb: (abs(x) < .145) & ((y < -.092) | (y > .115)) & (z > .73) & (z < 1.04), swing),
           (lambda x, y, z, rgb: (z > .40) & (z < .560), lambda x, y, z: dict(calf_l=(x > 0) * 1., calf_r=(x < 0) * 1.))],
)
# His horse stands square, 2.0 m to the ears: a heavy one, with a saddle of fur and a blue cloth that hangs to below its belly.
RIDE = dict(
    name='Rider', seat=(.130, .710), knee=(.70, .55, -.45), shin=(-.16, -.25, -.96),
    J=dict(pelvis=(0, .62, 1.22), spine_01=(0, .22, 1.18), spine_02=(0, -.18, 1.20), neck_01=(0, -.48, 1.38), head=(0, -.80, 1.75), tail_01=(0, .88, 1.28), tail_02=(0, .98, .90), tail_03=(0, 1.02, .55),
           upperarm=(.15, -.40, 1.10), lowerarm=(.16, -.42, .58), hand=(.16, -.40, .20),
           thigh=(.16, .62, 1.14), calf=(.17, .60, .87), foot=(.16, .81, .57), ball=(.16, .79, .15)),
    cloth=lambda x, y, z: (z > .60) & (z < 1.30) & (abs(x) > .27) & (y > -.15) & (y < .50),
    toe=.11, hair=.06,          # long hair hides the hooves: they turn about a point this far ahead of the fetlock, and the hair before it brushes this deep into the ground
)
