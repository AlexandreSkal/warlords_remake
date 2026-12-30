"""Give the Troll the arms of his approved concept and of WBC2, which the T-pose drawing foreshortened (T679).

    python3 -I long_arms.py <body-high.glb> <out.glb> [length=1.66] [hand=1.36] [wide=1.18]

Upper arm and forearm get `length` times as long, the hand `hand` times, and all of it `wide` times as thick, with a soft start at the
shoulder; the body stays. Works on the decoded Tripo file (Y up, arms along Z, longest side 1) and gives it longest side 1 again; the
texture goes along with the points. The Kobold has the simpler one, `../../kobold/light/long_arms.py`, length only.
"""
import json, struct, sys
import numpy as np

src, out, *more = sys.argv[1:]; opt = {k: float(v) for k, v in (a.split('=') for a in more)}; LONG, HAND, WIDE = opt.get('length', 1.66), opt.get('hand', 1.36), opt.get('wide', 1.18)
SHOULDER, ARM, WRIST = .205, .265, .400                                         # off the middle: where it starts, where it is full, where the hand begins
data = bytearray(open(src, 'rb').read()); size = struct.unpack('<I', data[12:16])[0]; doc = json.loads(data[20:20 + size]); base = 28 + size


def view(i):
    a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; assert a['componentType'] == 5126 and a['type'] == 'VEC3', a
    return np.ndarray((a['count'], 3), '<f4', data, base + v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride', 12), 4)), a


prims = {p['attributes']['POSITION']: p for m in doc['meshes'] for p in m['primitives']}
assert all(not n.get('matrix') and n.get('scale', [1, 1, 1]) == [1, 1, 1] and n.get('rotation', [0, 0, 0, 1]) == [0, 0, 0, 1] for n in doc['nodes']), 'the points must be in the axes of the file'
smooth = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1))
at = np.linspace(0, .6, 6001); k = 1 + (LONG - 1) * smooth((at - SHOULDER) / (ARM - SHOULDER)); k = k + (HAND - k) * smooth((at - WRIST + .02) / .04); to = np.concatenate([[0], np.cumsum((k[1:] + k[:-1]) / 2 * np.diff(at))])
every = np.concatenate([np.array(view(i)[0]) for i in prims]); z = abs(every[:, 2]); bins = np.arange(.24, .46, .01); side = {}
for s in (1, -1):                                                                 # the line in the middle of each arm: forward and up, by how far out
    rows = [every[(every[:, 1] > 0) & (every[:, 2] * s > b - .008) & (every[:, 2] * s < b + .008)][:, :2] for b in bins]; mid = np.array([(r.min(0) + r.max(0)) / 2 for r in rows]); side[s] = [np.polyfit(bins, mid[:, c], 2) for c in (0, 1)]
for i in prims:
    p, _ = view(i); d = np.where(p[:, 1] > 0, abs(p[:, 2]), 0); up = p[:, 1] > 0                     # the feet stand as far out as the shoulders
    s = np.sign(p[:, 2]); g = 1 + (WIDE - 1) * smooth((d - SHOULDER) / (ARM - SHOULDER + .02))
    for one in (1, -1):
        w = (s == one) & (d > SHOULDER)
        for c in (0, 1): m = np.polyval(side[one][c], np.clip(d[w], .24, .46)); p[w, c] = m + (p[w, c] - m) * g[w]
    p[up, 2] = (s * np.interp(d, at, to))[up]
long = max(np.ptp(np.concatenate([view(i)[0] for i in prims]), axis=0))
for i, prim in prims.items():
    p, a = view(i); p /= long; a['min'], a['max'] = p.min(0).tolist(), p.max(0).tolist(); prim['attributes'].pop('NORMAL', None)       # make_light.py makes them anew from the shape
text = json.dumps(doc, separators=(',', ':')).encode(); text += b' ' * (-len(text) % 4); rest = bytes(data[20 + size:])
open(out, 'wb').write(struct.pack('<4sII', b'glTF', 2, 20 + len(text) + len(rest)) + struct.pack('<I4s', len(text), b'JSON') + text + rest)
tall = np.ptp(every[:, 1]); print(f'arm from the shoulder joint to the finger tips: {(to[-1] - np.interp(.2, at, to) - (.1 * HAND)) / tall:.2f} heights; scale {1 / long:.4f}; hand begins at {np.interp(WRIST, at, to) / long:.3f}; height {tall / long:.4f}')
