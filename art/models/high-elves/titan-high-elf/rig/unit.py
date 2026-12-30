"""Measures of the Titan of the High Elves for the kit of the Humans (art/models/humans/kit, T703). U: the knight on foot, 1.90 m, 2.13 m with his crest, facing -Y, T-pose; his great
sword stays on his back, as on the approved sheet: the dragon strikes. RIDE: the golden dragon with its saddle (units/dress_dragon.py), 5.6 m long, 2.57 m to its crest, and its wing (kit/ride.py)."""
import numpy as np


def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def flap(x, y, z): return (abs(x) < .115) & ((y < -.112) | (y > .100)) & (z > .40) & (z < 1.06)
def swing(x, y, z): t = ramp(-z, -1.06, -.82) * .97; r = ramp(x, -.10, .10); return dict(pelvis=1 - t, thigh_l=t * r, thigh_r=t * (1 - r))


HAND = dict(wrist=.665, knuckle=.765, mid=.000, r=.0160, slant=10, most=205, thumb=(0, 0), thumb_root=(.695, -.045), cuts=(.006, .030, .054), start=(.672, .705))
U = dict(
    wbc2='ATEX', stands=2, sheets={},                                         # no frames of WBC2 to follow
    name='Titan', slug='titan-high-elf', height=2.13, body=1.90, view=7.0,
    worn=dict(helmet=dict(size=.640, long=.996, pin=(.5, 0, 0), at=(0, -.170, 1.490), wide=(1.10, 1.10, 1), bone='head'),
              sword=dict(size=1.16, long=1.005, turn=((-38, 'Y'),), pin=(.5, .5, .5), at=(0, .225, 1.40), bone='spine_03')),
    cut=lambda c: c.z > 1.64, hidden=lambda c: c.z > 1.50,                       # his helmet is closed
    thumb=lambda c: c.y < -.045 and c.x < .800,
    hands=dict(r=HAND, l=HAND), over=dict(r=1.2, l=1.2), thumb_at=.050, face=(1.62, .10),
    joints=dict(knee=.560, ankle=.16, elbow=.450, wrist=.650, el=.450, wr=.670), leg_x=(.04, .34), broad=1.1, arm_top=1.62,
    trunk={'pelvis': (0, .010, 1.020), 'spine_01': (0, .005, 1.115), 'spine_02': (0, .000, 1.225), 'spine_03': (0, .010, 1.345), 'neck_01': (0, .025, 1.590), 'head': (0, .010, 1.665), 'clavicle_l': (.035, .025, 1.500), 'upperarm_l': (.215, .045, 1.500), 'thigh_l': (.120, .000, .965)},
    hem=.72, waist=1.10, trousers=lambda c: c[..., 0] < 0, slack=0, low_sleeve=1.32, sleeve_end=.33, pit=((1.27, 1.41), (.19, .24)),
    legs=lambda x, y, z: (z < 1.0) & ~flap(x, y, z), rigid=[(flap, swing)],
)
# 35 bones are the limit. The dragon keeps three bones of its long tail and three of each wing, so the rider has none for his legs, the low back, the head, the hands and the sword.
RIDE = dict(
    name='Titan', seat=(-.28, .68), knee=(.72, .45, -.52), shin=(-.06, -.22, -.97), tall=2.565, skin='skin-light.glb', tack={4: 'spine_01'}, elbow=True, tail=3, thick=.19, paw=(-.75, -.66), brush=.24,
    J=dict(pelvis=(0, .45, 1.25), spine_01=(0, .05, 1.25), spine_02=(0, -.50, 1.30), neck_01=(0, -.82, 1.50), head=(0, -1.12, 1.92), tail_01=(0, .75, 1.05), tail_02=(0, 1.55, .72), tail_03=(0, 2.40, .50),
           upperarm=(.33, -.62, 1.15), lowerarm=(.43, -.50, .72), hand=(.42, -.65, .22), thigh=(.28, .40, 1.15), calf=(.40, .30, .78), foot=(.38, .76, .48), ball=(.38, .72, .14)),
    face=(-.35, .94),          # its long crest goes with the head
    wing=dict(root=(.20, .15, 1.40), spread=.49, joints=(.70, 1.75), lead=.57, in_=.09),
    strike=('hand_l', 'hand_r'),
    without=('r_leg_l', 'r_leg_r', 'r_spine', 'r_head', 'r_hand_l', 'r_hand_r', 'weapon_r'),
)
