"""What the Rider does his own way; the rest is in ../../../humans/kit/ride_clips.py (T651)."""
SPEED = dict(Run=606)                                                            # his balance speed (pace.of_unit)
# A thrust, not the cut of a sword (owner: each unit keeps its kind of attack; piercing). The spear comes down level at his hip, he draws it back, the horse
# steps in and he drives it forward and down past its right shoulder with the weight of his body; `hit` frame 15.
LOW = dict(up=(.96, -.06, -.26), edge=(0, -.5, -.85), er=(-.9, -.5, -.2))
CLIPS = {'Attack': dict(source='own', loop=False, hit=15, keys={
    1: {}, 5: dict(body=(-.02, 0, -.02), turn=(0, -1, 0), neck=(-3, 0), head=(3, 0), seat=(-2, -8, 0), hold=(.20, -.40, -.16), up=(.70, -.10, .60), edge=(.5, -.3, -.8), look=(2, 4)),
    9: dict(body=(-.05, .01, -.05), turn=(0, -3, 1), chest=(-2, 0), neck=(-8, 3), head=(6, 0), tail=(10, 8), fr=(.10, 0, .14, 36), seat=(-6, -24, 2), look=(6, 12), hold=(-.14, -.44, -.20), **LOW),
    13: dict(body=(.02, .01, -.05), turn=(0, 0, 1), neck=(-2, 4), head=(4, 0), tail=(12, 4), fr=(.20, 0, .05, 8), seat=(6, -4, -3), look=(8, 4), hold=(.22, -.40, -.16), **LOW),
    15: dict(body=(.07, .01, -.06), turn=(0, 2, 2), neck=(3, 6), head=(4, 0), tail=(8, 0), fr=(.20, 0, 0, 0), seat=(20, 16, -8), look=(2, -6), hold=(.52, -.34, -.14), up=(.95, -.04, -.30), edge=(0, -.5, -.85), er=(-.6, -.6, -.4)),
    19: dict(body=(.06, .01, -.055), turn=(0, 2, 1), neck=(4, 4), head=(2, 0), fr=(.20, 0, 0, 0), seat=(18, 14, -7), look=(2, -6), hold=(.49, -.34, -.15), up=(.95, -.04, -.30), edge=(0, -.5, -.85), er=(-.6, -.6, -.4)),
    26: dict(body=(.02, 0, -.03), turn=(0, 0, 0), neck=(2, 2), fr=(.12, 0, .07, 12), seat=(6, 0, -3), look=(2, 0), hold=(.22, -.38, -.18), up=(.80, -.10, .40), edge=(.4, -.3, -.85)),
    36: {}})}
# The heavy legs with their long hair stretch when the horse rears: its knees bend less. The stone head of the spear lies on its flat side.
KEYS = {'IdleRear': {20: dict(fr=(.12, 0, .92, 80)), 27: dict(fl=(.12, 0, .88, 78))}}
CLIPS['Death'] = dict(lie=((.80, -.60, 0), (0, 0, 1)))
CLIPS['IdleRear'] = dict(source='own')                                           # no sheet of WBC2 is followed
