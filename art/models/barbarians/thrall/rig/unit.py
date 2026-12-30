"""Measures of the Thrall for the kit (art/models/humans/kit, T607), used with KIT_UNITS=art/models/barbarians (T643). Metres, 1.85 m tall, facing -Y, T-pose."""
import numpy as np


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def bare(rgb):
    """His skin: pale, and not blue as the cloth or dark as the rope."""
    return (rgb[:, 0] > .45) & (rgb[:, 2] < .85 * rgb[:, 0])


def swing(x, y, z):
    """Weights of the cloth by place alone: it hangs from the belt and follows both thighs, mixed over the middle."""
    t = ramp(-z, -1.05, -.78) * .97; r = ramp(x, -.13, .13); return dict(pelvis=1 - t, thigh_l=t * r, thigh_r=t * (1 - r))


U = dict(
    wbc2='ABBX', stands=2, sheets={'w': 20, 'f': 21, 'a': 16, 'd': 16},          # frames of each WBC2 sheet
    name='Thrall', slug='thrall', height=1.85,                                   # no piece: his fists are closed loosely, as in the concept
    thumb=lambda c: c.y < -.074 and c.x < .750,
    hands=dict(r=dict(wrist=.690, knuckle=.768, mid=-.018, r=.0200, slant=6, most=190, thumb=(0, 0), thumb_root=(.685, -.066), cuts=(.006, .040, .074), start=(.680, .715)),
               l=dict(wrist=.690, knuckle=.768, mid=-.018, r=.0200, slant=6, most=190, thumb=(0, 0), thumb_root=(.685, -.066), cuts=(.006, .040, .074), start=(.680, .715))),
    over=dict(r=1.25, l=1.25), hollow=(.80, 1.06), fold=(.44, .017), face=(1.58, .10),
    joints=dict(knee=.560, ankle=.16, elbow=.455, wrist=.685, el=.455, wr=.695), leg_x=(.04, .40), broad=1.25, arm_top=1.60,
    trunk={'pelvis': (0, .010, 1.000), 'spine_01': (0, .005, 1.095), 'spine_02': (0, .005, 1.205), 'spine_03': (0, .020, 1.330), 'neck_01': (0, .040, 1.505), 'head': (0, .030, 1.595), 'clavicle_l': (.035, .025, 1.455), 'upperarm_l': (.225, .060, 1.430), 'thigh_l': (.130, .015, .960)},
    hem=.80, waist=1.08, trousers=lambda c: c[..., 0] < 0, slack=0, low_sleeve=1.33, sleeve_end=.33, tint=True,
    legs=lambda x, y, z, rgb: (z < .44) | ((z < 1.02) & bare(rgb)),
    stretch=.19,                                                                # the cloth between his thighs in the lunge of the blow
    rigid=[(lambda x, y, z, rgb: (z > .44) & (z < 1.06) & ~bare(rgb), swing)],
)
