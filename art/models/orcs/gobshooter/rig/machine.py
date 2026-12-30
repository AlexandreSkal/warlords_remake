"""Parts, joints and bones of the Gobshooter, shared by the scripts of rig/ and animation/ (T675). Metres, facing -Y, ground 0.

Bones of the machine at rest: +X to its left, +Y to the rear, +Z up, so a turn about X rolls a wheel forward and winds the winch.
`body` lies on the axle: a turn about X tips the whole machine over its wheels. The goblin hangs from `seat`, with the names of the
shared skeleton, but for `goblin`, his pelvis: the game would take a `pelvis` for the hips of the whole unit. The names root, body, wheel_* and winch are those of the Ballista.
"""
import os, sys
from mathutils import Matrix, Vector as V
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../concepts/orcs/gobshooter')]
from machine_plan import *

PARTS = ['body', 'winch', 'bow', 'seat', 'goblin', 'wheel_fl', 'wheel_fr']
HUBS = {'wheel_fl': V(((WHEEL_IN + WHEEL_OUT) / 2, WHEEL_Y, R)), 'wheel_fr': V((-(WHEEL_IN + WHEEL_OUT) / 2, WHEEL_Y, R))}
curve = spline(LIMB, 40); joint = lambda x: V(min(curve, key=lambda p: abs(p[0] - x))[:3])
LIMBS = [joint(.235), joint(.82), joint(1.06)]
BONES = [('root', None, V((0, 0, 0))), ('body', 'root', V((0, WHEEL_Y, R)))] + [(w, 'root', p) for w, p in HUBS.items()] + [('winch', 'body', V((0, *WINCH)))]
for s, k in (('l', 1), ('r', -1)): BONES += [(f'bow_{s}_0{i + 1}', f'bow_{s}_0{i}' if i else 'body', V((k * p.x, p.y, p.z))) for i, p in enumerate(LIMBS)]
BONES += [('seat', 'body', V((0, SEAT_Y, SEAT_Z)))]
CORD = {s: (V((k * RING.x, RING.y, RING.z)), V((k * KNOB[0], KNOB[1], KNOB[2]))) for s, k in (('l', 1), ('r', -1))}      # each half of the string: from the seat to the middle of the knob, so its end never swings out; its bone aims along it and grows with it
BONES += [('cord_' + s, 'seat', a) for s, (a, _) in CORD.items()]
GOBLIN = ['goblin', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head'] + [f'{b}_{s}' for s in 'lr' for b in ('clavicle', 'upperarm', 'lowerarm', 'hand', 'thigh', 'calf', 'foot')]
RUN = SEAT_Y + SEAT_F + 1.57                                                                      # how far the seat can run: its lip stops behind the bow
