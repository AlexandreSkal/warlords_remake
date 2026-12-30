"""Give the Kobold the long arms of his approved concept and of WBC2, which the T-pose drawing foreshortened (T673).

    python3 -I long_arms.py <body-high.glb> <out.glb> [1.75]

Upper arm and forearm get longer by this factor, with soft ends at shoulder and wrist; shoulder, hand and thickness stay.
Works on the decoded Tripo file (Y up, arms along Z, longest side 1); the texture goes along with the points.
"""
import json, struct, sys
import numpy as np

src, out, *more = sys.argv[1:]; most = float(more[0]) if more else 1.75
data = bytearray(open(src, 'rb').read()); size = struct.unpack('<I', data[12:16])[0]; doc = json.loads(data[20:20 + size]); base = 28 + size
def view(i):
    a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; assert a['componentType'] == 5126 and a['type'] == 'VEC3', a
    step = v.get('byteStride', 12); at = base + v.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.ndarray((a['count'], 3), '<f4', data, at, (step, 4)), a
prims = [p for m in doc['meshes'] for p in m['primitives']]
assert all(not n.get('matrix') and n.get('scale', [1, 1, 1]) == [1, 1, 1] and n.get('rotation', [0, 0, 0, 1]) == [0, 0, 0, 1] for n in doc['nodes']), 'the points must be in the axes of the file'
tall = max(np.ptp(view(p['attributes']['POSITION'])[0][:, 1]) for p in prims); M = tall / 1.75                 # one metre: he is 1.75 m tall
at = np.linspace(0, 1.2, 4801); k = np.interp(at, [.30, .38, .62, .68], [1, most, most, 1]); to = np.concatenate([[0], np.cumsum((k[1:] + k[:-1]) / 2 * np.diff(at))])
seen = set()
for p in prims:
    pos, a = view(p['attributes']['POSITION']); i = p['attributes']['POSITION']
    if i in seen: continue
    seen.add(i); z = pos[:, 2].copy() / M; pos[:, 2] = np.sign(z) * np.interp(abs(z), at, to) * M
    a['min'], a['max'] = pos.min(0).tolist(), pos.max(0).tolist()
    p['attributes'].pop('NORMAL', None)                                          # make_light.py makes them anew from the shape
text = json.dumps(doc, separators=(',', ':')).encode(); text += b' ' * (-len(text) % 4); rest = bytes(data[20 + size:])
open(out, 'wb').write(struct.pack('<4sII', b'glTF', 2, 20 + len(text) + len(rest)) + struct.pack('<I4s', len(text), b'JSON') + text + rest)
print('arms', f'{to[-1] - at[-1]:.2f} m longer each, half span {np.interp(.98, at, to):.2f} m')
