"""Parts, joints and wing bones of the Harpy, shared by the scripts of this folder (T561).

Metres, facing -Y, +X is her left, claws at 0. The 23 bones of art/pipeline/skeletons/humanoid.json keep names, parents and
axes; only the joints are hers. Her legs are those of a bird: the calf runs back to the high heel, `foot` is the thin
shank down from it and `ball` the three front toes. Four bones more for each wing, 31 in all.
"""
from mathutils import Matrix

TURN = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))                        # the light set faces +X
PARTS = ['body', 'wing_l', 'wing_r']
LIGHT = {'body': 'body_light', 'wing_l': 'wing_left_light', 'wing_r': 'wing_light'}            # names in light-set.glb
J = {'pelvis': (0, .000, .800), 'spine_01': (0, -.010, .890), 'spine_02': (0, -.020, .980), 'spine_03': (0, -.015, 1.070), 'neck_01': (0, .015, 1.215), 'head': (0, .010, 1.310),
     'clavicle_l': (.035, .015, 1.180), 'upperarm_l': (.165, .015, 1.180), 'lowerarm_l': (.400, .018, 1.168), 'hand_l': (.580, .020, 1.178),
     'thigh_l': (.085, -.010, .770), 'calf_l': (.110, -.135, .495), 'foot_l': (.165, .160, .440), 'ball_l': (.143, .005, .135)}
WING = [(.095, .080, 1.230), (.380, .105, 1.330), (.720, .110, 1.170), (1.010, .095, .900)]; TIP = (1.245, .050, .600)
WINGS = {s: [f'wing_{s}_{i:02d}' for i in (1, 2, 3, 4)] for s in 'lr'}
TWIST = (.400, .575)                                                                           # the forearm takes the turn of the hand between elbow and wrist
KNUCKLE, CURL, REACH = .655, 48, .115                                                          # where the fingers start to bend, degrees at the claw tips, metres to them
