"""Parts, joints and bones of the Eagle, shared by the scripts of this folder (T351).

Metres, facing -Y, +X is the bird's left, toes on the floor. At rest the axes of the body, head, tail and
leg bones are those of the world: a turn + about X dips the front. The wing bones have +Y to the wing tip
and +Z out of the upper side, which looks up and a little to the rear, so a beat goes down and forward.
Both wings alike: + about X raises; about Y and Z the right wing takes the opposite sign.
"""
import math
from mathutils import Matrix, Vector as V

SPAN = 2.6
TURN = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))                        # the light set faces +X
PARTS = ['body', 'wing_l', 'tail', 'wing_r']
LEVEL = Matrix.Identity(3); UP = V((0, math.sin(math.radians(22)), math.cos(math.radians(22))))   # out of the wing
# name, parent, joint, axes; parents first. Names of the humanoid skeleton where the bird has the same part.
BONES = [('root', None, V((0, 0, 0)), LEVEL), ('pelvis', 'root', V((0, .13, .345)), LEVEL), ('spine_01', 'pelvis', V((0, .03, .355)), LEVEL),
         ('neck_01', 'spine_01', V((0, -.13, .385)), LEVEL), ('head', 'neck_01', V((0, -.215, .405)), LEVEL), ('tail', 'pelvis', V((0, .25, .368)), LEVEL)]
WING = [(.085, .030, .375), (.330, .000, .425), (.580, -.060, .450), (.960, .010, .405)]          # shoulder, elbow, wrist, tip feathers
LEG = [('thigh', (.066, .085, .270)), ('calf', (.064, .085, .160)), ('foot', (.066, .062, .062)), ('ball', (.066, .030, .035))]
for s, k in (('l', 1), ('r', -1)):
    side = lambda p: V((k * p[0], p[1], p[2]))
    ends = [side(p) for p in WING] + [side((1.30, .06, .36))]
    for i in range(4):
        y = (ends[i + 1] - ends[i]).normalized(); z = (UP - y * UP.dot(y)).normalized()
        BONES.append((f'wing_{s}_0{i + 1}', f'wing_{s}_0{i}' if i else 'spine_01', ends[i], Matrix((y.cross(z), y, z)).transposed()))
    BONES.append((f'tail_{s}', 'tail', side((.03, .26, .368)), LEVEL))
    BONES += [(f'{n}_{s}', f'{LEG[i - 1][0]}_{s}' if i else 'pelvis', side(p), LEVEL) for i, (n, p) in enumerate(LEG)]
