"""Decoded GLB of the Tripo page, turned so that its front is +X in Blender, as the scripts of the project want it (T694).

python3 -I turn.py <in.glb> <out.glb> [front|left|right|back]      which side of the thing was given to Tripo as its front view

The page exports the front to -Y in Blender (+Z in the file), the MCP export of the older units to +X.
"""
import json, struct, sys
import numpy as np
src, out, *side = sys.argv[1:]; turn = {'front': 0, 'left': -90, 'back': 180, 'right': 90}[side[0] if side else 'front']
d = open(src, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + n]); b = bytearray(d[28 + n:])
a = np.radians(90 - turn); c, s = np.cos(a), np.sin(a); R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])  # about the upright axis of the file: +Z to +X
assert all(not ({'rotation', 'matrix', 'translation'} & set(q)) for q in j['nodes']), 'a node is moved'
done = set()
for m in j['meshes']:
    for p in m['primitives']:
        for k in ('POSITION', 'NORMAL', 'TANGENT'):
            i = p['attributes'].get(k)
            if i is None or i in done: continue
            done.add(i); q = j['accessors'][i]; assert q['componentType'] == 5126, k; v = j['bufferViews'][q['bufferView']]; w = {'VEC3': 3, 'VEC4': 4}[q['type']]; step = v.get('byteStride', 4 * w) // 4
            t = np.frombuffer(b, np.float32, count=(q['count'] - 1) * step + w, offset=v.get('byteOffset', 0) + q.get('byteOffset', 0)); rows = np.arange(q['count'])[:, None] * step + np.arange(3); new = t[rows] @ R.T; t = t.copy(); t[rows] = new
            o = v.get('byteOffset', 0) + q.get('byteOffset', 0); b[o:o + t.nbytes] = t.tobytes()
            if k == 'POSITION': q['min'], q['max'] = new.min(0).tolist(), new.max(0).tolist()
t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
open(out, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(b)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(b), b'BIN\0') + b)
print(out.split('/')[-1], 'turned', 90 - turn)
