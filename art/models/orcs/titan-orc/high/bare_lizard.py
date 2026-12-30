"""The stone lizard of the Basilisk as the mount of the Titan: no stripe, dull eyes, darker stone (T676).

    python3 -I bare_lizard.py <body-high.glb of minotaurs/basilisk model/body> <out.glb>

Only the colour picture changes. The blue of the stripe becomes the grey of the stone beside it and keeps its light and dark; the red eyes become dull amber.
"""
import io, json, struct, sys
import numpy as np
from PIL import Image, ImageFilter

src, out = sys.argv[1:3]
data = open(src, 'rb').read(); size = struct.unpack('<I', data[12:16])[0]; doc = json.loads(data[20:20 + size]); base = 28 + size
blob = [data[base + v.get('byteOffset', 0):base + v.get('byteOffset', 0) + v['byteLength']] for v in doc['bufferViews']]
pic = doc['images'][doc['textures'][doc['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]
a = np.asarray(Image.open(io.BytesIO(blob[pic['bufferView']])).convert('RGB')).astype(np.float32); r, g, b = np.moveaxis(a, -1, 0); lum = a @ np.array([.3, .59, .11], np.float32)


def grow(m, n): return np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(n)).filter(ImageFilter.GaussianBlur(n / 4))) / 255.
def soft(x, s):  # Gauss by Fourier: Pillow does not blur floating numbers
    f = [np.exp(-2 * (np.pi * s * np.fft.fftfreq(n)) ** 2) for n in x.shape]; return np.fft.ifft2(np.fft.fft2(x) * f[0][:, None] * f[1][None]).real


# --- the stripe: anything bluer than stone, with its paler rim
blue = np.clip((b - r * 1.10 - 3) / 10, 0, 1); near = grow(blue > .5, 13); w = np.maximum(blue, near * np.clip((b - r * 1.0) / 6, 0, 1))
stone = (w < .02) & (near < .02) & (abs(r - b) < 34) & (lum > 45) & (lum < 170); mean = np.median(a[stone], 0); print('stripe', f'{(w > .5).mean():.1%}', 'stone', mean.round())
# light and dark of the painted plates stay; grain of real stone comes from another place of the picture
fold = np.clip(lum / np.maximum(soft(lum * w, 24) / np.maximum(soft(w, 24), .02), 8), .45, 1.7)
grain = np.where(stone, lum / np.maximum(soft(np.where(stone, lum, mean.mean()), 10), 8), 1); grain = np.clip(np.roll(grain, (317, 541), (0, 1)), .7, 1.35)
stain = 1 + .10 * soft(np.random.default_rng(6).normal(size=lum.shape), 20) / soft(np.random.default_rng(6).normal(size=lum.shape), 20).std()
paint = mean * (fold ** 1.3 * grain * stain)[..., None]; a = a + (paint - a) * w[..., None]

# --- the eyes: glowing red to dull amber; the horns are orange, never that red
red = np.clip((r - np.maximum(g, b) * 2.1) / 25, 0, 1) * (r > 90); red = grow(red > .5, 5) * np.clip((r - g * 1.5) / 20, 0, 1); print('eyes', int((red > .5).sum()))
l = a @ np.array([.3, .59, .11], np.float32); eye = np.stack([l * 1.15 + 8, l * .82 + 5, l * .42], -1); a = a + (np.clip(eye, 0, 190) - a) * red[..., None]

# --- as in the approved sheet: darker, colder iron grey stone; the horns stay ochre amber
horn = np.clip((r / np.maximum(b, 1) - 1.55) / .3, 0, 1); a = a * (np.array([.80, .82, .87]) + (np.array([.86, 1.02, 1.05]) - np.array([.80, .82, .87])) * horn[..., None])
a = a + (a.mean(-1, keepdims=True) * np.array([1.0, .99, .97]) - a) * (.75 * (1 - horn) * (1 - np.clip(red, 0, 1)) * (a[..., 2] > a[..., 0] - 12))[..., None]       # the last blue goes
f = io.BytesIO(); Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8)).save(f, 'PNG'); pic['mimeType'] = 'image/png'; blob[pic['bufferView']] = f.getvalue()
at, parts = 0, []
for v, p in zip(doc['bufferViews'], blob): v['byteOffset'], v['byteLength'] = at, len(p); p += b'\0' * (-len(p) % 4); parts.append(p); at += len(p)
body = b''.join(parts); doc['buffers'] = [{'byteLength': len(body)}]; text = json.dumps(doc, separators=(',', ':')).encode(); text += b' ' * (-len(text) % 4)
open(out, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(text) + len(body)) + struct.pack('<I4s', len(text), b'JSON') + text + struct.pack('<I4s', len(body), b'BIN\0') + body)
