"""Takes paint off the light body that the bake threw on the wrong part (T679): a ray from the skin behind a tusk met the tusk, one from a thigh the cloth before it.

blender -b --factory-startup -P mend_paint.py -- <body-high.glb> <body-light.glb> <out.glb>
Every ivory or blue texel looks for the nearest point of the high model that faces its way. Where one is ivory or blue and the other is not, it takes the colour of that point and a flat relief.
Round the tusks the colour does not decide: every texel there belongs to what is nearer in the high model, tusk or skin, and takes the paint of that,
for the rim of a wrong patch is mixed with skin and stayed as a pale line (the reviewer, v002).
"""
import json, struct, sys
import numpy as np
import bpy, os, tempfile
from mathutils.kdtree import KDTree

high, light, out = sys.argv[sys.argv.index('--') + 1:]


def read(path):
    raw = open(path, 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; d = json.loads(raw[20:20 + n]); return d, raw[28 + n:]


def view(d, b, i): v = d['bufferViews'][i]; o = v.get('byteOffset', 0); return b[o:o + v['byteLength']]


def array(d, b, i):
    a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5125: '<u4', 5123: '<u2'}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]
    o = v.get('byteOffset', 0) + a.get('byteOffset', 0); z = np.dtype(t).itemsize; return np.ndarray((a['count'], k), t, b, o, (v.get('byteStride') or k * z, z))


def mesh(d, b):
    p = d['meshes'][0]['primitives'][0]; assert len(d['meshes']) == 1 and len(d['meshes'][0]['primitives']) == 1
    return array(d, b, p['attributes']['POSITION']).astype(float), array(d, b, p['attributes']['TEXCOORD_0']).astype(float), array(d, b, p['indices']).reshape(-1, 3).astype(int)


def picture(d, i): return d['textures'][i]['source']


def image(d, b, i):
    p = tempfile.mktemp('.img'); open(p, 'wb').write(view(d, b, d['images'][i]['bufferView'])); im = bpy.data.images.load(p); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); os.remove(p)
    return (a.reshape(h, w, 4)[::-1, :, :3] * 255).round().astype(np.uint8)


def wider(a): return a | np.roll(a, 1, 0) | np.roll(a, -1, 0) | np.roll(a, 1, 1) | np.roll(a, -1, 1)


def normal(v, f): n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]


blue = lambda c: (c[..., 2] > c[..., :2].max(-1) * 1.12) & (c[..., 2] > 40)
ivory = lambda c: (c[..., 0] > 168) & (c[..., 1] > 135)
dh, bh = read(high); v, uv, f = mesh(dh, bh); pic = image(dh, bh, picture(dh, dh['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index'])); n = normal(v, f)
share = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4]]) / np.array([3, 6, 6, 6])[:, None]
points = np.einsum('ks,nsx->nkx', share, v[f]).reshape(-1, 3); q = np.einsum('ks,nsx->nkx', share, uv[f]).reshape(-1, 2); s = pic.shape[0]
paint = pic[np.floor(q[:, 1] * s).astype(int) % s, np.floor(q[:, 0] * s).astype(int) % s].astype(float); way = np.repeat(n, 4, 0); tree = KDTree(len(points))
for i, x in enumerate(points): tree.insert(x, i)
tree.balance()

d, b = read(light); v, uv, f = mesh(d, b); n = normal(v, f); m = d['materials'][0]; ci = picture(d, m['pbrMetallicRoughness']['baseColorTexture']['index']); ni = picture(d, m['normalTexture']['index']); col, rel = image(d, b, ci), image(d, b, ni); s = col.shape[0]
where = np.zeros((s, s, 3)); facing = np.zeros((s, s, 3)); used = np.zeros((s, s), bool)
for t in range(len(f)):
    c = uv[f[t]] * s; x0, y0 = np.maximum(np.floor(c.min(0)).astype(int) - 3, 0); x1, y1 = np.minimum(np.ceil(c.max(0)).astype(int) + 3, s); a = np.c_[c, np.ones(3)]
    if abs(np.linalg.det(a)) < 1e-6: continue
    gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); w = np.stack([gx, gy, np.ones(gx.shape)], -1) @ np.linalg.inv(a); inside = (w > -1e-6).all(-1)
    where[y0:y1, x0:x1][inside] = w[inside] @ v[f[t]]; facing[y0:y1, x0:x1][inside] = n[t]; used[y0:y1, x0:x1] |= inside
first = used & (blue(col.astype(float)) | ivory(col.astype(float))); ask = wider(wider(wider(first))) & used; p, g = where[ask], facing[ask]; k = np.empty(len(p), int)
for i, (x, y) in enumerate(zip(p, g)):
    found = [j for _, j, _ in tree.find_n(x, 12)]; k[i] = next((j for j in found if way[j] @ y > .1), found[0])
true = paint[k]; have = col[ask].astype(float); fit = ~blue(true) & ~ivory(true); bad = np.zeros((s, s), bool); bad[ask] = (blue(have) | ivory(have)) & fit        # only paint that does not belong: rust on the cloth stays
new = np.zeros((s, s), bool); new[ask] = wider(wider(bad))[ask] & fit; print('texels mended', int(new.sum()), 'of', int(used.sum())); col[new] = true[new[ask]].round().astype(np.uint8); rel[new] = (128, 128, 255)


def tree_of(who):
    t = KDTree(len(who))
    for i in who: t.insert(points[i], i)
    t.balance(); return t


face = (points[:, 0] > .09) & (points[:, 1] > .18) & (points[:, 1] < .30) & (abs(points[:, 2]) < .07); bone = face & (paint[:, 0] > 150) & (paint[:, 1] > 118) & (paint[:, 2] > 75)
tusk, skin = tree_of(np.flatnonzero(face & bone)), tree_of(np.flatnonzero((points[:, 0] > .02) & ~bone & ~blue(paint))); count = 0
for r, c in np.argwhere(used & (where[..., 0] > .04) & (where[..., 1] > .19) & (where[..., 1] < .28) & (abs(where[..., 2]) < .06)):
    _, i, a = tusk.find(where[r, c]); _, j, e = skin.find(where[r, c])
    pale = ivory(col[r, c].astype(float)) or col[r, c].astype(int).sum() > paint[j].sum() + 40
    if a < e and not ivory(col[r, c].astype(float)): col[r, c] = paint[i].round(); count += 1
    elif a >= e and pale: col[r, c] = paint[j].round(); rel[r, c] = (128, 128, 255); count += 1
print('texels round the tusks', count)
filled = used.copy()
for _ in range(4):                                                               # the margin round every patch once more, from the mended texels: the renderer mixes it in at the seams
    sums, seen = np.zeros((s, s, 3)), np.zeros((s, s, 1))
    for move in ((1, 0), (-1, 0), (0, 1), (0, -1)): k = np.roll(filled, move, (0, 1))[..., None]; sums += np.roll(col, move, (0, 1)) * k; seen += k
    ring = ~filled & (seen[..., 0] > 0); col[ring] = (sums[ring] / seen[ring]).round(); filled |= ring


def png(a):
    h, w = a.shape[:2]; im = bpy.data.images.new('x', w, h); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.dstack([a[::-1] / 255, np.ones((h, w))]).astype(np.float32).ravel()); p = tempfile.mktemp('.png'); im.filepath_raw = p; im.file_format = 'PNG'; im.save(); r = open(p, 'rb').read(); os.remove(p); return r


fresh = {d['images'][ci]['bufferView']: png(col), d['images'][ni]['bufferView']: png(rel)}; body = b''
for i in (ci, ni): d['images'][i]['mimeType'] = 'image/png'
old = [view(d, b, i) for i in range(len(d['bufferViews']))]
for i, w in enumerate(d['bufferViews']): data = fresh.get(i, old[i]); w['byteOffset'], w['byteLength'] = len(body), len(data); body += data + b'\0' * (-len(data) % 4)
d['buffers'][0]['byteLength'] = len(body); j = json.dumps(d).encode(); j += b' ' * (-len(j) % 4)
open(out, 'wb').write(struct.pack('<III', 0x46546c67, 2, 28 + len(j) + len(body)) + struct.pack('<II', len(j), 0x4e4f534a) + j + struct.pack('<II', len(body), 0x4e4942) + body)
