"""High detail right wing of the Dragon, modelled in Blender on its approved drawings (T505).

blender -b --factory-startup -P make_wing.py -- <views/wing/v001> <out/wing-high.glb> [voxel]

Bones and heights are those of `art/concepts/dwarves/aadr/views/wing_solid.py`, whose edges the owner accepted; the
outline is the one of the drawing from above. Units while building: 1 = root to tip, x to the tip, y backwards, z up.
Written: front +X, up +Z, tip -Y (the right wing), origin at the shoulder; the left wing is its mirror.
"""
import ast, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import *

T0 = time.time(); src, out = sys.argv[sys.argv.index('--') + 1:][:2]; S = float((sys.argv[sys.argv.index('--') + 1:] + ['.0014'])[2]); X0, Y0, LEN, N = 103, 431, 1841, 2048
SHOULDER = (.0264, .2085, -.025); THIN, SAG = .0021, .010                                                     # half the skin; how far it hangs between two bones
solid = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../concepts/dwarves/aadr/views/wing_solid.py')).read()
rows = solid[solid.index('BONES = {') + 8:]; rows = ast.literal_eval(rows[:rows.index('\n}') + 2].replace('G(', '(')); BONES = {k: [((a - 17) / 873, (b - 153) / 873, z / 873, max(r / 873, .0021)) for a, b, z, r in q] for k, q in rows.items()}
bpy.ops.wm.read_factory_settings(use_empty=True); up, down = (read(os.path.join(src, v + '.png')) for v in ('front', 'back'))
f = Field((-.012, -.012, -.150), (1.012, .660, .045), S); x, y, z = np.meshgrid(*f.axes, indexing='ij', sparse=True); gx, gy = np.meshgrid(*f.axes[:2], indexing='ij')

ways = {k: curve(q) for k, q in BONES.items()}; known = np.vstack([q[::3] for k, q in ways.items() if k != 'hook'] + [[((a - 17) / 873, (b - 153) / 873, h / 873, 0) for a, b, h in ((25, 440, -50), (55, 522, -75))]])
far = np.linalg.norm(known[:, None, :2] - known[None, :, :2], axis=2); weight = np.linalg.solve(far + 1e-3 * np.eye(len(known)), known[:, 2] - known[:, 2].mean()); flat = np.stack([gx.ravel(), gy.ravel()], 1).astype(np.float32)
parts = [np.linalg.norm(q[:, None] - known[None, :, :2], axis=2).astype(np.float32) for q in np.array_split(flat, 40)]; height = np.concatenate([q @ weight for q in parts]).reshape(gx.shape) + known[:, 2].mean()
line = np.vstack([np.stack([np.interp(np.linspace(0, len(q) - 1, 90), np.arange(len(q)), c) for c in q.T[:2]], 1) for k, q in ways.items() if k != 'hook']); beside = np.concatenate([np.linalg.norm(q[:, None] - line[None], axis=2).min(1) for q in np.array_split(flat, 60)]).reshape(gx.shape)
t = np.clip(beside / .09, 0, 1); height = height - .002 - SAG * t * t * (3 - 2 * t)

# Skin inside the outline of the drawing; the hook on the wrist is only a bone.
at = np.clip(((Y0 + gy * LEN)).astype(int), 0, N - 1), np.clip((X0 + gx * LEN).astype(int), 0, N - 1); inside = (up.min(-1) < .88)[at] & ~(gy < .075) & ~((gy < .088) & (gx > .235) & (gx < .33)); inside &= (gx >= 0) & (gy >= 0)
edge = inside & ~shrink(inside, 1); rim = np.stack([gx[edge], gy[edge]], 1).astype(np.float32); band = edge.copy()
for _ in range(10): band[1:-1, 1:-1] |= band[:-2, 1:-1] | band[2:, 1:-1] | band[1:-1, :-2] | band[1:-1, 2:]                                       # only near the rim the distance matters
deep = np.full(gx.shape, .014, np.float32); deep[band] = np.concatenate([np.sqrt(((q[:, None] - rim[None]) ** 2).sum(-1).min(1)) for q in np.array_split(flat[band.ravel()], 60)]); deep = np.where(inside, deep + S / 2, -deep + S / 2)
for _ in range(5): deep[1:-1, 1:-1] = (deep[1:-1, 1:-1] * 4 + deep[:-2, 1:-1] + deep[2:, 1:-1] + deep[1:-1, :-2] + deep[1:-1, 2:]) / 8                                       # no steps of the grid along the rim
a, b = np.abs(z - height[..., None]) - THIN, -deep[..., None]; f.d[:] = np.where((a > 0) & (b > 0), np.hypot(a, b), np.maximum(a, b))
for k, q in BONES.items(): f.melt(f.bar(q), .006)
co, quads = f.skin(); print('shape', len(co), 'corners', round(time.time() - T0), 's', flush=True)

o = body('wing_high', np.stack([SHOULDER[1] - co[:, 1], SHOULDER[0] - co[:, 0], co[:, 2] - SHOULDER[2]], 1), quads); me = o.data; m = o.modifiers.new('s', 'SMOOTH'); m.factor, m.iterations = .5, 1; bpy.ops.object.modifier_apply(modifier='s')
p, no = points(me), points(me, 'vertices', 'normal'); q = np.stack([SHOULDER[0] - p[:, 1], SHOULDER[1] - p[:, 0], p[:, 2] + SHOULDER[2]], 1)
# The sides of a bone take the colour of its middle, not of the dark skin beside it.
bone = np.vstack([np.stack([np.interp(np.linspace(0, len(w) - 1, 150), np.arange(len(w)), c) for c in w.T], 1) for w in ways.values()]).astype(np.float32); near = np.concatenate([((c[:, None] - bone[None, :, :3]) ** 2).sum(-1).argmin(1) for c in np.array_split(q, 300)]); b = bone[near]
pull = np.clip(2.1 - np.linalg.norm(q - b[:, :3], axis=1) / b[:, 3], 0, 1) * .75; q[:, :2] += (b[:, :2] - q[:, :2]) * pull[:, None]; x, y = (X0 + q[:, 0] * LEN) / N, (Y0 + q[:, 1] * LEN) / N; top = np.clip(.5 + no[:, 2] / .3, 0, 1)
up, down = (fill(a, shrink(a.min(-1) < .85, 4)) for a in (up, down))
dress(o, {'up': (up, x, y, top), 'down': (down, 1 - x, y, 1 - top)}, 4096, out, .6); print('done', round(time.time() - T0), 's', p.min(0).round(4), p.max(0).round(4))
