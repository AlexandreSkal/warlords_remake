"""Parts, joints and bones of the Titan of the Dwarves, shared by the scripts of this folder (T540; method of the Firebat, T527).

Metres, the group 5.6 m high, facing -Y, +X is the king's left, soles on the floor. At rest every bone has the axes of the world
(a turn + about X dips the front, or swings back what hangs), but the king's arms: +Y along the bone, + about X bends the elbow.

Five men in 34 bones: the bearers of a pair (front, rear) stand side by side, so their hips, knees, ankles and shoulders lie on the
same lines across the group. One bone in the middle turns both men, as long as it only turns about X. They walk in step, as in WBC2.
"""
import os, sys
import numpy as np
from mathutils import Matrix, Vector as V
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '../light')]
import pose

TURN = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))                        # the light set faces +X
MIRROR = Matrix.Diagonal((-1, 1, 1, 1))
MEN = ('fl', 'fr', 'rl', 'rr'); PAIR = {'f': 'front', 'r': 'rear'}
# Baked once; the others are copies that share their part of the picture.
OWN = ['throne', 'standard', 'pole_l', 'king', 'pad_l', 'helmet', 'hammer', 'bearer_fl', 'shield_fl']
PARTS = OWN + ['pole_r', 'pad_r'] + [f'{k}_{m}' for k in ('bearer', 'shield') for m in MEN[1:]]
LEVEL = Matrix.Identity(3)

# The king, from pose.py and its log: shoulder, elbow and wrist of each arm.
ARMS = {'l': [(.356, .123, 2.803), (.479, .072, 2.582), (.340, -.130, 2.458)], 'r': [(-.356, .123, 2.803), (-.358, -.079, 2.640), (-.296, -.325, 2.606)]}
FIST = {'l': (.31, -.24, 2.47), 'r': (pose.GRIP[1], -pose.GRIP[0], pose.GRIP[2])}
# A bearer, along the group from his middle (back is +) and height.
LEG = {'thigh': (.03, .863), 'calf': (.02, .49), 'foot': (.04, .15)}; SHOULDER, NECK, HIPS = (.073, 1.321), (.03, 1.47), (.03, .95)
MIDDLE = {k: -float(a) for k, a in pose.AT.items()}                                              # y of each pair


def arm_axes(a, b, hinge):
    y = (b - a).normalized(); x = (hinge - y * hinge.dot(y)).normalized(); return Matrix((x, y, x.cross(y))).transposed()


# name, parent, joint, axes; parents first
BONES = [(n, p, V(at), LEVEL) for n, p, at in (
    ('root', None, (0, 0, 0)), ('body', 'root', (0, 0, 1.42)), ('banner', 'body', (0, -float(-.714), 5.33)),
    ('spine_01', 'body', (0, .077, 2.396)), ('spine_02', 'spine_01', (0, .128, 2.606)), ('head', 'spine_02', (0, .153, 2.941)))]
for s, at in ARMS.items():
    a, b, c = map(V, at); hinge = (b - a).cross(c - b).normalized(); k = 1 if s == 'l' else -1
    BONES += [(f'clavicle_{s}', 'spine_02', V((k * .17, .128, 2.80)), LEVEL), (f'upperarm_{s}', f'clavicle_{s}', a, arm_axes(a, b, hinge)),
              (f'lowerarm_{s}', f'upperarm_{s}', b, arm_axes(b, c, hinge)), (f'hand_{s}', f'lowerarm_{s}', c, arm_axes(c, V(FIST[s]), hinge))]
for k, pair in PAIR.items():
    at = lambda q: V((0, MIDDLE[k] + q[0], q[1])); BONES.append((pair, 'root', at(HIPS), LEVEL))
    for s in 'lr': BONES += [(f'{pair}_{n}_{s}', f'{pair}_{p}_{s}' if p else pair, at(LEG[n]), LEVEL) for n, p in (('thigh', None), ('calf', 'thigh'), ('foot', 'calf'))]
    BONES.append((f'{pair}_arm', pair, at(SHOULDER), LEVEL))
    BONES += [(f'head_{k}{s}', pair, V((x, *at(NECK)[1:])), LEVEL) for s, x in (('l', float(pose.OUT)), ('r', -float(pose.OUT)))]
