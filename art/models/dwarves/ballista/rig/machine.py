"""Parts, joints and bones of the Ballista, shared by the scripts of this folder (T314).

Places come from ../light/make_light.py: there 1 = a wheel diameter, here metres.
At rest every bone has +X to the machine's left, so a turn about X rolls a wheel forward, tips the
stock up or winds the winch. `stock`, `bow_*`, `string` and `bolt` lie in the slope of the stock:
+Y to the rear along it, +Z out of it. The others have the axes of the world: +Y to the rear, +Z up.
"""
from mathutils import Matrix, Vector as V

SCALE = .75
PARTS = ['body', 'stock', 'bow', 'winch', 'bolt', 'wheel_fl', 'wheel_fr', 'wheel_rl', 'wheel_rr']
SLOPE = V((0, -2.2, 1.15)).normalized(); OVER = V((0, SLOPE.z, -SLOPE.y))                       # to the front along the stock; out of it
LEVEL, TILT = Matrix.Identity(3), Matrix((V((1, 0, 0)), -SLOPE, OVER)).transposed()
HUBS = {'wheel_fl': V((1.05, -1.12, .5)) * SCALE, 'wheel_fr': V((-1.05, -1.12, .5)) * SCALE, 'wheel_rl': V((1.05, 1.13, .5)) * SCALE, 'wheel_rr': V((-1.05, 1.13, .5)) * SCALE}
LIMB = [(.14, -1.652, 2.300), (.62, -1.525, 2.236), (1.0, -1.17, 2.045)]                       # where each limb starts to bend, left side
HOOK = V((0, .374, 1.394)) * SCALE                                                               # middle of the string, in the lock

# name, parent, joint, axes; parents first. The wheels hang from root: the carriage rocks and they stay on the ground.
BONES = [('root', None, V((0, 0, 0)), LEVEL), ('body', 'root', V((0, 0, .5)) * SCALE, LEVEL)]
BONES += [(w, 'root', at, LEVEL) for w, at in HUBS.items()]
BONES += [('winch', 'body', V((0, 1.42, 1.16)) * SCALE, LEVEL), ('stock', 'body', V((0, -.55, 1.36)) * SCALE, TILT)]
for s, k in (('l', 1), ('r', -1)):
    BONES += [(f'bow_{s}_0{i + 1}', f'bow_{s}_0{i}' if i else 'stock', V((k * x, y, z)) * SCALE, TILT) for i, (x, y, z) in enumerate(LIMB)]
BONES += [('string', 'stock', HOOK, TILT), ('bolt', 'stock', V((0, .45, 1.24)) * SCALE + SLOPE * .1 * SCALE, TILT)]
