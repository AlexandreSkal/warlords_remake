"""Parts, joints and bones of the Griffon, shared by the scripts of this folder (T507).

Metres, facing -Y, +X is its own left, paws on the floor. At rest the axes of body, head, tail and leg bones are
those of the world: a turn + about X dips the front, and swings a hanging leg back. The wing bones have +Y to the wing
tip and +Z out of the upper side. Both wings alike: + about X raises; about Y and Z the right wing takes the opposite sign.
"""
import math
from mathutils import Matrix, Vector as V

SPAN = 3.456
TURN = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))                        # the light set faces +X
PARTS = ['body', 'wing_l', 'wing_r']
MOUTH = [(-1.0707, 1.1533), (-1.0617, 1.170), (-1.0, 1.2017), (-.95, 1.2107), (-.895, 1.2167)]   # y, z of the line between the beaks, tip to corner
LEVEL = Matrix.Identity(3); UP = V((0, math.sin(math.radians(8)), math.cos(math.radians(8))))    # out of the wing
# name, parent, joint, axes; parents first. Names of the humanoid skeleton where the animal has the same part.
BONES = [('root', None, V((0, 0, 0)), LEVEL), ('pelvis', 'root', V((0, .55, .90)), LEVEL), ('spine_01', 'pelvis', V((0, .25, .92)), LEVEL),
         ('spine_02', 'spine_01', V((0, -.12, .94)), LEVEL), ('neck_01', 'spine_02', V((0, -.42, 1.08)), LEVEL), ('head', 'neck_01', V((0, -.76, 1.25)), LEVEL),
         ('jaw', 'head', V((0, *MOUTH[-1])), LEVEL), ('tail_01', 'pelvis', V((0, .92, .97)), LEVEL), ('tail_02', 'tail_01', V((0, 1.04, .72)), LEVEL),
         ('tail_03', 'tail_02', V((0, 1.11, .44)), LEVEL)]
WING = [(.17, -.28, 1.10), (.62, -.36, 1.13), (1.10, -.40, 1.17), (1.38, -.30, 1.21)]            # shoulder, elbow, wrist, tip feathers
FRONT = [('upperarm', (.18, -.50, .84)), ('lowerarm', (.17, -.49, .54)), ('hand', (.17, -.56, .11))]
HIND = [('thigh', (.16, .70, .88)), ('calf', (.18, .60, .64)), ('foot', (.20, .85, .42)), ('ball', (.21, .80, .10))]
for s, k in (('l', 1), ('r', -1)):
    side = lambda p: V((k * p[0], p[1], p[2]))
    ends = [side(p) for p in WING] + [side((1.70, -.18, 1.25))]
    for i in range(4):
        y = (ends[i + 1] - ends[i]).normalized(); z = (UP - y * UP.dot(y)).normalized()
        BONES.append((f'wing_{s}_0{i + 1}', f'wing_{s}_0{i}' if i else 'spine_02', ends[i], Matrix((y.cross(z), y, z)).transposed()))
    for leg, top in ((FRONT, 'spine_02'), (HIND, 'pelvis')):
        BONES += [(f'{n}_{s}', f'{leg[i - 1][0]}_{s}' if i else top, side(p), LEVEL) for i, (n, p) in enumerate(leg)]
