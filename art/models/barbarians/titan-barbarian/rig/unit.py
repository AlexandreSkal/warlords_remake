"""Measures of the Titan of the Barbarians (Tempest) for the kit (art/models/humans/kit), used with KIT_UNITS=art/models/barbarians (T651).
U: the man on foot, 2.0 m to the top of his crest, facing -Y, T-pose. RIDE: his winged horse (kit/ride.py)."""
import numpy as np


def bare(rgb):
    """His skin; the leather of the kilt is dark red."""
    return rgb[:, 1] > .5 * rgb[:, 0]


def flap(x, y, z):
    """The kilt, before and behind him."""
    return (abs(x) < .27) & ((y < -.100) | (y > .110)) & (z > .74)


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def swing(x, y, z):
    """Weights of the flaps by place alone: with the usual smoothing their lining came through them."""
    t = ramp(-z, -1.06, -.82) * .97; r = ramp(x, -.125, .125); return dict(pelvis=1 - t, thigh_l=t * r, thigh_r=t * (1 - r))


U = dict(
    wbc2='ATBX', stands=2, sheets={},
    name='Titan', slug='titan-barbarian', height=2.0, piece='spear',
    # the light pieces are 1 long: metres and origin. Spear: its foot. Shield: the middle of the bar behind it.
    fit={'spear': (2.60, (0, 0, -.5))},
    hold=1.15, tall=2.60,
    thumb=lambda c: c.y < -.022 and c.x < .760,
    hands=dict(r=dict(wrist=.715, knuckle=.800, mid=.030, r=.0200, slant=10, most=205, thumb=(0, 0), thumb_root=(.705, -.020), cuts=(.006, .030, .055), start=(.700, .745)),
               l=dict(wrist=.715, knuckle=.800, mid=.030, r=.0200, slant=10, most=205, thumb=(0, 0), thumb_root=(.705, -.020), cuts=(.006, .030, .055), start=(.700, .745))),
    over=dict(r=1.3, l=1.3), hollow=(.76, 1.10), fold=(.56, .026), face=(1.63, .10),
    joints=dict(knee=.590, ankle=.13, elbow=.470, wrist=.710, el=.470, wr=.720), leg_x=(.04, .36), broad=1.2, arm_top=1.58,
    trunk={'pelvis': (0, .020, 1.030), 'spine_01': (0, .015, 1.130), 'spine_02': (0, .015, 1.245), 'spine_03': (0, .025, 1.375), 'neck_01': (0, .045, 1.555), 'head': (0, .035, 1.645), 'clavicle_l': (.035, .025, 1.505), 'upperarm_l': (.215, .050, 1.480), 'thigh_l': (.125, .020, .990)},
    hem=.78, waist=1.10, trousers=lambda c: c[..., 0] < 0, slack=0, low_sleeve=1.38, sleeve_end=.33, tint=True, tuck=(.145, -.100, .78, .97, .050),
    legs=lambda x, y, z, rgb: (z < .74) | ((z < 1.02) & ~flap(x, y, z) & bare(rgb)),
    rigid=[(lambda x, y, z, rgb: (abs(x) < .27) & ((y < -.100) | (y > .110)) & (z > .74) & (z < 1.06), swing),
           (lambda x, y, z, rgb: (z > .44) & (z < .520), lambda x, y, z: dict(calf_l=(x > 0) * 1., calf_r=(x < 0) * 1.))],
)
# His horse stands square, 2.0 m to the ears, bare. The wings are as long as the horse, level at rest. 35 bones are the limit: the horse keeps its legs and
# two wing joints a side, so the rider has no bones for the legs (he stays on it: a titan bursts when it dies), the low back, the head and the hands.
RIDE = dict(
    name='Titan', seat=(.300, .650), knee=(.70, .38, -.58), shin=(-.16, -.25, -.96),
    J=dict(pelvis=(0, .60, 1.24), spine_01=(0, .20, 1.20), spine_02=(0, -.20, 1.22), neck_01=(0, -.52, 1.42), head=(0, -.86, 1.80), tail_01=(0, .86, 1.36), tail_02=(0, 1.02, .95), tail_03=(0, 1.10, .55),
           upperarm=(.17, -.42, 1.08), lowerarm=(.18, -.43, .56), hand=(.19, -.44, .20),
           thigh=(.17, .60, 1.14), calf=(.19, .58, .87), foot=(.19, .81, .57), ball=(.20, .72, .16)),      # `ball` is low in the pastern: with the joint at the fetlock the long hoof made the hock jump in the walk
    toe=(9, .13), hair=.03,     # the hind hooves turn about a point this far ahead of the fetlock: about their long tips the hock jumped in the walk. Known: as a heel lifts, the tip of that hoof dips this deep into the ground
    wing=dict(root=(.20, -.42, 1.38), spread=1.0, joints=(.80, 1.55)),
    without=('r_leg_l', 'r_leg_r', 'r_spine', 'r_head', 'r_hand_l', 'r_hand_r'),
)
