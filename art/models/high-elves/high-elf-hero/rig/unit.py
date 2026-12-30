"""Measures of the Hero of the High Elves for the kit of the Humans (art/models/humans/kit, T703). Metres, 1.80 m tall, facing -Y, T-pose."""
import numpy as np


def ease(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def cloak(x, y, z):
    """Hangs from the shoulders; below the hips it goes with the thighs in part, so that a leg that swings back does not come through it."""
    low, left = .62 * ease(-z, -.95, -.45), ease(x, -.16, .16); a, b, c = (ease(-z, -at - .10, -at + .10) for at in (1.32, 1.17, 1.00))
    return {'spine_03': 1 - a, 'spine_02': a - b, 'spine_01': b - c, 'pelvis': c - low, 'thigh_l': low * left, 'thigh_r': low * (1 - left)}


U = dict(
    wbc2='AEHX', stands=2, sheets={},                                         # captured motion: no frames of WBC2 to follow
    name='HighElfHero', slug='high-elf-hero', stretch=.17, height=1.80, piece='sword', twist=90,
    # sword and standard come as Tripo made them, 1 long: the pommel of the sword is up, its edge where the fingers point; origin of the standard at its foot
    fit=dict(sword=(1.05, (0, 0, 1)), standard=(.78, (0, 0, 0))), turn=dict(sword=180), hold=.092, tall=1.05, other=dict(piece='standard', hold=1.05, tall=2.08),
    worn=dict(cloak=dict(size=1.22, pin=(.5, 0, 1), at=(0, .085, 1.475), wide=(1.2, 1, 1), bone=cloak)),
    thumb=lambda c: c.y < -.008 and c.x < .700,
    hands=dict(r=dict(wrist=.638, knuckle=.712, mid=.034, r=.0165, slant=10, most=205, thumb=(0, 0), thumb_root=(.655, -.008), cuts=(.006, .032, .058), start=(.645, .672)),
               l=dict(wrist=.638, knuckle=.712, mid=.034, r=.0185, slant=8, most=205, thumb=(0, 0), thumb_root=(.655, -.008), cuts=(.006, .032, .058), start=(.645, .672))),
    over=dict(r=1.3, l=1.3), hollow=(.60, 1.05), face=(1.55, .10),
    joints=dict(knee=.520, ankle=.16, elbow=.400, wrist=.625, el=.400, wr=.640), leg_x=(.03, .32), slice=.045,
    trunk={'pelvis': (0, .010, .985), 'spine_01': (0, .005, 1.080), 'spine_02': (0, .000, 1.180), 'spine_03': (0, .010, 1.290), 'neck_01': (0, .030, 1.490), 'head': (0, .010, 1.570), 'clavicle_l': (.030, .025, 1.430), 'upperarm_l': (.155, .040, 1.420), 'thigh_l': (.090, .010, .935)},
    hem=.32, waist=1.06, trousers=lambda c: c[..., 0] < 0, slack=0, low_sleeve=1.25, sleeve_end=.300, arm_top=1.56, pit=((1.20, 1.33), (.14, .19)),
    legs=lambda x, y, z: (z < .90) & ~((abs(x) < .135) & (y < -.082) & (z > .26)) & ~((abs(x) < .135) & (y > .125) & (z > .26)),
    fork=(.62, .05), fold=(.60, .010),
)
