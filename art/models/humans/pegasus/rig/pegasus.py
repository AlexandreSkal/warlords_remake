"""Measures and bones of the Pegasus, shared by the scripts of this folder and of ../animation (T607). Metres, 2.0 m to the ears, facing -Y; the skeleton of the horses
of kit/horse.py with the wings of the Griffon (T507): wing bones have +Y to the tip and +Z out of the upper side."""
import os, sys
from mathutils import Matrix, Vector as V
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../kit'))
import horse

HEIGHT, SPREAD, ROOT = 2.0, 1.35, (.195, -.375, 1.315)              # the wings are a third larger than Tripo made them, as WBC2 has them; where the left one leaves the body
PARTS = ['body', 'wing_l', 'wing_r']; UP = V((0, 0, 1))
J = dict(pelvis=(0, .55, 1.20), spine_01=(0, .20, 1.18), spine_02=(0, -.17, 1.20), neck_01=(0, -.50, 1.38), head=(0, -.86, 1.74), tail_01=(0, .86, 1.24), tail_02=(0, .95, .90), tail_03=(0, .975, .58),
         upperarm=(.115, -.47, 1.03), lowerarm=(.110, -.425, .56), hand=(.108, -.405, .17), thigh=(.15, .55, 1.13), calf=(.21, .51, .86), foot=(.255, .665, .57), ball=(.258, .625, .17))
WING = [(.17, -.40, 1.315), (.62, -.42, 1.315), (1.08, -.42, 1.315), (1.42, -.38, 1.315), (1.75, -.30, 1.315)]      # shoulder, elbow, wrist, tip feathers, end
BONES = horse.bones(J)
for s, k in (('l', 1), ('r', -1)):
    ends = [V((k * p[0], p[1], p[2])) for p in WING]
    for i in range(4):
        y = (ends[i + 1] - ends[i]).normalized(); z = (UP - y * UP.dot(y)).normalized(); BONES.append((f'wing_{s}_0{i + 1}', f'wing_{s}_0{i}' if i else 'spine_02', ends[i], Matrix((y.cross(z), y, z)).transposed()))
