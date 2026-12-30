"""Measures of the Dragon Knight for the kit of the Humans (art/models/humans/kit, T703). U: the rider on foot, 1.90 m, 2.10 m with his crest, facing -Y, T-pose.
RIDE: the shared horse in cloth, mail, mask and saddle (units/dress_horse.py), 2.0 m to its ears (kit/ride.py)."""
import numpy as np


def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def skirt(x, y, z): return (z > .60) & (z < 1.10) & ((np.hypot((abs(x) - .150) / .118, (y - .010) / .125) > 1) | (z > .92))
def swing(x, y, z): t = ramp(-z, -1.08, -.84) * .97; r = ramp(x, -.11, .11); return dict(pelvis=1 - t, thigh_l=t * r, thigh_r=t * (1 - r))


HAND = dict(wrist=.600, knuckle=.690, mid=-.036, r=.0175, slant=10, most=205, thumb=(0, 0), thumb_root=(.625, -.080), cuts=(.006, .030, .054), start=(.608, .640))
U = dict(
    wbc2='AECX', stands=2, sheets={},                                         # no frames of WBC2 to follow
    name='DragonKnight', slug='dragon-knight', height=2.10, body=1.90, piece='sword', twist=90, fit={'sword': (.98, (0, 0, 0)), 'shield': (.92, (0, 0, .52))}, hold=.105, tall=1.03,
    other=dict(piece='shield', hold=0, strap=(.500, -.004, 1.510)),
    worn=dict(helmet=dict(size=.410, pin=(.5, .5, 0), at=(0, .034, 1.625), wide=(1.06, 1.08, 1), bone='head')),
    cut=lambda c: (c.z > 1.665 and not (c.y < -.030 and abs(c.x) < .076) or c.z > 1.800) and not (abs(c.x) > .082 and c.z > 1.705 and -.02 < c.y < .10),      # hair is in the helmet, the ears stand out of it as in the concept
    hidden=lambda c: c.z > 1.62,
    thumb=lambda c: c.y < -.076 and c.x < .700,
    hands=dict(r=HAND, l=HAND), over=dict(r=1.2, l=1.2), thumb_at=.050, face=(1.62, .10),
    joints=dict(knee=.560, ankle=.16, elbow=.435, wrist=.590, el=.435, wr=.610), leg_x=(.04, .34), broad=1.1, arm_top=1.60,
    trunk={'pelvis': (0, .010, 1.020), 'spine_01': (0, .010, 1.115), 'spine_02': (0, .005, 1.225), 'spine_03': (0, .015, 1.345), 'neck_01': (0, .025, 1.590), 'head': (0, .010, 1.665), 'clavicle_l': (.035, .025, 1.500), 'upperarm_l': (.205, .030, 1.505), 'thigh_l': (.120, .010, .965)},
    hem=.62, waist=1.10, trousers=lambda c: c[..., 0] < 0, slack=0, low_sleeve=1.32, sleeve_end=.33, pit=((1.27, 1.41), (.19, .24)),
    legs=lambda x, y, z: (z < 1.0) & ~skirt(x, y, z), rigid=[(lambda x, y, z: skirt(x, y, z), swing)],
)
RIDE = dict(
    name='DragonKnight', seat=(.115, .640), knee=(.66, .56, -.50), shin=(-.02, -.26, -.96), drop=('r_hand_l',), skin='skin-light.glb', tack={3: 'head', 4: 'spine_01'}, hang=1.02,
    J=dict(pelvis=(0, .60, 1.24), spine_01=(0, .20, 1.20), spine_02=(0, -.20, 1.22), neck_01=(0, -.52, 1.42), head=(0, -.86, 1.80), tail_01=(0, .86, 1.36), tail_02=(0, 1.02, .95), tail_03=(0, 1.10, .55),
           upperarm=(.17, -.42, 1.08), lowerarm=(.18, -.43, .56), hand=(.19, -.44, .20), thigh=(.17, .60, 1.14), calf=(.19, .58, .87), foot=(.19, .81, .57), ball=(.20, .72, .16)),      # those of the Barbarian Titan: the same horse
    toe=(9, .13), hair=.03,
)
