"""What the Dragon Knight does his own way; the rest is in ../../../humans/kit/ride_clips.py (T703)."""
STAND = dict(left=(.31, .20, -.13), le=(-.3, 1, -.7))                            # the forearm level: the long shield hangs with its point down
CLIPS = {'Attack': dict(source='own'), 'IdleRear': dict(source='own'), 'Death': dict(trunk=True)}      # no sheet of WBC2 is followed; the horse lies on its trunk, cloth and stirrup under it
# The hoof below stays out of the ground, its last kick is slower.
KEYS = {'Death': {22: dict(hl=(.30, 0, .08, 30)), 27: dict(hl=(.30, -.05, .38, 30), fl=(-.12, -.04, .36, 72)), 32: dict(hl=(.24, -.04, .34, 28), fl=(.10, -.02, .28, 46)), 36: dict(hl=(.18, -.06, .38, 24), hr=(.16, 0, .13, 26), fl=(.04, 0, .26, 54)),
                  41: dict(hl=(.18, -.03, .32, 27), hr=(.08, 0, .16, 36)), 47: dict(hl=(.16, 0, .30, 27), neck=(8, -2), head=(-4, -4), tail=(33, -10)), **{f: dict(hl=(.16, 0, .30, 27), neck=(16, 21), head=(4, 16), tail=(34, -20)) for f in (57, 72)}}}      # the head comes down to the ground
