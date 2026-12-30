"""The bare horse of all civilizations in another coat (T694, shared parts: T645). The mesh is not touched, only its colour picture.

python3 -I horse_coat.py <horse.glb> <out.glb> <unicorn|dragon-knight>

What the picture says beyond its own blur (hair, veins, eye) is laid on the colours of the new coat, so stockings, dark mane and the
blue band of the first horse go away. Axes of the file: +X head, +Y up.
"""
import io, json, struct, sys
import numpy as np
from PIL import Image
src, out, who = sys.argv[1:]
COAT = {'unicorn': dict(coat=(226, 222, 215), legs=(214, 208, 200), hoof=(158, 118, 70), muzzle=(150, 138, 134), hair=(204, 170, 126), belly=(205, 200, 194)),
        'dragon-knight': dict(coat=(134, 135, 139), legs=(118, 118, 122), hoof=(128, 106, 88), muzzle=(84, 82, 84), hair=(206, 201, 192), belly=(150, 150, 152))}[who]
d = open(src, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + n]); base = 28 + n; V = j['bufferViews']
blob = [d[base + v.get('byteOffset', 0):base + v.get('byteOffset', 0) + v['byteLength']] for v in V]
def acc(i):
    q = j['accessors'][i]; t = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[q['componentType']]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[q['type']]
    s = V[q['bufferView']].get('byteStride', 0) or w * t().itemsize; raw = np.frombuffer(blob[q['bufferView']], np.uint8, offset=q.get('byteOffset', 0)); rows = np.arange(q['count'])[:, None] * s + np.arange(w * t().itemsize)
    a = raw[rows].copy().view(t).reshape(q['count'], w); return a / float(np.iinfo(t).max) if q.get('normalized') else a.astype(np.float64)
p = j['meshes'][0]['primitives'][0]; P, U, F = acc(p['attributes']['POSITION']), acc(p['attributes']['TEXCOORD_0']), acc(p['indices']).astype(int).reshape(-1, 3)
ext = j['materials'][0]['pbrMetallicRoughness']['baseColorTexture'].get('extensions', {}).get('KHR_texture_transform')
if ext: U = U * ext.get('scale', [1, 1]) + ext.get('offset', [0, 0])
img = j['images'][j['textures'][j['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]
C = np.asarray(Image.open(io.BytesIO(blob[img['bufferView']])).convert('RGB')).astype(np.float32); S = C.shape[0]
pos = np.zeros((S, S, 3), np.float32); got = np.zeros((S, S), bool); T, Q = U[F] * S, P[F]        # where on the horse each texel lies
long = np.ceil(np.maximum(np.ptp(T[..., 0], 1), np.ptp(T[..., 1], 1))).astype(int) + 1
for k in np.unique(np.minimum(np.maximum(long, 1), 4096)):
    m = np.where(np.minimum(np.maximum(long, 1), 4096) == k)[0]; g = np.linspace(0, 1, 2 * k + 1); a, b = np.meshgrid(g, g); w = a + b <= 1.0001; w = np.stack([1 - a[w] - b[w], a[w], b[w]], 1)
    for c in range(0, len(m), max(1, 4000000 // len(w))):
        h = m[c:c + max(1, 4000000 // len(w))]; t = np.clip(np.einsum('sv,fvk->fsk', w, T[h]), 0, S - 1).astype(int).reshape(-1, 2); pos[t[:, 1], t[:, 0]] = np.einsum('sv,fvk->fsk', w, Q[h]).reshape(-1, 3); got[t[:, 1], t[:, 0]] = True
def box(a, r):
    for ax in (0, 1):
        w = np.pad(np.moveaxis(a, ax, 0).astype(np.float64), ((r + 1, r), (0, 0)), 'edge').cumsum(0); a = np.moveaxis((w[2 * r + 1:] - w[:-2 * r - 1]) / (2 * r + 1), 0, ax)
    return a.astype(np.float32)
def blur(a, r):
    f = lambda x: box(box(x, r), r)
    return f(a * got) / np.maximum(f(got.astype(np.float32)), 1e-3)
L = C @ np.array([.3, .59, .11], np.float32); band = np.clip((C[..., 2] - C[..., 0]) / 30, 0, 1) * got; band = np.clip(blur(band, 3) * 1.6, 0, 1); rest = (pos[..., 0] < -.38) & (band < .02) & got & (pos[..., 1] < .15); L = L * (1 + band * (np.median(L[rest]) / np.median(L[band > .9]) - 1))  # the band of the tail as pale as its hair
low = np.stack([blur(C[..., i], 6) for i in range(3)], -1); detail = np.clip((L + 6) / (blur(L, 22) + 6), .3, 1.5)
x, y, z = np.moveaxis(pos, -1, 0); lum = low.mean(-1); step = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
brown = step(low[..., 0] - low[..., 2], 25, 45) * step(-lum, -150, -125); hair = blur(brown * (y > .13) * (x > -.02) * (x < .36), 11); hair = np.clip(hair * 5 - .3, 0, 1)
tail = step(-x, .375, .40) * step(-y, -.20, -.17) * step(np.abs(z), .062, .05); hair = np.maximum(hair, tail); detail = np.where(tail > .5, np.minimum(detail, 1.1), detail)  # no light lines at the edges of the old band
new = np.zeros_like(C) + np.array(COAT['coat'], np.float32)
def lay(mask, name): new[:] = new + (np.array(COAT[name], np.float32) - new) * mask[..., None]
lay(step(-y, .02, .12) * step(-x, -.2, -.1) * .5 * (y > -.12), 'belly'); lay(step(-y, .16, .26), 'legs'); lay(step(-y, .372, .382), 'hoof'); lay(step(x, .435, .475), 'muzzle'); lay(hair, 'hair')
if who == 'dragon-knight':                                       # a dappled grey
    r = np.random.default_rng(3); c = r.uniform((-.42, -.12, -.16), (.2, .2, .16), (420, 3)); s = np.full(y.shape, 9., np.float32); at = got & (y > -.14) & (x < .2) & (hair < .3); q = pos[at]; s[at] = np.min(np.stack([np.linalg.norm(q - v, axis=1) for v in c]), 0); new *= (1 + .16 * step(-s, -.017, -.008) * at)[..., None]
new = np.clip(new * detail[..., None], 0, 255)
bad = ~got; fill = Image.fromarray(new.astype(np.uint8)); a = new * got[..., None]; k = got.astype(np.float32)      # colour carried over the seams
for r in (2, 4, 8, 16):
    f = lambda v: box(v, r); w = f(k); g = np.stack([f(a[..., i]) for i in range(3)], -1); m = bad & (w > 1e-4); new[m] = (g[m] / w[m][:, None]); bad &= ~m; a = new * (~bad)[..., None]; k = (~bad).astype(np.float32)
f = io.BytesIO(); Image.fromarray(np.clip(new, 0, 255).astype(np.uint8)).save(f, 'PNG'); img['mimeType'] = 'image/png'; blob[img['bufferView']] = f.getvalue()
at, parts = 0, []
for v, q in zip(V, blob): v['byteOffset'], v['byteLength'] = at, len(q); q += b'\0' * (-len(q) % 4); parts.append(q); at += len(q)
body = b''.join(parts); j['buffers'] = [{'byteLength': len(body)}]; t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
open(out, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(body)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(body), b'BIN\0') + body); print(who, 'texels', int(got.sum()), 'hair', round(float(hair[got].mean()), 3))
