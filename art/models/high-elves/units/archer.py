"""The elven archer (T703): one set of clips for every bow, scaled to the body that shoots (Longbow, Moonguard; made for Gladewarden and Dark Archer too).

The bow is in the left hand: er belongs to that arm, el, lu, lf and lt to the right one, which draws; `at` turns places of a body 1.70 m tall into his.
Body and legs are captured (elf.py); in the shot his turn to the side and the draw come on top of the captured stance."""
import elf
from elf import AIR, ANKLE


def clips(leg, shoulder, arm, brace, kneel=False, run=17):
    """shoulder: its height; arm: how much longer his arm is than that of the Squire, whose shot this is; brace: from the bow to its string at rest; kneel: he goes down on a knee to shoot."""
    E = elf.Elf(leg, run=run); at = lambda f, l, u: (f * arm, l * arm, shoulder + (u - 1.262) * arm - .05); full = .43 * arm
    low = -.045
    REST = elf.rest(hold=at(.130, .350, .830), up=(.95, .10, .28), rune=(.27, .02, -.96), er=(-.8, .6, -.2), el=(-.3, -.9, -.4), slide=(.070,), lu=(-.05, -.34, -.94), lf=(.34, -.12, -.93), lt=(1, .1, .3), ru=(.2, .9, -.3), rf=(.5, .8, -.1), rt=(0, 0, 1),
                    draw=(brace,), nock=(0,), arrow=(0,), tip=(.3, .2, .93))
    CARRY = dict(hold=at(.130, .345, .835), up=(.93, .10, .34), rune=(.33, .02, -.94)); RACE = dict(hold=at(.170, .350, .880), up=(.88, .10, .46), rune=(.46, .02, -.88))
    side = lambda s, z=0: dict(foot_l=(.09 * s, .19 - .04 * s, ANKLE + z, 0), foot_r=(-.09 * s, -.19, ANKLE, 0))
    own = dict(arms=(0, 1), ride=(0,))                                      # the right arm goes where the keys say, the bow stays where it is in the world
    AIM = dict(own, pelvis=(-.01, 0, low), hips=(-14, 0, 0), chest=(-16, -2, 0), head=(-2, 1, 0), hold=at(.585, -.030, 1.290), up=(0, -.10, 1), rune=(1, 0, 0), er=(-.1, .7, -.7), el=(-.5, -.9, .35), left=(1,), nock=(1,), arrow=(1,), draw=(full,), shoulders=(4, -12, 2, 2), **side(1))
    GONE = dict(AIM, nock=(0,), arrow=(0,), draw=(full + .004,)); SIGHT = dict(own, hips=(14, 0, 0), chest=(20, 0, 0), hold=at(.300, .300, .970), up=(-.06, -.08, 1), rune=(.98, .10, -.06), lu=(.58, -.72, .38), lf=(.34, .56, .75), lt=(-.75, -.2, -.3), shoulders=(0, 4, 0, 8))
    # inside: the forearm that draws lies along chest and cheek
    CLIPS = {
        'Walk': dict(loop=True, source='own', mocap=E.walk, drop=.020, swing=.30, keys={1: CARRY, E.walk.frames + 1: CARRY}),
        # The way to move at his balance speed (T189)
        'Run': dict(loop=True, source='own', mocap=E.run, drop=.010, swing=.35, grip=.25, lock=True, keys={1: RACE, E.run.frames + 1: RACE}),
        'Idle': dict(loop=True, source='stand', mocap=E.stand, keys={1: {}, E.stand.frames + 1: {}}),
        # The right hand goes back to the quiver, brings an arrow, draws to the cheek and lets go
        'Attack': dict(loop=False, source='own', release=25, mocap=E.during(44), over=True, keys={
            1: {},
            6: dict(own, ride=(.4,), pelvis=(0, 0, -.015), hips=(-2, 0, 0), chest=(-2, 0, 0), head=(-2, 0, 0), hold=at(.260, .410, .930), up=(.62, -.02, .78), rune=(.78, .05, -.62), lu=(.20, -.86, .46), lf=(.02, -.10, .99), lt=(.5, .8, .2), shoulders=(0, 0, 0, 6), **side(.4, .035)),
            11: dict(own, pelvis=(0, 0, -.030), hips=(-5, 0, 0), chest=(-3, 0, 0), head=(-3, 0, 0), hold=at(.400, .200, 1.030), up=(-.10, -.20, .97), rune=(.99, .05, -.10), lu=(.06, -.62, .78), lf=(-.62, .42, .66), lt=(-.5, .5, -.6), shoulders=(0, -4, 0, 14), **side(1)),
            12: dict(own, pelvis=(0, 0, -.032), hips=(-6, 0, 0), chest=(-4, 0, 0), head=(-3, 0, 0), hold=at(.420, .185, 1.050), up=(-.09, -.18, .98), rune=(.99, .05, -.08), lu=(.02, -.70, .72), lf=(-.52, .28, .80), lt=(-.5, .5, -.6), arrow=(1,), tip=(-.2, -.35, -.9), shoulders=(0, -4, 0, 14), **side(1)),
            15: dict(own, pelvis=(0, 0, -.038), hips=(-9, 0, 0), chest=(-8, 0, 0), head=(-3, 1, 0), hold=at(.500, .100, 1.180), up=(-.04, -.14, .99), rune=(1, .02, -.04), lu=(.38, -.88, .30), lf=(.80, .12, .60), lt=(-.3, .8, .4), left=(.35,), arrow=(1,), tip=(.55, .25, .60), el=(-.2, -.9, .2), shoulders=(2, -4, 0, 8), **side(1)),
            18: {**AIM, 'hips': (-12, 0, 0), 'chest': (-12, 0, 0), 'hold': at(.540, .015, 1.240), 'draw': (brace + .01,), 'el': (-.2, -.9, .1), 'shoulders': (3, 2, 0, 0)},
            22: AIM, 24: {**AIM, 'draw': (full + .004,)}, 25: GONE, 27: {**GONE, 'hold': at(.590, -.025, 1.280)},
            31: {**GONE, 'hold': at(.570, .090, 1.240), 'up': (.02, -.10, .99), 'left': (.7,), 'lu': (.05, -.75, -.65), 'lf': (.60, .05, .50), 'lt': (-.3, .8, .4)},
            34: {**GONE, 'left': (.3,), 'hold': at(.500, .390, 1.110), 'up': (.30, -.06, .95), 'rune': (.95, .03, -.30), 'er': (-.5, .7, -.5), 'hips': (-10, 0, 0), 'chest': (-10, 0, 0), 'lu': (.10, -.72, -.68), 'lf': (.62, -.05, .10), 'lt': (.1, .8, .4), 'draw': (brace,)},
            38: dict(own, ride=(.4,), pelvis=(0, 0, -.018), hips=(-5, 0, 0), chest=(-4, 0, 0), head=(-2, 0, 0), hold=at(.250, .430, .960), up=(.60, 0, .83), rune=(.83, .05, -.55), lu=(.02, -.46, -.88), lf=(.55, -.02, -.60), lt=(.6, .5, .5), **side(.4, .030)),
            44: {}}),
        # Now and then he sets the bow upright before him and shades his eyes to look along the hills
        'IdleScout': dict(loop=False, source='own', mocap=E.during(76, 2), over=True, keys={
            1: {}, 12: {**SIGHT, 'lu': (.36, -.52, -.62), 'lf': (.60, .22, .72), 'lt': (-.6, .7, .2), 'shoulders': (0, 0, 0, 0), 'chest': (14, 0, 0)}, 22: {**SIGHT, 'chest': (28, -1, 0), 'head': (14, -3, 0)}, 36: {**SIGHT, 'head': (-2, -3, 0)}, 50: {**SIGHT, 'chest': (8, -1, 0), 'head': (-24, -2, 0)},
            62: {**SIGHT, 'lu': (.36, -.52, -.62), 'lf': (.60, .22, .60), 'lt': (-.6, .7, .2), 'shoulders': (0, 0, 0, 0), 'head': (-6, 0, 0)}, 76: {}}),
        # Struck, he rears up, goes to his knees and falls on his face; the bow lands beside him
        'Death': dict(loop=False, source='own', settle=34, lay=(28, 38, .04), nod=[(1, 0), (28, 0), (38, 14), (52, 14)], mocap=E.on_face, keys={
            1: {}, 4: dict(hold=at(.240, .520, .980), up=(.86, .34, .38), rune=(.38, 0, -.86)), 8: dict(hold=at(.260, .640, 1.250), up=(.74, .45, .50), rune=(.50, 0, -.74)), 11: dict(loose=(.5,), hold=at(.120, .720, 1.450), up=(.40, .45, .80), rune=(.85, 0, -.42)), 15: dict(AIR, hold=at(-.250, .760, 1.500), up=(-.10, .45, .88), rune=(.90, .3, .1)), 20: dict(AIR, hold=at(-.200, .960, 1.000), up=(-.55, .60, .50), rune=(.50, .60, .60)),
            26: dict(AIR, hold=(-.150, 1.150, .280), up=(-.80, .55, .10), rune=(.57, .82, .10)), **{f: dict(AIR, hold=(-.150, 1.200, .040), up=(-.82, .57, 0), rune=(.57, .82, 0), floor=(1,), spread=(0, a)) for f, a in ((31, -25), (34, -30), (38, -20), (42, -10), (52, -10))}}),
    }
    if kneel:                                                                # one knee nearly on the ground: the front foot a step ahead, the hips low
        for f in (15, 18, 22, 24, 25, 27, 31):
            deep = {15: .5, 31: .75}.get(f, 1); k = CLIPS['Attack']['keys'][f]; x, y, z = k['hold']
            CLIPS['Attack']['keys'][f] = {**k, 'pelvis': (-.02, 0, low - .20 * deep), 'foot_l': (.09 + .16 * deep, .15, ANKLE, 0), 'foot_r': (-.09 - .14 * deep, -.19, ANKLE, 0), 'hold': (x, y, z - .19 * deep)}
    return dict(FOOT_OUT=elf.FOOT_OUT, ANKLE=ANKLE, LEG=leg, REST=REST, CLIPS=CLIPS, DROPS=9, LIMITS={'Attack': dict(arm=.40, spin=60, inside=.19), 'Death': dict(arm=.40, trunk=.30, spin=60, inside=.18)}, E=E, at=at, own=own, side=side)
