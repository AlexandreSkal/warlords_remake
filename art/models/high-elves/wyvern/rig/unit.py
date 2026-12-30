"""Measures of the Wyvern for the kit of flying beasts (art/models/humans/kit/fly.py, T703): 4.0 m long, half of it tail, 1.78 m to the horns, two legs, span 4.6 m."""
U = dict(wbc2='AAWY', stands=2, sheets={}, name='Wyvern', slug='wyvern', height=1.78, view=5.4)
FLY = dict(
    name='Wyvern', long=4.0, back=1.05, strike=('foot_l', 'foot_r', 'ball_l', 'ball_r'),
    line=[('tail_04', (2.25, .79)), ('tail_03', (1.65, .79)), ('tail_02', (1.05, .80)), ('tail_01', (.48, .88)), ('pelvis', (.18, .92)), ('spine_01', (-.02, .95)), ('spine_02', (-.24, 1.02)), ('neck_01', (-.39, 1.16)), ('neck_02', (-.48, 1.33)), ('head', (-.60, 1.50))], ends=((3.05, .79), (-.95, 1.42)),
    leg=[('thigh', (.21, .07, .88)), ('calf', (.21, -.03, .56)), ('foot', (.22, .20, .43)), ('ball', (.22, .10, .12))], foot=(.23, -.20, .04), thigh=(.62, 1.02, .16, .26),
    wing=dict(root=(.17, -.16, 1.08), spread=2.15, joints=(.72, 1.42), lead=.20, in_=.06, soft=.22),
    crest=lambda x, y, z: (z > 1.56) | (y < -.72),
)
