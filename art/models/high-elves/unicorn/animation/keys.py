"""What the Unicorn does his own way; the gaits, the rearing and the fall are those of every horse, ../../../humans/kit/ride_clips.py (T703)."""
SPEED = dict(Run=606)                                                            # his balance speed
CLIPS = {
    # Lowers the head until the horn is level, draws back on his hind legs and drives it forward; then tosses the head up.
    'Attack': dict(source='own', loop=False, hit=16, keys={
        1: {}, 5: dict(body=(-.05, 0, -.03), turn=(0, -3, 0), neck=(-14, 4), head=(-4, 0), tail=(8, 6)),
        11: dict(body=(-.16, 0, -.10), turn=(0, 4, 0), back=(-2, 0), chest=(4, 0), neck=(34, 0), head=(22, 0), tail=(22, 8), fl=(-.02, 0, 0, 0), fr=(.06, 0, .13, 48)),
        14: dict(body=(.06, 0, -.09), turn=(0, 4, 0), chest=(5, 0), neck=(38, 0), head=(20, 0), tail=(26, 2), fl=(-.02, 0, 0, 0), fr=(.26, 0, .10, 20)),
        16: dict(body=(.22, 0, -.08), turn=(0, 2, 0), chest=(3, 0), neck=(34, 0), head=(14, 0), tail=(26, -4), fl=(.0, 0, 0, 8), fr=(.36, 0, 0, 0), hl=(0, 0, 0, 14), hr=(0, 0, 0, 14)),
        20: dict(body=(.20, 0, -.05), turn=(0, -3, 0), chest=(-4, 0), neck=(2, 5), head=(-8, 4), tail=(18, -8), fl=(.0, 0, 0, 6), fr=(.36, 0, 0, 0), hl=(0, 0, 0, 12), hr=(0, 0, 0, 12)),
        25: dict(body=(.10, 0, -.03), turn=(0, -2, 0), neck=(-8, 3), head=(-2, 2), tail=(10, -4), fr=(.24, 0, .08, 16), hl=(0, 0, 0, 5), hr=(0, 0, 0, 5)),
        31: dict(body=(.02, 0, -.018), neck=(-2, 0), fr=(.06, 0, .03, 8)), 38: {}}),
    'IdleRear': dict(source='own'), 'Death': dict(trunk=True),
}
# The hoof below stays out of the ground, its last kick is slower.
KEYS = {'Death': {22: dict(hl=(.30, 0, .08, 30)), 27: dict(hl=(.30, -.05, .38, 30), fl=(-.12, -.04, .36, 72)), 32: dict(hl=(.24, -.04, .34, 28), fl=(.10, -.02, .28, 46)), 36: dict(hl=(.18, -.06, .38, 24), hr=(.16, 0, .13, 26), fl=(.04, -.04, .32, 54)),
                  41: dict(hl=(.18, -.03, .32, 27), hr=(.08, 0, .16, 36)), 47: dict(hl=(.16, -.02, .33, 27), neck=(8, -2), head=(-4, -4), tail=(33, -10)), **{f: dict(hl=(.16, -.02, .33, 27), neck=(16, 17), head=(4, 12), tail=(34, -20)) for f in (57, 72)}}}      # the head comes down to the ground
