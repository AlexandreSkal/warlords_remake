"""Clips of the Giant Bat (T671): flight and fall of the Firebat, which has the same bones, and a bite of its own.

blender -b --factory-startup --python-exit-code 1 -P make_clips.py -- <dir with giant-bat.blend> <out dir>
Writes giant-bat-clips.blend and clips.json. How the keys are written: dwarves/aafb/animation/make_clips.py.
"""
import importlib.util, os
HERE = os.path.dirname(os.path.abspath(__file__)); spec = importlib.util.spec_from_file_location('firebat_clips', os.path.join(HERE, '../../../dwarves/aafb/animation/make_clips.py'))
fb = importlib.util.module_from_spec(spec); spec.loader.exec_module(fb); wing = fb.wing

# Rears up with the wings high, drops on its enemy with the mouth open, the neck shoots forward and the jaws shut on `hit`; it tears
# with two shakes of the head, and one deep beat lifts it back. WBC2 (AABAf): wings high, head down and forward, then the beat.
BITE = dict(last=34, events={'hit': 15}, both={
    'at': {5: (0, .17, 2.12), 11: (0, -.20, 1.64), 15: (0, -.44, 1.36), 18: (0, -.38, 1.33), 24: (0, -.06, 1.80), 29: (0, .02, 2.05)},
    'body': {5: (-16, 0, 0), 11: (24, 0, 0), 15: (18, 0, 0), 19: (6, 0, 0), 24: (-15, 0, 0), 29: (-10, 0, 0)}, 'chest': {5: (-6, 0, 0), 11: (8, 0, 0), 15: (4, 0, 0), 20: (4, 0, 0), 25: (-3, 0, 0)},
    'neck': {5: (-22, 0, 0), 10: (10, 0, 0), 14: (2, 0, 0), 17: (6, 0, 9), 19: (8, 0, -9), 21: (8, 0, 3), 24: (4, 0, 0)},
    'head': {5: (14, 0, 0), 10: (-20, 0, 0), 14: (0, 0, 0), 17: (8, 8, 9), 19: (10, -8, -9), 21: (10, 3, 3), 24: (9, 0, 0)},
    'jaw': {5: (2,), 9: (24,), 12: (34,), 13: (32,), 15: (3,), 18: (5,), 21: (3,), 24: (0,)}, 'ears': {5: (-4, 0), 11: (-32, 0), 18: (-26, 0), 25: (0, 0)},
    'wing': {5: wing((30, 6, 10), (16, 0, 8), (18, 0, 10), (14, 0, 6)), 10: fb.HIGH, 15: wing((27, -2, 2), (12, 0, 0), (8, 0, 0), (6, 0, 0)), 21: fb.LOW,
             24: wing((-20, 0, 0), (-10, 0, 0), (-16, 0, 6), (-20, 0, 6)), 29: wing((14, 3, 0), (2, 0, -2), (-6, 0, 8), (-12, 0, 6))}})
KEYS = {'Attack': BITE, 'Death': fb.KEYS['Death']}                                 # WBC2 lets it burst; the owner's rule is the deed, not that sprite: it dies as an animal and falls

if __name__ == '__main__': fb.main('giant-bat.blend', 'giant-bat', fb.LOOPS, KEYS)
