"""Put gloss and bronze of a Tripo model right in its pictures (T635).

    python3 -I tune.py <in.glb> <out.glb> [skin=140] [metal=95] [bronze=168,114,58] [orange=.42] [tint=1.08,1.18,1.24]

Tripo gives oiled skin a roughness near glass, and `delight` turns bronze orange. `skin` and `metal` are the lowest roughness
(0 to 255) of what is not metal and of what is; `bronze` is the middle colour the orange metal gets,
`orange` the most blue it has for its red; `tint` multiplies red, green
and blue, for a model darker or redder than its views (T655). The mesh is not touched.
"""
import io, json, struct, sys
import numpy as np
from PIL import Image, ImageFilter

src, out, *more = sys.argv[1:]; opt = dict(a.split('=') for a in more)
data = open(src, 'rb').read(); size = struct.unpack('<I', data[12:16])[0]; doc = json.loads(data[20:20 + size]); base = 28 + size
views = doc['bufferViews']; blob = [data[base + v.get('byteOffset', 0):base + v.get('byteOffset', 0) + v['byteLength']] for v in views]
m = doc['materials'][0]['pbrMetallicRoughness']
def picture(kind): return doc['images'][doc['textures'][m[kind]['index']]['source']]
def load(kind): return np.asarray(Image.open(io.BytesIO(blob[picture(kind)['bufferView']])).convert('RGB')).astype(np.float32)
def save(kind, a):
    f = io.BytesIO(); Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8)).save(f, 'JPEG', quality=95, subsampling=0); p = picture(kind); p['mimeType'] = 'image/jpeg'; blob[p['bufferView']] = f.getvalue()
colour, orm = load('baseColorTexture'), load('metallicRoughnessTexture')
r, g, b = np.moveaxis(colour, -1, 0); shine = np.clip((orm[..., 2] - 60) / 60, 0, 1)
if 'bronze' in opt:
    w = np.clip((float(opt.get('orange', .42)) - b / np.maximum(r, 1)) / .10, 0, 1) * np.clip((r - 90) / 30, 0, 1) * shine; sure = w > .9; assert sure.any(), 'no metal is that orange: raise orange='; mid = np.median(colour[sure], 0); to = np.array([float(v) for v in opt['bronze'].split(',')])
    print('bronze texels', int(sure.sum()), 'from', mid.astype(int), 'to', to.astype(int))
    colour += (np.clip(colour * .75 + mid * .25, 0, 255) * (to / np.maximum(mid, 1)) - colour) * w[..., None]
    pale = np.clip((b / np.maximum(r, 1) - .74) / .08, 0, 1) * np.clip((r - 85) / 30, 0, 1) * (b < r * 1.3)  # grey rims `delight` leaves on the edges of the metal
    near = np.asarray(Image.fromarray((sure * 255).astype(np.uint8)).resize((512, 512), Image.BOX).filter(ImageFilter.MaxFilter(9)).resize(sure.shape[::-1])) / 255.; near = np.clip(near * 3, 0, 1) * pale
    print('rim texels', int((near > .5).sum())); colour += (to * .55 - colour) * near[..., None]; save('baseColorTexture', colour)
if 'tint' in opt: colour *= np.array([float(v) for v in opt['tint'].split(',')], np.float32); save('baseColorTexture', colour)
low = float(opt.get('skin', 140)) * (1 - shine) + float(opt.get('metal', 95)) * shine
orm[..., 1] = np.where(orm[..., 1] < low, low + (orm[..., 1] - low) * .25, orm[..., 1]); save('metallicRoughnessTexture', orm)
at, parts = 0, []
for v, p in zip(views, blob): v['byteOffset'], v['byteLength'] = at, len(p); p += b'\0' * (-len(p) % 4); parts.append(p); at += len(p)
body = b''.join(parts); doc['buffers'] = [{'byteLength': len(body)}]; text = json.dumps(doc, separators=(',', ':')).encode(); text += b' ' * (-len(text) % 4)
open(out, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(text) + len(body)) + struct.pack('<I4s', len(text), b'JSON') + text + struct.pack('<I4s', len(body), b'BIN\0') + body)
