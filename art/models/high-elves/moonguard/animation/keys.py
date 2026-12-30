"""Clips of the Moonguard (T703), read by art/models/humans/kit/make_clips.py: those of every elven archer (../../units/archer.py), but he sinks to one knee to shoot,
and he converts a building as in WBC2, the bow lifted over his head, where it glows."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../units'))
import archer
G = archer.clips(leg=.870, shoulder=1.490, arm=1.22, brace=.108, kneel=True); globals().update(G); own = G['own']
RAISE = dict(ride=(0,), pelvis=(0, 0, -.010), hips=(-6, 0, 0), chest=(-8, -5, 0), head=(4, -14, 0), hold=(.300, .260, 2.130), up=(.05, -.98, .10), rune=(.40, 0, .92), er=(-.2, .9, -.2), shoulders=(0, 0, 14, 0), spread=(0, 10))
SWAY = {**RAISE, 'chest': (4, -6, 0), 'head': (-2, -15, 0), 'hold': (.330, .220, 2.160), 'up': (.12, -.98, -.10)}
CLIPS = {**G['CLIPS'],
         # He lifts the bow level over his head and sways it slowly to both sides. Plays over and over.
         'Convert': dict(loop=False, source='own', mocap=G['E'].during(90, 2), over=True, keys={1: {}, 9: dict(ride=(.3,), chest=(-4, 0, 0), hold=(.420, .360, 1.300), up=(.60, -.50, .62), rune=(.70, .20, -.55), er=(-.5, .8, -.4), head=(2, -4, 0)), 18: RAISE, 32: SWAY, 46: RAISE, 60: SWAY, 70: RAISE, 80: dict(ride=(.3,), chest=(-4, 0, 0), hold=(.420, .360, 1.300), up=(.60, -.50, .62), rune=(.70, .20, -.55), er=(-.5, .8, -.4), head=(2, -4, 0)), 90: {}})}
