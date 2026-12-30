"""Skin between the knobs of the Kobold's spine (T673).

    blender -b --factory-startup --python-exit-code 1 -P gaps.py -- <body-light.glb> <out.glb>

The skin between two knobs is what stretches when he stoops, and it had their dark paint, so each knob grew a grey tail. Here the triangles that go
from one knob to the next (`KNOBS` in rig/unit.py) get the colour of the skin beside them, softly to both ends; the knobs keep theirs.
"""
import os, sys
import bpy
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../rig'))
import unit
src, dst = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
o = next(x for x in bpy.data.objects if x.type == 'MESH'); me = o.data; me.calc_loop_triangles()
co = np.array([o.matrix_world @ v.co for v in me.vertices]); low = co[:, 2].min(); k = unit.U['height'] / (co[:, 2].max() - low); co = np.stack([co[:, 1], -co[:, 0], co[:, 2] - low], 1) * k      # as in rig/unit.py: metres, front -Y
co[:, 1] -= (co[:, 1].max() + co[:, 1].min()) / 2
n = next(n for n in me.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].links[0].from_node
while n.type != 'TEX_IMAGE': n = next(i for i in n.inputs if i.links).links[0].from_node
img = n.image; w, h = img.size; px = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(h, w, 4); uv = np.array([l.uv for l in me.uv_layers.active.data]) * (w, h)
back = co[:, 1] > np.percentile(co[abs(co[:, 0]) < .1][:, 1], 60); knob = np.full(len(co), -1)
for i, (a, b) in enumerate(unit.KNOBS): knob[(abs(co[:, 0]) < .062) & back & (co[:, 2] > a) & (co[:, 2] < b)] = i
tri = np.array([t.vertices for t in me.loop_triangles]); loops = np.array([t.loops for t in me.loop_triangles]); mid = co[tri].mean(1)
def texels(t):
    q = uv[loops[t]]; x0, y0 = np.floor(q.min(0)).astype(int) - 1; x1, y1 = np.ceil(q.max(0)).astype(int) + 2; gx, gy = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); m = np.vstack([q.T, [1, 1, 1]])
    if abs(np.linalg.det(m)) < 1e-9: return None
    b = np.einsum('ij,jkl->ikl', np.linalg.inv(m), np.stack([gx + .5, gy + .5, np.ones(gx.shape)])); s = b.min(0) > -.02; return np.clip(gy[s], 0, h - 1), np.clip(gx[s], 0, w - 1), b[:, s]
done = 0
for t in np.flatnonzero((knob[tri] >= 0).any(1) & (knob[tri].max(1) != knob[tri].min(1))):
    kn = knob[tri[t]]; got = texels(t)
    if got is None: continue
    r, c, b = got; beside = [texels(u) for u in np.flatnonzero((knob[tri] < 0).all(1) & back[tri].all(1) & (abs(mid[:, 2] - mid[t, 2]) < .05) & (abs(mid[:, 0]) < .16))]; tone = np.concatenate([px[a[0], a[1], :3] for a in beside if a]); tone = tone[tone.mean(1) > np.median(tone.mean(1))]; tone = np.median(tone, 0)
    a = b[kn == kn.max()].sum(0); a = np.clip(3.2 * a * (1 - a), 0, 1)[:, None] if kn.min() >= 0 else np.zeros((len(r), 1))
    grain = px[r, c, :3].mean(1, keepdims=True); grain = np.clip(1 + (grain - grain.mean()) / max(grain.mean(), .05) * .35, .8, 1.2); px[r, c, :3] = px[r, c, :3] * (1 - a) + tone * grain * a; done += int((a > .5).sum())
img.pixels.foreach_set(px.ravel()); img.update(); img.pack(); print('GAPS', done, 'texels', [int((knob == i).sum()) for i in range(len(unit.KNOBS))])
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', export_image_format='AUTO')
