"""Clips of the Goblin Shaman after the WBC2 unit AONX (T680), read by art/models/humans/kit/make_clips.py; the words of a key are explained there.
He stands, walks, runs and falls with the captured motion of the Goblin (../../goblin/animation/keys.py); the keys here carry the staff. His attack is a spell:
the two-handed push of the Dwarf RuneLord (animation/attack v002) on the stoop of the Goblin, after sheet f."""
import os, runpy

G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../goblin/animation/keys.py'))
FOOT_OUT, ANKLE, LEG, STAND, WALK, RUN, FALL, CUT = (G[k] for k in ('FOOT_OUT', 'ANKLE', 'LEG', 'STAND', 'WALK', 'RUN', 'FALL', 'CUT'))
DROPS = 9                                                        # Death: from this frame the staff is out of his hand
BOTH = {'Attack': (12, 34)}                                      # both hands on the staff
LIMITS = {'Attack': dict(arm=.30, trunk=.20), 'Death': dict(arm=.40, trunk=.30, spin=65)}

# Stand: stooped, the staff level at his right side, its rings ahead
REST = dict(G['REST'], hold=(.100, -.440, .930), up=(.985, .03, .12), rune=(.12, -.15, -.98))
LOW = dict(hold=(.060, -.440, .940), up=(.99, .02, .08), rune=(.08, -.12, -.98))
RACE = dict(hold=(.060, -.440, 1.000), up=(.98, .0, .16), rune=(.16, -.10, -.98))
E_ = dict(er=(-.5, -.8, -.2), el=(-.2, .8, -.6), ride=(0,), palm=(0, 1, -.2))
RAISE = dict(E_, left=(1,), slide=(.30,), hold=(.440, -.190, 1.130), up=(.30, .05, .95), rune=(.95, 0, -.30), chest=(6, -8, 0), head=(0, -8, 0), pelvis=(-.02, 0, .0))
PUSH = dict(E_, left=(1,), slide=(.30,), hold=(.500, -.200, .900), up=(.97, .10, .22), rune=(.22, 0, -.97), pelvis=(.06, 0, -.110), hips=(4, 4, 0), chest=(8, 8, 0), head=(0, -6, 0), foot_l=(.20, .19, ANKLE, 0))
DOWN = G['DOWN']
AIR = dict(loose=(1,), ride=(0,))
CLIPS = {
    # Sheet w: a stooped, swaying stride, the staff level at his side.
    'Walk': dict(loop=True, source='w', mocap=WALK, drop=.020, swing=1, keys={1: LOW, WALK.frames + 1: LOW}),
    # The way to move at his balance speed (T189)
    'Run': dict(loop=True, source='own', mocap=RUN, drop=.010, swing=.6, grip=.25, lock=True, toes=.55, keys={1: RACE, 5: RACE, 10: dict(RACE, spread=(-14, 0)), RUN.frames + 1: RACE}),
    'Idle': dict(loop=True, source='stand', mocap=STAND, keys={1: {}, STAND.frames + 1: {}}),
    # Sheet f: lifts the staff upright before him, sinks and pushes its head at the enemy with both hands. The spell leaves it on frame 21.
    'Attack': dict(loop=False, source='f', release=21, mocap=STAND, over=True, keys={
        1: {}, 5: dict(ride=(.5,), hold=(.300, -.330, .930), up=(.80, .06, .60), rune=(.60, 0, -.80), chest=(4, -3, 0)),
        9: dict(E_, left=(.5,), slide=(.30,), hold=(.440, -.240, 1.060), up=(.36, .05, .93), rune=(.93, 0, -.36), chest=(6, -7, 0), head=(0, -6, 0)),
        12: RAISE, 15: {**RAISE, 'hold': (.430, -.190, 1.170), 'foot_l': (.08, .19, ANKLE + .07, 0)}, 18: {**PUSH, 'hold': (.450, -.195, 1.000), 'up': (.80, .08, .60), 'rune': (.60, 0, -.80), 'pelvis': (.03, 0, -.060)},
        21: PUSH, 25: {**PUSH, 'pelvis': (.065, 0, -.120), 'hold': (.510, -.200, .890)}, 31: PUSH, 34: {**PUSH, 'pelvis': (.04, 0, -.080), 'hold': (.450, -.220, .910)},
        39: dict(ride=(.6,), hold=(.250, -.360, .930), up=(.96, .06, .20), rune=(.20, 0, -.96), pelvis=(.01, 0, -.030), chest=(3, 2, 0), foot_l=(.08, .19, ANKLE + .06, 0)), 45: {}}),
    # Sheet d: he throws up his arms, the staff flies over his head, he falls on his face and it comes down before him at his right.
    'Death': dict(loop=False, source='d', settle=33, splay=(22, 34, .50), mocap=FALL, steps={'_l': [(1, 1), (6, 26)], '_r': [(1, 6), (12, 27)]}, lift=.16, nod=[(1, 0), (6, 0), (12, 0), (20, 0), (28, 25), (34, 35), (48, 35)], keys={
        1: {}, 5: dict(trace=(.6,), up=(.80, -.10, .60), rune=(.60, 0, -.80)), 9: dict(trace=(1,), up=(.20, -.35, .92), rune=(.92, 0, -.20)), 12: dict(AIR, hold=(.150, -.700, 1.900), up=(-.50, -.30, .80), rune=(.80, 0, .50)),
        16: dict(AIR, hold=(.220, -.800, 1.900), up=(-.95, -.25, .15), rune=(.15, 0, .95)), 20: dict(AIR, hold=(.330, -.860, 1.500), up=(-.60, -.35, -.72), rune=(-.72, 0, .60)), 24: dict(AIR, hold=(.450, -.880, .900), up=(.35, -.40, -.85), rune=(-.85, 0, -.35)),
        27: dict(AIR, hold=(.550, -.860, .500), up=(.90, -.35, -.25), rune=(-.25, 0, -.95)), **{f: dict(DOWN, hold=(.600, -.840, .040), up=(.95, -.30, 0), rune=(0, 0, -1), floor=(1,)) for f in (30, 48)}}),
}
