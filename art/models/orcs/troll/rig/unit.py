"""Measures of the Troll for the kit (art/models/humans/kit, T607), used with KIT_UNITS=art/models/orcs (T679). Metres, facing -Y, T-pose.
He is rigged at the size of a man, 1.90 m to the top of his hill of a back, for the bands of the kit; `size` in unreal/units/troll.json makes him
2.9 m tall in the game. His head hangs in front of the chest, lower than the back: neck and head are found by depth, as the Kobold's (T673).
The boulder is in his LEFT hand, as in WBC2, as big as his head and jaw."""
import numpy as np


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def heads(x, y, z):
    """How much of a point belongs to the head, and to the neck: in front of the shoulders, over the crease between jaw and chest."""
    near = 1 - np.where((z > 1.67) & (y < -.10), ramp(abs(x), .205, .235), ramp(abs(x), .165, .205)); crease = np.where(y < -.235, ramp(z, 1.400, 1.425), ramp(z, 1.43, 1.50))
    h = ramp(-y, .070, .160) * near * crease; k = ramp(-y, -.060, .100) * (1 - ramp(abs(x), .13, .27)) * ramp(z, 1.44, 1.54); return h, k * (1 - h) * .8


def hang(x, y, z):
    h, k = heads(x, y, z); return dict(head=h, neck_01=k, spine_03=1 - h - k)


def flap(x, y, z):
    """The two torn sheets that hang before and behind his legs."""
    return (z > .30) & (z < 1.03) & ((abs(x) < .175) & ((y < -.160) | (y > .225)) | (abs(x) < .150) & ((y < -.110) | (y > .190)))        # the second: their inner side, between the legs


def cloth(x, y, z, rgb):
    """The band round his hips, by its height and its blue, and its two sheets."""
    return (z < 1.03) & (flap(x, y, z) | (z > .88) | ((z > .74) & (rgb[:, 2] > rgb[:, 1] * 1.05)))


def swing(x, y, z):
    """Weights of the cloth by place alone: it hangs from the belt and follows both thighs, mixed over the middle."""
    t = ramp(-z, -.96, -.66) * .95; r = ramp(x, -.17, .17); return dict(pelvis=1 - t, thigh_l=t * r, thigh_r=t * (1 - r))


def under(x, y, z):
    """The skin right under the band: at the hem it moves as the cloth does, 14 cm lower as the thigh, or the two tear apart in a lunge (the reviewer, v001)."""
    s = swing(x, y, z); t = ramp(-z, -.80, -.64) * np.ones_like(x); left = ramp(x, -.09, .09)                  # and soft from one thigh to the other in the crotch
    return dict(pelvis=s['pelvis'] * (1 - t), thigh_l=s['thigh_l'] * (1 - t) + t * left, thigh_r=s['thigh_r'] * (1 - t) + t * (1 - left))


def foot(x, y, z):
    """A thick foot: the instep goes with the foot up to where the shin begins, the toes alone with the ball."""
    left = (x > 0) * 1.; c = ramp(z + .6 * np.minimum(y + .02, 0), .100, .220); b = ramp(-y, .150, .220) * (1 - c); f = 1 - b - c
    return dict(calf_l=c * left, foot_l=f * left, ball_l=b * left, calf_r=c * (1 - left), foot_r=f * (1 - left), ball_r=b * (1 - left))


def throat(x, y, z):
    """From the chest up to the jaw, without the face: the skin that opens when he looks up out of his stoop."""
    return (abs(x) < .27) & (y < -.03) & (z > 1.26) & (z < 1.56) & ~((y < -.300) & (z > 1.42)) & ~((y < -.245) & (z > 1.50))


HAND = dict(wrist=1.055, knuckle=1.205, mid=.020, slant=0, thumb_root=(1.09, -.10), start=(1.05, 1.11))
def crest(x, y, z):
    """Over the head, where the mane goes from the neck to the back: without ears and face."""
    return (abs(x) < .34) & (y > -.19) & (y < .20) & (z > 1.62) & ~((abs(x) > .12) & (y < -.09) & (z < 1.80))


U = dict(
    wbc2='AOMX', stands=2, sheets={'w': 16, 'f': 16, 'a': 16, 'd': 16},          # frames of each WBC2 sheet
    name='Troll', slug='troll', height=1.90, view=3.9, size=1.53, piece='boulder', hand='l',
    fit={'boulder': (.36, (0, 0, 0))}, turn={'boulder': -90}, hold=0, tall=.18, round=True,    # the pinch of its texture lies in the palm
    thumb=lambda c: c.y < -.112 - max(0, c.x - 1.18) * .5 and c.x < 1.26,
    hands=dict(l={**HAND, 'r': .170, 'knuckle': 1.165, 'mid': -.005, 'most': 85, 'thumb': (42, 0), 'cuts': (.060,)}, r={**HAND, 'r': .060, 'most': 85, 'thumb': (10, 0), 'cuts': ()}),       # round the boulder; the right one empty, half closed
    over={}, hollow=(.40, 1.00), fold=(.45, .016), face=(1.42, .24), slice=.045,
    joints=dict(knee=.500, ankle=.165, elbow=.770, wrist=1.060, el=.770, wr=1.065), leg_x=(.12, .45), broad=2.05, arm_top=1.90, pit=((1.16, 1.34), (.17, .22)),
    trunk={'pelvis': (0, .040, .900), 'spine_01': (0, .050, 1.030), 'spine_02': (0, .060, 1.170), 'spine_03': (0, .070, 1.320), 'neck_01': (0, -.040, 1.560), 'head': (0, -.130, 1.590), 'clavicle_l': (.060, .040, 1.500), 'upperarm_l': (.420, .035, 1.470), 'thigh_l': (.235, .030, .860)},
    hem=.74, waist=1.03, trousers=lambda c: c[..., 0] < 0, slack=0, low_sleeve=1.33, sleeve_end=.33, tint=True,
    legs=lambda x, y, z, rgb: (z < 1.03) & ~cloth(x, y, z, rgb), stretch=.20, bend=.12, rags=.80, flat=.78,      # flat: from belly to hill he is 60 cm deep
    rigid=[(lambda x, y, z, rgb: z < .24, foot), (lambda x, y, z, rgb: (z > .64) & (z < 1.03) & ~cloth(x, y, z, rgb), under), (cloth, swing), (lambda x, y, z, rgb: sum(heads(x, y, z)) > .02, hang)],
    melt=[(throat, 16), (crest, 14)], hump=lambda x, y, z: sum(heads(x, y, z)) <= .02,
)
