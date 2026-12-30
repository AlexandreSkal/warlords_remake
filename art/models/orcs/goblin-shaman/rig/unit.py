"""Measures of the Goblin Shaman for the kit (art/models/humans/kit), used with KIT_UNITS=art/models/orcs (T680). Facing -Y, T-pose.

He is the Goblin (../../goblin/rig/unit.py) with a crown of feathers: built 1.80 m tall without it, 2.256 m with it, and drawn at `size` .75 as he is.
What is his own: the staff, the apron of bones with two bones of its own, the crystal."""
import os, runpy

U = dict(runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../goblin/rig/unit.py'))['U'])
APRON = lambda x, y, z: (y < -.0777) & (z > .39) & ((z < .955) | (z < .99) & (abs(x) > .112)) & (abs(x) < .124)   # its upper corners stand beside the buckle
GEM = lambda x, y, z: (y < -.069) & (z > 1.16) & (z < 1.285) & (abs(x) < .024)
HAIR = lambda x, y, z: (z > 1.30) & (z < 1.72) & (abs(x) < .20)                 # nape and wisps beside the jaw
U.update(
    wbc2='AONX', name='GoblinShaman', slug='goblin-shaman', height=2.2563, piece='staff', view=4.6,
    fit={'staff': (2.20, (0, 0, -.4985))}, hold=.86, tall=2.19,                   # metres and origin of the light staff: its foot
    hang=dict(mask=APRON, joints=[(0, -.0858, .945), (0, -.0858, .6733), (0, -.0858, .405)], half=.12),
    keep=lambda x, y, z: APRON(x, y, z) or GEM(x, y, z) or HAIR(x, y, z),                          # small pieces the folds are not merged with
    lumps=[GEM], locks=HAIR,
    flat=.60, neck=.35,                                                         # lying on his face the crown stands up behind his head
)
