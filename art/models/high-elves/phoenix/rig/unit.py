"""Measures of the Phoenix for the kit of flying beasts (art/models/humans/kit/fly.py, T703): 2.1 m with its long tail, 1.1 m to the crest, span 3.2 m."""
U = dict(wbc2='AAPH', stands=2, sheets={}, name='Phoenix', slug='phoenix', height=1.1, view=4.0)
FLY = dict(
    name='Phoenix', long=2.1, back=.55, fan=.03,
    line=[('tail_02', (.86, .45)), ('tail_01', (.39, .50)), ('pelvis', (.16, .52)), ('spine_01', (.03, .56)), ('spine_02', (-.10, .64)), ('neck_01', (-.22, .78)), ('head', (-.30, .89))], ends=((1.60, .36), (-.50, .89)),
    leg=[('thigh', (.075, -.05, .46)), ('calf', (.080, -.05, .31)), ('foot', (.080, -.02, .10))], foot=(.085, -.11, .03), thigh=(.36, .54, .07, .13),
    wing=dict(root=(.10, -.06, .74), spread=1.50, joints=(.46, .98), lead=.15, in_=.05, soft=.17),
    crest=lambda x, y, z: (z > .94),
)
