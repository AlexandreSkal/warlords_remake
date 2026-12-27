"""Parts, joints and bones of the Firebat, shared by the scripts of this folder (T527; method of the Dragon, T506).

Metres, facing -Y, +X is the bat's left, belly on the floor. At rest the axes of the body, neck, head and ear bones are
those of the world: a turn + about X dips the front. The arm bones have +Y straight out to the side, so their beat turns
round the length of the body; the finger has +Y to its own end. All wing bones have +Z out of the upper side. Both wings
alike: + about X raises; about Y and Z the right wing takes the opposite sign.
"""
from mathutils import Matrix, Vector as V

SPAN = 2.6
TURN = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))                        # the light set faces +X
PARTS = ['body', 'wing_r', 'wing_l']
LIGHT = {'body': 'body_light', 'wing_r': 'wing_light', 'wing_l': 'wing_left_light'}            # names in light-set.glb
LEVEL = Matrix.Identity(3); UP = V((0, 0, 1))

# The mouth, measured on the painted line: (y, z) from the snout to the corner.
MOUTH = [(-.515, .1372), (-.506, .1373), (-.490, .1380), (-.474, .1395), (-.458, .1410), (-.440, .1421)]
HINGE = (0, -.432, .1425)

# name, parent, joint, axes; parents first. Names of the humanoid skeleton where the part is the same.
BONES = [(n, p, V(at), LEVEL) for n, p, at in (
    ('root', None, (0, 0, 0)), ('pelvis', 'root', (0, .12, .19)), ('spine_01', 'pelvis', (0, -.03, .19)),
    ('neck_01', 'spine_01', (0, -.24, .165)), ('head', 'neck_01', (0, -.33, .175)), ('jaw', 'head', HINGE))]
EAR = ((.058, -.345, .235), (.213, -.405, .423))                                                # root and tip
# The left arm along the front edge: shoulder, elbow, wrist, bend of the outer arm; then the end of the one finger.
ARM = [(.150, -.112, .203), (.400, -.140, .238), (.665, -.185, .283), (1.000, -.140, .246)]; TIP = (1.300, -.070, .210)
FINGER = (.661, .306, .017)
for s, k in (('l', 1), ('r', -1)):
    side = lambda p: V((k * p[0], p[1], p[2])); out = Matrix((V((0, -k, 0)), V((k, 0, 0)), UP)).transposed()
    BONES.append((f'ear_{s}', 'head', side(EAR[0]), LEVEL))
    BONES += [(f'wing_{s}_0{i + 1}', f'wing_{s}_0{i}' if i else 'spine_01', side(p), out) for i, p in enumerate(ARM)]
    y = (side(FINGER) - side(ARM[2])).normalized(); z = (UP - y * UP.dot(y)).normalized()
    BONES.append((f'wing_{s}_05', f'wing_{s}_03', side(ARM[2]), Matrix((y.cross(z), y, z)).transposed()))
