"""The wing of the Dragon of the Dwarves in the colours of the Titan's golden dragon (T694, shared parts: T645): only its picture.

python3 -I gold_wing.py <wing.glb> <out.glb>
Bones (red or blue there, all brighter than the skin) become the blue of the race, the skin gold; the veins and folds stay.
"""
import io, json, struct, sys
import numpy as np
from PIL import Image, ImageFilter
d = open(sys.argv[1], 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + n]); V = j['bufferViews']; blob = [d[28 + n + v.get('byteOffset', 0):][:v['byteLength']] for v in V]
img = j['images'][j['textures'][j['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]; im = Image.open(io.BytesIO(blob[img['bufferView']])).convert('RGB'); S = im.size[0]
f = lambda i, r: np.asarray(i.filter(ImageFilter.BoxBlur(r * S / 2048)).filter(ImageFilter.BoxBlur(r * S / 2048))).astype(np.float32); step = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
C = np.asarray(im).astype(np.float32); B = f(im, 5); L = C @ np.array([.4, .45, .15], np.float32); wide = f(Image.fromarray(L.astype(np.uint8)), 24)
red = step(B[..., 0], 142, 160) * step(B[..., 0] - B[..., 1], 76, 88); blue = step(B[..., 2] - B[..., 0], 0, 22); joint = step(B[..., 2] - B[..., 1], -5, 3) * step(B.max(-1), 118, 138); bone = np.maximum(np.maximum(red, blue), joint); bone = step(f(Image.fromarray((bone * 255).astype(np.uint8)), 9) / 255, .30, .55)[..., None]  # joint: where red turns into blue
skin = np.array([204, 158, 88], np.float32) * (.50 + .62 * step(L, 14, 120))[..., None]; skin += np.array([-18, -34, -30], np.float32) * step(C[..., 0] - C[..., 1], 50, 110)[..., None]   # reddish veins, as in the concept
hard = np.array([34, 58, 112], np.float32) * np.clip((L + 12) / (wide + 12), .55, 1.45)[..., None]
out = io.BytesIO(); Image.fromarray(np.clip(skin + (hard - skin) * bone, 0, 255).astype(np.uint8)).save(out, 'PNG'); img['mimeType'] = 'image/png'; blob[img['bufferView']] = out.getvalue(); at, parts = 0, []
for v, q in zip(V, blob): v['byteOffset'], v['byteLength'] = at, len(q); q += b'\0' * (-len(q) % 4); parts.append(q); at += len(q)
body = b''.join(parts); j['buffers'] = [{'byteLength': len(body)}]; t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
open(sys.argv[2], 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(body)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(body), b'BIN\0') + body); print('bones', round(float(bone.mean()), 3))
