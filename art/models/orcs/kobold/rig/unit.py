"""Measures of the Kobold for the kit (art/models/humans/kit, T607), used with KIT_UNITS=art/models/orcs (T673). Metres, 1.75 m to the top of his
hunched back, facing -Y, T-pose. His head hangs in front of the chest, lower than the back: neck and head are found by depth, not by height."""
import numpy as np


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def heads(x, y, z):
    """How much of a point belongs to the head, and to the neck: in front of the shoulders, over the crease between jaw and chest."""
    near = 1 - ramp(abs(x), .172, .215); crease = np.where(y < -.195, ramp(z, 1.215, 1.235), ramp(z, 1.265, 1.315))
    h = ramp(-y, .105, .165) * near * crease; k = ramp(-y, .000, .120) * (1 - ramp(abs(x), .13, .24)) * ramp(z, 1.30, 1.38); return h, k * (1 - h) * .8


def hang(x, y, z):
    h, k = heads(x, y, z); return dict(head=h, neck_01=k, spine_03=1 - h - k)


def cloth(x, y, z):
    """The ragged cloth and what is under it down to above the knees; below that only its two hanging sheets, in front of and behind the legs, and the fork."""
    sheet = ((y < -.095) & (abs(x) < .135) & (z > .44)) | ((y > .205) & (abs(x) < .17) & (z > .46)); return (z < 1.0) & ((z > .585) | sheet | ((abs(x) < .075) & (z > .53)))


def swing(x, y, z):
    """Weights of the cloth by place alone: it hangs from the belt and follows both thighs, mixed over the middle."""
    t = ramp(-z, -.985, -.74) * .97; r = ramp(x, -.15, .15); return dict(pelvis=1 - t, thigh_l=t * r, thigh_r=t * (1 - r))


def throat(x, y, z):
    """From the chest up to the jaw, without the face: the skin that opens as he looks up out of his stoop."""
    return (abs(x) < .24) & (y < -.03) & (z > 1.08) & (z < 1.36) & ~((y < -.225) & (z > 1.235))


KNOBS = ((.990, 1.061), (1.061, 1.150), (1.150, 1.262), (1.262, 1.392), (1.392, 1.512))      # the bony knobs of his spine, by height, each with its whole rim
HAND = dict(wrist=.905, knuckle=1.065, mid=-.075, r=.046, slant=-8, most=100, thumb=(0, 0), thumb_root=(.93, -.09), cuts=(.036,), start=(.90, .95))
U = dict(
    wbc2='AOBX', stands=2, sheets={'w': 16, 'f': 16, 'a': 16, 'd': 16},          # frames of each WBC2 sheet
    name='Kobold', slug='kobold', height=1.75, view=2.8,                                  # no piece: his hands hang half closed, as in the concept
    thumb=lambda c: c.x < 1.035 and -c.y > .092 + (c.x - .92) * .9,
    hands=dict(r=HAND, l=HAND), over={}, hollow=(.55, .96), face=(1.24, .19), slice=.045, fold=(.42, .017),
    joints=dict(knee=.530, ankle=.15, elbow=.570, wrist=.895, el=.570, wr=.900), leg_x=(.12, .45), broad=1.55, arm_top=1.70,
    trunk={'pelvis': (0, .060, .960), 'spine_01': (0, .070, 1.050), 'spine_02': (0, .075, 1.170), 'spine_03': (0, .075, 1.300), 'neck_01': (0, -.030, 1.470), 'head': (0, -.115, 1.445), 'clavicle_l': (.050, .035, 1.480), 'upperarm_l': (.285, .045, 1.440), 'thigh_l': (.150, .060, .880)},
    hem=.76, waist=1.00, trousers=lambda c: c[..., 0] < 0, slack=0, low_sleeve=1.33, sleeve_end=.33,
    legs=lambda x, y, z: (z < 1.0) & ~cloth(x, y, z), stretch=.19, bend=.12, rags=.80, flat=.55,      # flat: from belly to the knobs of his back he is 54 cm deep
    rigid=[(cloth, swing), (lambda x, y, z: sum(heads(x, y, z)) > .02, hang)],
    melt=[(throat, 24)], lumps=[(lambda x, y, z, a=a, b=b: (abs(x) < .062) & (y > .18) & (z > a) & (z < b)) for a, b in KNOBS],
    hump=lambda x, y, z: sum(heads(x, y, z)) <= .02,
)
