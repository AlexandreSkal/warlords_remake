"""Measures of the Wolfrider (AOCX) for the kit (art/models/humans/kit), used with KIT_UNITS=art/models/orcs (T677). U: the rider on foot, facing -Y, T-pose: the
rig of the Orc (T668), 1.90 m, with the shield on his left forearm. RIDE: his wolf (kit/ride.py), 1.6 m to the top of its mane.
"""
import math
import numpy as np


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def bare(rgb):
    """His skin is green; mail, leather and boots are grey or brown."""
    return (rgb[:, 1] > 1.04 * rgb[:, 0]) & (rgb[:, 1] > 1.4 * rgb[:, 2])


def swing(x, y, z):
    """Weights of the mail by place alone: it hangs from the belt and follows both thighs, mixed over the middle."""
    t = ramp(-z, -1.05, -.78) * .97; r = ramp(x, -.13, .13); return dict(pelvis=1 - t, thigh_l=t * r, thigh_r=t * (1 - r))


HAND = dict(wrist=.745, knuckle=.842, mid=.008, r=.0190, slant=8, most=200, thumb=(0, 0), thumb_root=(.775, -.056), cuts=(.006, .038, .072), start=(.770, .800))
U = dict(
    wbc2='AOCX', stands=2, sheets={},      # WBC2 gives the deed, not the frames
    name='Wolfrider', slug='wolfrider', height=1.90, piece='sword',
    fit={'sword': (.92, (0, 0, -.5)), 'shield': (.60, (0, 0, 0))},              # the light pieces are 1 long: metres and origin, the pommel and the middle of the planks
    other=dict(piece='shield', hold=0, strap=(.749, .040, 1.602), turn=180, loops=dict(board=.027, grip=3.5, strap=4.0)),      # the grip in his fist, the strap round his thick forearm
    hold=.096, tall=.92, twist=90,
    thumb=lambda c: c.y < -.054 and c.x < .870,
    hands=dict(r=HAND, l=dict(HAND, cuts=(.018, .058))), over=dict(r=1.35, l=1.25), thumb_at=.034, hollow=(.84, 1.04), fold=(.34, .0235), face=(1.58, .11),
    joints=dict(knee=.590, ankle=.17, elbow=.495, wrist=.730, el=.495, wr=.750), leg_x=(.04, .42), broad=1.35, arm_top=1.66, pit=((1.25, 1.42), (.23, .26)),
    trunk={'pelvis': (0, .010, 1.010), 'spine_01': (0, .010, 1.105), 'spine_02': (0, .010, 1.220), 'spine_03': (0, .025, 1.350), 'neck_01': (0, .050, 1.530), 'head': (0, .015, 1.620), 'clavicle_l': (.040, .030, 1.495), 'upperarm_l': (.250, .050, 1.480), 'thigh_l': (.150, .015, .975)},
    hem=.80, waist=1.07, trousers=lambda c: c[..., 0] < 0, slack=0, low_sleeve=1.33, sleeve_end=.33, tint=True,
    legs=lambda x, y, z, rgb: (z < .60) | ((z < 1.02) & bare(rgb)),
    stretch=.19, slice=.05,
    ball=.07, flat=.62,                                                         # the round guard keeps the sword off the ground; a belly this thick lies higher
    rigid=[(lambda x, y, z, rgb: (z > .60) & (z < 1.06) & ~bare(rgb), swing)],
)


def level(x, y, z):
    """The wolf stands with its forepaws 5 cm high in the model; it is turned by `level` degrees on its hind paws. Joints are read off the model as it came."""
    a = math.radians(LEVEL); return x, y * math.cos(a) - z * math.sin(a), z * math.cos(a) + (y - .60) * math.sin(a)


LEVEL = 2.2
# A wolf, not a horse: the elbow bends back, the wrist carries the paw, and the lower jaw has a bone of its own. The hand of the shield has none: it stays on the forearm.
RIDE = dict(
    name='Wolfrider', tall=1.60, level=LEVEL, elbow=True, drop=('r_hand_l',), seat=(-.02, .50), knee=(.78, .50, -.38), shin=(-.14, -.22, -.96),
    J={k: level(*v) for k, v in dict(pelvis=(0, .45, 1.12), spine_01=(0, .10, 1.10), spine_02=(0, -.30, 1.10), neck_01=(0, -.70, 1.16), head=(0, -1.02, 1.17), tail_01=(0, .76, 1.03), tail_02=(0, 1.02, .68), tail_03=(0, 1.25, .42),
           upperarm=(.20, -.62, .86), lowerarm=(.23, -.47, .57), hand=(.25, -.62, .19),
           thigh=(.17, .48, .98), calf=(.23, .38, .66), foot=(.27, .70, .39), ball=(.29, .64, .11)).items()},
    brush=.21, guard=.17, skin='wolf-light.glb', clear=True,
    face=(-1, -.1),            # its head looks ahead, not down as that of a horse
    jaw=dict(at=level(0, -1.10, 1.05), is_=lambda x, y, z: (y < -1.10) & (z < 1.0 - (-1.12 - y) * .25) & (abs(x) < .16)),
)
