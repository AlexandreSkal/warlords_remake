"""Parts, joints and bones of the Dragon, shared by the scripts of this folder (T506; method of the Eagle, T351).

Metres, facing -Y, +X is the dragon's left, claws of the hind feet on the floor. At rest the axes of the body, neck,
tail and leg bones are those of the world: a turn + about X dips the front. Arm, hand and outer front finger have +Y
straight out to the side, so their beat turns round the length of the body; the three fingers that cross the skin have
+Y to their own end. All wing bones have +Z out of the upper side. Both wings alike: + about X raises; about Y and Z
the right wing takes the opposite sign.
"""
from mathutils import Matrix, Vector as V

SPAN = 5.6
TURN = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))                        # the light set faces +X
PARTS = ['body', 'wing_r', 'wing_l']
LIGHT = {'body': 'body_light', 'wing_r': 'wing_light', 'wing_l': 'wing_left_light'}            # names in light-set.glb
LEVEL = Matrix.Identity(3); UP = V((0, 0, 1))

# The mouth, from the painted line of make_body.py: (y, z) from the snout to the corner.
MOUTH = [(-1.440, .768), (-1.412, .761), (-1.388, .766), (-1.315, .786), (-1.252, .802), (-1.194, .813), (-1.146, .811), (-1.108, .815)]
HINGE = (0, -1.075, .812)

# name, parent, joint, axes; parents first. Names of the humanoid skeleton where the part is the same.
BONES = [(n, p, V(at), LEVEL) for n, p, at in (
    ('root', None, (0, 0, 0)), ('pelvis', 'root', (0, .36, .71)), ('spine_01', 'pelvis', (0, .02, .69)),
    ('neck_01', 'spine_01', (0, -.50, .71)), ('neck_02', 'neck_01', (0, -.72, .745)), ('head', 'neck_02', (0, -.94, .83)), ('jaw', 'head', HINGE),
    ('tail_01', 'pelvis', (0, .68, .69)), ('tail_02', 'tail_01', (0, 1.15, .675)), ('tail_03', 'tail_02', (0, 1.62, .672)))]
# Lines of the left wing along its painted bones, from make_wing.py: x, y, z. The wrist is the root of the fan.
WRIST = (.815, -.512, .787)
ARM = [(.204, -.191, .719), (.326, -.231, .726), (.540, -.359, .756), WRIST]
FINGERS = [[WRIST, (1.456, -.408, .759), (2.073, -.286, .719), (2.281, -.099, .671), (2.788, .570, .493)],      # the front edge
           [WRIST, (1.212, -.283, .738), (1.523, -.063, .677), (1.640, .496, .524), (1.603, .890, .435)],
           [WRIST, (.946, -.252, .735), (1.032, .001, .677), (1.044, .588, .518), (.979, .967, .435)],
           [WRIST, (.714, -.237, .732), (.633, .007, .677), (.473, .359, .506), (.357, .551, .435)]]            # the one beside the thigh
KNEE = 2                                                                                                      # the front finger bends here
FORE = [('upperarm', (.165, -.360, .660)), ('lowerarm', (.187, -.335, .500)), ('hand', (.180, -.350, .310))]
HIND = [('thigh', (.190, .340, .680)), ('calf', (.220, .300, .555)), ('foot', (.213, .470, .395))]
ENDS = {'hand': (.182, -.375, .160), 'foot': (.213, .430, .010)}
for s, k in (('l', 1), ('r', -1)):
    side = lambda p: V((k * p[0], p[1], p[2])); out = Matrix((V((0, -k, 0)), V((k, 0, 0)), UP)).transposed()
    BONES += [(f'wing_{s}_01', 'spine_01', side(ARM[0]), out), (f'wing_{s}_02', f'wing_{s}_01', side(WRIST), out), (f'wing_{s}_03', f'wing_{s}_02', side(FINGERS[0][KNEE]), out)]
    for i in (1, 2, 3):
        y = (side(FINGERS[i][-1]) - side(WRIST)).normalized(); z = (UP - y * UP.dot(y)).normalized()
        BONES.append((f'wing_{s}_0{i + 3}', f'wing_{s}_02', side(WRIST), Matrix((y.cross(z), y, z)).transposed()))
    for leg, on in ((FORE, 'spine_01'), (HIND, 'pelvis')): BONES += [(f'{n}_{s}', f'{leg[i - 1][0]}_{s}' if i else on, side(p), LEVEL) for i, (n, p) in enumerate(leg)]
