"""Light whip of the Daemon, built from the approved picture (T302).

blender -b -P make_light_whip.py -- <out dir>

The Tripo whip (model/whip v001) has holes in the braid, so shape and colour are read from views/whip v001:
six sides, twenty rings, the picture rolled round it twice (front and back are the same). The rings of the
lash are evenly spaced, to bend by bones. Length 1, up +Z, handle at the top.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reduce import ROOT, _pixels, store
from bake import export

out = sys.argv[sys.argv.index('--') + 1:][0]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
pic = _pixels(bpy.data.images.load(os.path.join(ROOT, 'content/art/daemons/aade/views/whip/v001/front.png')))[::-1, :, :3]      # first row on top
ink = pic.min(2) < .78; rows = np.flatnonzero(ink.any(1)); top, long = rows[0], rows[-1] - rows[0]
left, right = (np.array([f(np.flatnonzero(ink[y])) for y in rows]) for f in (np.min, np.max)); mid, half = (left + right) / 2, (right - left) / 2
soft = lambda a: np.convolve(np.pad(a, 6, 'edge'), np.ones(13) / 13, 'valid'); mid = soft(mid)

RINGS = [(0, .006), (.010, .0165), (.024, .0145), (.146, .0143), (.148, .0178), (.162, .0178), (.164, .0116)]       # pommel, grip, collar: read from the picture
tail = soft(half) / long; RINGS += [(t, float(np.interp(t, np.linspace(0, 1, len(tail)), tail))) for t in np.linspace(.2275, 1, 13)]
STRIPS = [0, 7, 11, 15, 19]; SIZE = 1024; WIDE = SIZE // 4                   # four strips side by side, each a part of the length
bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap')
turn = [math.radians(60 * k - 90) for k in range(6)]; ring = [[bm.verts.new((1.05 * r * math.cos(a), 1.05 * r * math.sin(a), .5 - t)) for a in turn] for t, r in RINGS]
flat = lambda k: .5 + math.asin(max(-1, min(1, math.sin(turn[k % 6])))) / math.pi          # where an angle lies across its strip
def place(face, strip, spots):
    a, b = RINGS[STRIPS[strip]][0], RINGS[STRIPS[strip + 1]][0]
    for l, (u, t) in zip(face.loops, spots): l[uv].uv = ((strip + .04 + .92 * u) / 4, 1 - (.01 + .98 * (t - a) / (b - a)))
for i in range(len(RINGS) - 1):
    strip = max(k for k in range(4) if STRIPS[k] <= i)
    for k in range(6):
        j = (k + 1) % 6; place(bm.faces.new((ring[i][k], ring[i + 1][k], ring[i + 1][j], ring[i][j])), strip, [(flat(k), RINGS[i][0]), (flat(k), RINGS[i + 1][0]), (flat(j), RINGS[i + 1][0]), (flat(j), RINGS[i][0])])
place(bm.faces.new(ring[0]), 0, [(.3 + .4 * flat(k), .004 + .004 * (k in (1, 2, 3))) for k in range(6)])
place(bm.faces.new(ring[-1][::-1]), 3, [(.3 + .4 * flat(k), .985 + .01 * (k in (1, 2, 3))) for k in range(6)][::-1])
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); me = bpy.data.meshes.new('whip_light'); bm.to_mesh(me); bm.free()
low = bpy.data.objects.new('whip_light', me); bpy.context.scene.collection.objects.link(low); bpy.context.view_layer.objects.active = low
for p in me.polygons: p.use_smooth = True
me.set_sharp_from_angle(angle=math.radians(62))

# the picture unrolled
colour = np.ones((SIZE, SIZE, 4), np.float32); v = (np.arange(SIZE) + .5) / SIZE; u = (np.arange(WIDE) + .5) / WIDE
for s in range(4):
    a, b = RINGS[STRIPS[s]][0], RINGS[STRIPS[s + 1]][0]; t = np.clip(a + (v - .01) / .98 * (b - a), .002, .998) * (len(rows) - 1); k = np.round(t).astype(int)
    x = mid[k][:, None] + .86 * half[k][:, None] * np.sin(np.clip((u - .04) / .92 - .5, -.5, .5) * math.pi)[None]
    y0, x0 = np.floor(top + t).astype(int)[:, None], np.floor(x).astype(int); fy, fx = (top + t)[:, None, None] - y0[..., None], (x - x0)[..., None]
    colour[:, s * WIDE:(s + 1) * WIDE, :3] = (pic[y0, x0] * (1 - fx) + pic[y0, x0 + 1] * fx) * (1 - fy) + (pic[y0 + 1, x0] * (1 - fx) + pic[y0 + 1, x0 + 1] * fx) * fy
colour = colour[::-1]                                                      # Blender keeps the lowest row first
deep = colour[..., :3].mean(2)                                             # dark gaps of the braid lie deeper
for _ in range(3): deep = (deep + np.roll(deep, 1, 0) + np.roll(deep, -1, 0) + np.roll(deep, 1, 1) + np.roll(deep, -1, 1)) / 5
normal = np.ones_like(colour); n = np.stack([-np.gradient(deep, axis=1) * 9, -np.gradient(deep, axis=0) * 9, np.ones_like(deep)], -1)
normal[..., :3] = n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5
orm = np.ones_like(colour); orm[..., 1], orm[..., 2] = .72, 0
mat = bpy.data.materials.new('whip_light'); mat.use_nodes = True; me.materials.append(mat); nt = mat.node_tree; bsdf = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); node = {}
for name, a in (('color', colour), ('normal', normal), ('orm', orm)):
    img = bpy.data.images.new('whip_light_' + name, SIZE, SIZE, alpha=False); img.colorspace_settings.name = 'sRGB' if name == 'color' else 'Non-Color'; store(img, a)
    node[name] = nt.nodes.new('ShaderNodeTexImage'); node[name].image = img
sep = nt.nodes.new('ShaderNodeSeparateColor'); nm = nt.nodes.new('ShaderNodeNormalMap'); link = nt.links.new
link(node['color'].outputs[0], bsdf.inputs['Base Color']); link(node['orm'].outputs[0], sep.inputs[0]); link(sep.outputs[1], bsdf.inputs['Roughness']); link(sep.outputs[2], bsdf.inputs['Metallic'])
link(node['normal'].outputs[0], nm.inputs['Color']); link(nm.outputs[0], bsdf.inputs['Normal'])
export(low, bpy.data.objects.new('nothing', None), out, 'whip-light')
