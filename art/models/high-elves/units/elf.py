"""How the elves on foot stand, walk, run and fall (T703): captured motion for every one of them, for art/models/humans/kit/make_clips.py.

    E = elf.Elf(leg)          leg: metres from hip to ankle, straight
Slender and upright: a light guard with nearly straight knees, a proud walk, a long run. Gladewarden, Forestguard and the Dark Elves can take it as it is.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../pipeline/tools'))
from captured import Mocap, Take

FOOT_OUT, ANKLE = 8, .100
AIR = dict(loose=(1,), ride=(0,))


def rest(**more):
    """Everything an elf does not say himself."""
    return {**dict(pelvis=(0, 0, 0), hips=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), foot_l=(0, .19, ANKLE, 0), foot_r=(0, -.19, ANKLE, 0), er=(-.8, -.6, -.2), el=(-.4, .8, -.5), loose=(0,), floor=(0,), ride=(1,), left=(0,), slide=(0,), palm=(0, 1, 0),
                   lu=(.05, .40, -.92), lf=(.40, .10, -.90), lt=(1, 0, .3), ru=(.05, -.40, -.92), rf=(.40, -.10, -.90), rt=(1, 0, .3), shoulders=(0, 0, 0, 0)), **more}


class Elf:
    def __init__(self, leg, open=8, stance=.55, run=17, walk=26, reach=1.0, calm=0):
        def stand(**k): m = Mocap(leg, 'fight-stand', frames=52, reach=stance, side=.85, head=2, upright=4, up=.095, open=open, **k); m.press = True; return m
        self.stand, self._stand = stand(), stand
        self.walk = Mocap(leg, 'proud-walk', 'swing-shoulders-walk', mix=.3, frames=walk, reach=1.04, lift=1.1, head=2, open=open)
        self.run = Mocap(leg, 'athlete-run', frames=run, reach=reach, head=4, open=open + 2, calm=calm)
        self.on_face = Take(leg, self.stand, 'fall-on-face', [(1, 18), (8, 20.5), (12, 22.5), (16, 25), (20, 28), (24, 32), (28, 36), (31, 39), (34, 41.5), (38, 44.5), (43, 47), (52, 47)], into=(1, 9), at=(-.35, 0), open=open)
        self.on_back = Take(leg, self.stand, 'knocked-back', [(1, 0), (6, 1.2), (12, 4), (20, 8.5), (26, 13), (35, 20), (46, 20)], into=(1, 9))

    def during(self, last, loops=1):
        """The breathing stand under a deed of `last` frames, so that it ends as Idle begins."""
        return self._stand(times=[(1, 0), (last, self.stand.n * loops)])
