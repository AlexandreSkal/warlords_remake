"""Clips of the Hero of the High Elves (T703), read by art/models/humans/kit/make_clips.py; the words of a key are explained there. The sword is in her right hand, the standard of the moon
in her left one (hold2, up2, rune2: where the moon looks); body and legs are captured (../../units/elf.py)."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../units'))
import elf
from elf import AIR, ANKLE, FOOT_OUT

LEG = .830; E = elf.Elf(LEG, run=18, reach=.90, calm=.4)
DROPS = 9                                                        # Death: from this frame the sword is out of her hand
SWINGS = True                                                    # the blow comes across from over her shoulder
LIMITS = {'Attack': dict(arm=.42, spin=60), 'Death': dict(arm=.40, trunk=.30, spin=65, wrist=95)}

# Stand: the foot of the standard on the ground beside her, the sword low before her
REST = elf.rest(hold=(.270, -.330, 1.010), up=(.70, .10, .70), rune=(.70, .02, -.70), er=(-.8, -.6, -.2), hold2=(.300, .420, 1.060), up2=(-.03, .04, 1), rune2=(1, .10, .03), el=(-.6, .8, -.3), loose2=(0,), ride2=(0,))
# On the way the standard leans back over her left shoulder, the banner behind her
OVER = dict(hold=(.250, -.330, 1.040), up=(.75, .08, .65), rune=(.65, .02, -.75), hold2=(.320, .350, 1.170), up2=(-.40, .22, .88), rune2=(.88, .16, .40), el=(-.5, .9, -.4), ride2=(1,))
RACE = {**OVER, 'hold': (.260, -.350, 1.060), 'up': (.84, .06, .54), 'rune': (.54, .02, -.84), 'hold2': (.340, .380, 1.170), 'up2': (-.36, .24, .90), 'rune2': (.90, .16, .36)}
STEP = dict(foot_r=(.30, -.17, ANKLE, 0))
CUT = dict(ride=(0,), pelvis=(.110, 0, -.090), hips=(18, 3, 0), chest=(20, 6, 0), head=(-2, 0, 0), hold=(.680, -.110, 1.180), up=(1, .10, .02), rune=(.03, .40, -.92), er=(-.4, -.9, -.2), hold2=(.360, .600, 1.130), up2=(-.06, .12, 1), rune2=(1, .06, .06), shoulders=(6, 14, 4, 0), **STEP)
# The standard lifted high and swayed; the sword held low and away from her
HIGH = dict(pelvis=(0, 0, -.010), hips=(4, 0, 0), chest=(-6, -4, 0), head=(8, -8, 0), hold=(.220, -.470, .960), up=(.62, -.40, -.55), rune=(-.60, -.10, -.80), hold2=(.430, .370, 1.500), up2=(-.02, .28, .96), rune2=(1, .10, .02), el=(-.2, .9, -.5), shoulders=(0, 0, 14, 0))
LEAN = {**HIGH, 'hips': (0, 0, 0), 'chest': (8, -3, 0), 'head': (-6, -8, 0), 'hold2': (.450, .260, 1.500), 'up2': (.06, -.26, .96), 'rune2': (1, -.05, -.06)}


def topple(deg, loose):
    """The standard turns over its foot, which stays on the ground, and round its shaft, so that the cloth comes to lie flat."""
    a = math.radians(deg); w = math.radians(90 * min(max((deg - 15) / 60, 0), 1)); c = math.cos(w); return dict(loose2=(loose,), ride2=(0,), hold2=(.330, .400 + 1.050 * math.sin(a), 1.050 * math.cos(a) + .035 * math.sin(a)), up2=(0, math.sin(a), math.cos(a)), rune2=(c, .10 * c * math.cos(a) - math.sin(w) * math.cos(a), math.sin(w) * math.sin(a)))


CLIPS = {
    'Walk': dict(loop=True, source='own', mocap=E.walk, drop=.020, swing=.25, swing2=.08, keys={1: OVER, E.walk.frames + 1: OVER}),
    # The way to move at her balance speed (T189)
    'Run': dict(loop=True, source='own', mocap=E.run, drop=.010, swing=.25, swing2=.08, grip=.25, lock=True, keys={1: RACE, E.run.frames + 1: RACE}),
    'Idle': dict(loop=True, source='stand', mocap=E.stand, keys={1: {}, E.stand.frames + 1: {}}),
    # Lifts the sword back over the shoulder, steps in and cuts across; the standard stays up in the other hand
    'Attack': dict(loop=False, source='own', hit=15, mocap=E.during(36), over=True, keys={
        1: {}, 5: dict(ride=(.3,), pelvis=(-.020, 0, -.020), hips=(-8, 0, 0), chest=(-14, -1, 0), hold=(.200, -.420, 1.400), up=(.10, -.20, .97), rune=(.97, .10, -.08), er=(-.4, -1, 0), hold2=(.300, .440, 1.120), up2=(-.08, .08, 1), shoulders=(4, -6, 4, 6)),
        9: dict(ride=(0,), pelvis=(-.030, 0, -.030), hips=(-16, -2, 0), chest=(-24, -4, 0), head=(4, 0, 0), hold=(.090, -.410, 1.600), up=(-.52, -.50, .70), rune=(.80, -.20, .50), er=(-.2, -1, .2), hold2=(.310, .430, 1.150), up2=(-.12, .10, 1), foot_r=(.08, -.18, ANKLE + .07, 0), shoulders=(8, -10, 4, 12)),
        12: dict(ride=(0,), pelvis=(.060, 0, -.060), hips=(2, 1, 0), chest=(2, 2, 0), hold=(.420, -.270, 1.500), up=(.42, -.42, .80), rune=(.85, .30, -.42), er=(-.2, -1, 0), hold2=(.330, .550, 1.130), up2=(-.08, .12, .99), shoulders=(6, 4, 4, 6), foot_r=(.29, -.17, ANKLE + .02, 0)),
        15: CUT, 18: {**CUT, 'hold': (.600, .060, 1.060), 'up': (.80, .58, -.12), 'rune': (.20, .10, -.97), 'hips': (22, 3, 0), 'chest': (26, 6, 0)},
        24: dict(ride=(.2,), pelvis=(.070, 0, -.055), hips=(14, 2, 0), chest=(14, 3, 0), hold=(.440, -.120, 1.060), up=(.74, .40, .54), rune=(.55, .10, -.83), hold2=(.350, .570, 1.110), up2=(-.10, .10, 1), shoulders=(4, 6, 3, 0), **STEP),
        30: dict(ride=(.6,), pelvis=(.020, 0, -.020), hips=(5, 0, 0), chest=(5, 0, 0), hold=(.320, -.280, 1.030), up=(.70, .16, .70), rune=(.70, .04, -.70), hold2=(.310, .450, 1.080), foot_r=(.09, -.18, ANKLE + .05, 0)), 36: {}}),
    # Now and then she lifts the standard high and shows the moon to both sides
    'IdleStandard': dict(loop=False, source='own', mocap=E.during(68, 2), over=True, keys={1: {}, 14: HIGH, 30: LEAN, 46: HIGH, 58: dict(hold2=(.380, .400, 1.240), up2=(0, .06, 1), shoulders=(0, 0, 5, 0)), 68: {}}),
    # Sheet c: lifts the standard and waves it in wide sweeps over the mine she converts. Plays over and over.
    'Convert': dict(loop=False, source='own', mocap=E.during(84, 2), over=True, keys={
        1: {}, 10: HIGH, 20: {**LEAN, 'hold2': (.500, .200, 1.480), 'up2': (.12, -.52, .85)}, 32: {**HIGH, 'hold2': (.440, .470, 1.460), 'up2': (.02, .55, .84)}, 44: {**LEAN, 'hold2': (.500, .200, 1.480), 'up2': (.12, -.52, .85)}, 56: {**HIGH, 'hold2': (.440, .470, 1.460), 'up2': (.02, .55, .84)}, 66: HIGH,
        76: dict(hold2=(.380, .400, 1.240), up2=(0, .06, 1), shoulders=(0, 0, 5, 0)), 84: {}}),
    # Struck, she rears up, sinks to her knees and falls on her face; the standard she lets go of topples over to her left from where it stood
    'Death': dict(loop=False, source='own', settle=34, lay=(28, 38, .04), nod=[(1, 0), (28, 0), (38, 14), (52, 14)], mocap=E.on_face, keys={
        1: {}, 8: dict(trace=(1,), up=(.50, -.40, .77), rune=(.86, 0, -.50)), 11: dict(trace=(1,), loose=(.6,), up=(.05, -.92, .39), rune=(.95, 0, -.12)),
        15: dict(AIR, hold=(-.150, -.780, 1.600), up=(-.10, -.45, .88), rune=(.90, -.3, .1)), 20: dict(AIR, hold=(-.020, -1.000, 1.050), up=(-.65, -.50, .50), rune=(.50, -.60, .60)),
        26: dict(AIR, hold=(-.150, -1.150, .250), up=(-.80, -.55, -.10), rune=(.45, -.88, .10)), **{f: dict(AIR, hold=(-.150, -1.200, .040), up=(-.82, -.57, 0), rune=(.57, -.82, 0), floor=(1,)) for f in (31, 52)}},
        other={1: {}, 3: topple(1, 0), 6: topple(3, .45), 10: topple(9, 1), 14: topple(20, 1), 18: topple(38, 1), 22: topple(63, 1), 25: topple(88, 1), 27: topple(85, 1), 29: topple(89, 1), 52: topple(89, 1)}),
}
