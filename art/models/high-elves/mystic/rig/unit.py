"""Measures of the Mystic for the kit of the Humans (art/models/humans/kit, T703). Metres, 1.85 m tall, facing -Y, T-pose, bare hands."""
import numpy as np

U = dict(
    wbc2='AEXX', stands=2, sheets={},                                         # captured motion: no frames of WBC2 to follow
    name='Mystic', slug='mystic', height=1.85, stretch=.18, piece=None,
    # the strap is made on his body by units/make_sling.py
    worn=dict(strap=dict(bone='skin'), satchel=dict(size=.215, long=.432, pin=(.5, .5, 1), at=(.262, .010, 1.085), turn=((90, 'Z'), (-9, 'Y')), bone={'pelvis': .55, 'thigh_l': .45}),
              bag=dict(size=.150, long=.99, pin=(.5, .5, 1), at=(-.225, .000, 1.075), turn=((-90, 'Z'), (9, 'Y')), bone={'pelvis': .55, 'thigh_r': .45})),
    cut=lambda c: .40 < c.z < .60 and abs(c.y) < .17 and abs(c.x) < .06,               # a floor between the legs that closes the coat from below
    thumb=lambda c: c.y < -.020 and c.x < .715,
    hands={q: dict(wrist=.655, knuckle=.730, mid=.035, r=.080, slant=6, most=32, thumb=(0, 0), thumb_root=(.660, -.022), cuts=(.020,), start=(.655, .685)) for q in 'lr'},
    over={}, hollow=(.50, 1.06), face=(1.60, .10),
    joints=dict(knee=.530, ankle=.17, elbow=.420, wrist=.640, el=.420, wr=.655), leg_x=(.04, .36),
    trunk={'pelvis': (0, .000, 1.010), 'spine_01': (0, -.005, 1.110), 'spine_02': (0, -.005, 1.215), 'spine_03': (0, .010, 1.330), 'neck_01': (0, .030, 1.520), 'head': (0, .010, 1.605), 'clavicle_l': (.030, .015, 1.460), 'upperarm_l': (.180, .030, 1.440), 'thigh_l': (.105, .000, .960)},
    hem=.50, waist=1.07, trousers=lambda c: c[..., 0] < 0, slack=.20, low_sleeve=1.36, sleeve_end=.470, arm_top=1.60,
    legs=lambda x, y, z: (z < .425) | ((z < .60) & (abs(x) < .25) & (abs(y) < .16)),
    fork=(.48, .06),
)
