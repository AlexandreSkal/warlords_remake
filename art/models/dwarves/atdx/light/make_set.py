"""The Titan put together from its pieces: metres at the scale of VA02 (5.6 m to the tip), front +X (T522).

blender -b --factory-startup -P make_set.py -- <dir with *-light.glb or *-high.glb> <out.glb> [light|high] [share of the high triangles]

Only a preview, for the size and place of each piece: nothing is joined or rigged. King and bearers are posed
here by turning arms and legs about their joints, with soft borders; the skeleton does it properly in step 7.
Places come from concept/character v001: throne, standard and poles stand where the solid has them.
"""
import math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index('--') + 1:]; src, out = args[:2]; kind = args[2] if len(args) > 2 else 'light'; share = float(args[3]) if len(args) > 3 else 1
bpy.ops.wm.read_factory_settings(use_empty=True); made = []; T, R = Matrix.Translation, lambda deg, axis: Matrix.Rotation(math.radians(deg), 4, axis)
FACE = R(90, 'Z')                                                          # the solid looks to -Y, the set to +X
KING, BEARER, HELM = 1.90, 1.83, .80                                       # height, height, width over the wings


def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, f'{name}-{kind}.glb')); bpy.context.view_layer.update()
    o = next(x for x in bpy.data.objects if x not in old and x.type == 'MESH'); o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); o.name = name
    if share < 1 and len(o.data.polygons) > 50000: bpy.context.view_layer.objects.active = o; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = share; bpy.ops.object.modifier_apply(modifier='d')
    return o


def put(o, m, name, first):
    c = o if first else o.copy()
    if not first: bpy.context.scene.collection.objects.link(c)
    c.name = name; c.matrix_world = m; made.append(c); return c


def points(o): p = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', p); return p.reshape(-1, 3)
def write(o, p): o.data.vertices.foreach_set('co', p.ravel()); o.data.update()
def soft(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def pose(rest, turns):
    """turns, outermost joint first: (weight of each point, joint, matrix 3x3 in the parent's frame)."""
    p = rest.copy()
    for w, joint, m in turns: q = (p - joint) @ np.array(m.to_3x3()).T + joint; p = p + (q - p) * w[:, None]
    return p


def figure(name, high):
    o = load(name); p = points(o); lo, hi = p.min(0), p.max(0); s = high / (hi[2] - lo[2]); p = (p - (0, 0, lo[2])) * s; write(o, p); return o, p


# ---------------------------------------------------------------- throne, standard, poles
for name in ('throne', 'standard'): put(load(name), FACE, name, True)
o = load('pole'); put(o, FACE, 'pole_r', True); put(o, FACE @ T((1.30, 0, 0)), 'pole_l', False)

# ---------------------------------------------------------------- bearers: pole on the inner shoulder, inner hand on it, shield outside
o, p = figure('bearer', BEARER); H = BEARER; x, y, z = p.T
arm = abs(y); sh, el, wr = (np.array((-.01 * H, k * H, h * H)) for k, h in ((.215, .782), (.385, .775), (.50, .770)))
side = lambda s, k0, k1: soft((s * y / H - k0) / (k1 - k0)) * (z > .60 * H)
flip = lambda j, s: j * np.array((1, s, 1))
def bearer(o, inner):
    """inner: +1 when his left shoulder is under the pole; the other arm hangs with the shield."""
    s, t = inner, -inner
    turns = [(side(s, .36, .41), flip(el, s), R(s * -14, 'Z') @ R(s * 158, 'X')), (side(s, .17, .25), flip(sh, s), R(-16, 'Y') @ R(s * -80, 'X')),
             (side(t, .17, .25), flip(sh, t), R(t * -80, 'X'))]
    write(o, pose(p, turns)); return o
twin = o.copy(); twin.data = o.data.copy(); bpy.context.scene.collection.objects.link(twin)
# The approved bearer wears the rings on his left arm: men on the right of the picture carry as drawn, the others are the same man mirrored
bearer(o, -1)                                                              # right shoulder under the pole, rings and shield on the left arm
q = points(o) * (1, -1, 1); write(twin, q); twin.data.flip_normals()
AT = {'f': .67, 'r': -.93}; OUT = .915                                      # along the pole, and how far from the middle
shield = load('shield'); first = True
for n, a in AT.items():
    put(o, T((a, OUT, 0)), f'bearer_{n}l', n == 'f'); put(twin, T((a, -OUT, 0)), f'bearer_{n}r', n == 'f')
    for s, k in ((1, 'l'), (-1, 'r')):
        put(shield, T((a + .02, s * (OUT + .555), .80)) @ R(0 if s < 0 else 180, 'Z') @ T((0, 0, -3)), f'shield_{n}{k}', first); first = False

# ---------------------------------------------------------------- king: seated, forearms on his lap, hammer across it
o, p = figure('body', KING); H = KING; x, y, z = p.T
hip, knee = np.array((-.01 * H, 0, .46 * H)), np.array((.0, 0, .275 * H)); leg = soft((.50 * H - z) / (.08 * H)); shin = soft((.30 * H - z) / (.05 * H)); arms = z > .62 * H
side = lambda s, k0, k1: soft((s * y / H - k0) / (k1 - k0)) * arms
sh, el = np.array((-.01 * H, .235 * H, .775 * H)), np.array((-.01 * H, .375 * H, .765 * H)); turns = [(shin, knee, R(82, 'Y')), (leg, hip, R(-82, 'Y'))]
for s, up, fold, turn in ((1, 66, 74, 10), (-1, 66, 84, 48)): turns += [(side(s, .34, .41), flip(el, s), R(turn, 'Y') @ R(s * -fold, 'Z')), (side(s, .20, .30), flip(sh, s), R(-14, 'Y') @ R(s * -up, 'X'))]
q = pose(p, turns); write(o, q); seat = T((-.14, 0, 2.12 - (.46 - .085) * H)); put(o, seat, 'king', True)
head = p[p[:, 2] > .90 * H]; c = (head.min(0) + head.max(0)) / 2; h = load('helmet')
put(h, seat @ T((c[0] - .096 * HELM + .01, 0, H + .070 - .054 * HELM)) @ Matrix.Scale(HELM, 4), 'helmet', True)
hand = q[(p[:, 1] < -.46 * H) & arms].mean(0); grip = seat @ Vector(hand)
put(load('hammer'), T(grip + Vector((.05, 0, 0))) @ R(-58, 'X') @ R(8, 'Y') @ FACE @ T((0, 0, -2.66)), 'hammer', True)

bpy.context.view_layer.update(); count = {o.name: sum(len(q.vertices) - 2 for q in o.data.polygons) for o in made}
bpy.ops.object.select_all(action='DESELECT')
for o in made: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_tangents=kind == 'light'); print('SET triangles', sum(count.values()), count)
