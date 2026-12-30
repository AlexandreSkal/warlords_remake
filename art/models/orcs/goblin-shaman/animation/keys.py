"""Clips of the Goblin Shaman after the WBC2 unit AONX (T680), read by art/models/humans/kit/make_clips.py; the words of a key are explained there.
He stands, walks, runs and falls with the captured motion of the Goblin (../../goblin/animation/keys.py); the keys here carry the staff. His attack is a spell:
the two-handed push of the Dwarf RuneLord (animation/attack v002) on the stoop of the Goblin, after sheet f."""
import os, runpy

G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../goblin/animation/keys.py'))
FOOT_OUT, ANKLE, LEG, STAND, WALK, RUN, FALL, CUT = (G[k] for k in ('FOOT_OUT', 'ANKLE', 'LEG', 'STAND', 'WALK', 'RUN', 'FALL', 'CUT'))
DROPS = 7                                                        # Death: from this frame the staff is out of his hand
BOTH = {'Attack': (12, 31)}                                      # both hands on the staff
LIMITS = {'Attack': dict(arm=.30, trunk=.20), 'Death': dict(arm=.40, trunk=.30, spin=65)}

# Stand: stooped, the staff level at his right side, its rings ahead
REST = dict(G['REST'], hold=(.100, -.440, .930), up=(.985, .03, .12), rune=(.12, -.15, -.98))
LOW = dict(hold=(.060, -.440, .940), up=(.99, .02, .08), rune=(.08, -.12, -.98))
RACE = dict(hold=(.060, -.440, 1.000), up=(.98, .0, .16), rune=(.16, -.10, -.98))
E_ = dict(er=(-.5, -.8, -.1), el=(-.2, .8, -.8), ride=(0,), slide=(.17,))
RAISE = dict(E_, left=(1,), hold=(.380, -.230, 1.080), up=(.30, .10, .95), rune=(.95, 0, -.30), palm=(-.55, -.70, .20), chest=(-12, -6, 0), head=(0, -6, 0), pelvis=(-.02, 0, 0))
PUSH = dict(E_, left=(1,), hold=(.420, -.260, .930), up=(.96, .17, .26), rune=(.26, .05, -.96), palm=(-.30, .10, .95), pelvis=(.05, 0, -.110), hips=(-4, 5, 0), chest=(-20, 8, 0), head=(0, -4, 0), foot_l=(.20, 0 + .19, ANKLE, 0))
DOWN = G['DOWN']
AIR = dict(loose=(1,), ride=(0,))
CLIPS = {
    # Sheet w: a stooped, swaying stride, the staff level at his side.
    'Walk': dict(loop=True, source='w', mocap=WALK, drop=.020, swing=1, keys={1: LOW, WALK.frames + 1: LOW}),
    # The way to move at his balance speed (T189)
    'Run': dict(loop=True, source='own', mocap=RUN, drop=.010, swing=.6, grip=.25, lock=True, toes=.55, keys={1: RACE, 5: RACE, 10: dict(RACE, spread=(-14, 0)), 12: dict(RACE, spread=(-22, 0)), RUN.frames + 1: RACE}),
    'Idle': dict(loop=True, source='stand', mocap=STAND, keys={1: {}, STAND.frames + 1: {}}),
    # Sheet f: lifts the staff upright before him, sinks and pushes its head at the enemy with both hands. The spell leaves it on frame 21.
    'Attack': dict(loop=False, source='f', release=21, mocap=STAND, over=True, keys={
        1: {},
        4: dict(arms=(.6, 0), lu=(.20, .60, -.75), lf=(.62, .25, -.62), ride=(.5,), hold=(.250, -.360, .930), up=(.80, .06, .60), rune=(.60, 0, -.80), chest=(-6, -2, 0), palm=(-.5, -.3, .5)),
        7: dict(arms=(.9, 0), lu=(.35, .60, -.70), lf=(.80, .02, -.08), ride=(.2,), hold=(.310, -.340, .970), up=(.64, .08, .76), rune=(.76, 0, -.64), chest=(-9, -3, 0), palm=(-.5, -.5, .4)), 9: {**RAISE, 'left': (.35,), 'arms': (1, 0), 'lu': (.50, .50, -.68), 'lf': (.80, -.20, .20), 'hold': (.350, -.290, 1.020), 'up': (.45, .10, .89), 'rune': (.89, 0, -.45)},
        12: RAISE, 15: {**RAISE, 'hold': (.370, -.230, 1.130), 'foot_l': (.08, .19, ANKLE + .07, 0)}, 18: {**PUSH, 'hold': (.390, -.250, 1.020), 'up': (.78, .15, .60), 'rune': (.60, 0, -.78), 'palm': (-.50, -.30, .60), 'pelvis': (.03, 0, -.060), 'chest': (-16, 2, 0)},
        21: PUSH, 25: {**PUSH, 'pelvis': (.055, 0, -.120), 'hold': (.430, -.260, .920)}, 31: PUSH, 34: {**PUSH, 'left': (.75,), 'arms': (1, 0), 'lu': (.45, .65, -.60), 'lf': (.88, .20, -.30), 'pelvis': (.04, 0, -.085), 'hold': (.380, -.275, .930), 'chest': (-16, 6, 0)},
        38: dict(left=(.15,), arms=(.8, 0), lu=(.20, .70, -.68), lf=(.70, .45, -.55), palm=(-.2, -.5, .8), ride=(.4,), hold=(.260, -.350, .930), up=(.97, .11, .21), rune=(.21, 0, -.97), pelvis=(.017, 0, -.045), chest=(-7, 3, 0), foot_l=(.10, .19, ANKLE + .06, 0)),
        40: dict(ride=(.6,), hold=(.200, -.380, .930), up=(.97, .08, .18), rune=(.18, 0, -.97), pelvis=(.01, 0, -.030), chest=(-4, 2, 0), foot_l=(.06, .19, ANKLE + .06, 0)), 45: {}}),
    # Sheet d: he throws up his arms, the staff flies over his head, he falls on his face and it comes down before him at his right.
    'Death': dict(loop=False, source='d', settle=33, splay=(22, 34, .50), mocap=FALL, steps={'_l': [(1, 1), (6, 26)], '_r': [(1, 6), (12, 27)]}, lift=.16, nod=[(1, 0), (6, 0), (12, 0), (20, 0), (28, 25), (34, 35), (48, 35)], keys={
        1: {}, 3: dict(trace=(.6,), up=(.86, .14, .50), rune=(.50, 0, -.86)), 5: dict(trace=(1,), up=(.52, .23, .82), rune=(.84, 0, -.52)), 6: dict(trace=(1,), up=(.35, .15, .92), rune=(.93, 0, -.35)), 10: dict(AIR, hold=(-.150, -.520, 1.850), up=(.02, .02, 1), rune=(1, 0, 0)),
        12: dict(AIR, hold=(.050, -.720, 2.080), up=(-.65, -.20, .73), rune=(.73, 0, .65)),
        16: dict(AIR, hold=(.300, -.880, 1.900), up=(-.95, -.25, -.15), rune=(-.15, 0, .95)), 20: dict(AIR, hold=(.420, -.960, 1.400), up=(-.50, -.30, -.80), rune=(-.80, 0, .50)), 24: dict(AIR, hold=(.560, -1.000, .800), up=(.45, -.30, -.80), rune=(-.80, 0, -.45)),
        27: dict(AIR, arms=(1, 0), lu=(.55, .80, -.25), lf=(.86, .50, -.10), hold=(.640, -1.000, .400), up=(.93, -.25, -.20), rune=(-.20, 0, -.93)), **{f: dict(DOWN, lu=(.25, .90, -.35), lf=(.82, .55, .03), hold=(.700, -.980, .040), up=(.97, -.22, .020), rune=(.02, 0, -1), floor=(1,)) for f in (30, 48)}}),
}
