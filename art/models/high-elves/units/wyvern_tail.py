"""Takes away the second tip of a tail that Tripo grew under the tail of the Wyvern (T694): its points go up into the tail.

python3 -I wyvern_tail.py <body-high.glb> <out.glb>      axes of the file after turn.py: +X head, +Y up
"""
import json, struct, sys
import numpy as np
d = open(sys.argv[1], 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + n]); b = bytearray(d[28 + n:]); q = j['accessors'][j['meshes'][0]['primitives'][0]['attributes']['POSITION']]; v = j['bufferViews'][q['bufferView']]
s = v.get('byteStride', 12) // 4; o = v.get('byteOffset', 0) + q.get('byteOffset', 0); a = np.frombuffer(b, np.float32, count=(q['count'] - 1) * s + 3, offset=o).copy(); rows = np.arange(q['count'])[:, None] * s + np.arange(3); P = a[rows]
under = np.interp(P[:, 0], [.02, .05, .08, .11, .17], [.186, .187, .190, .190, .165]); m = (P[:, 0] > .02) & (P[:, 0] < .17) & (np.abs(P[:, 2]) < .05) & (P[:, 1] < under); P[m, 1] = under[m]; a[rows] = P; b[o:o + a.nbytes] = a.tobytes()
open(sys.argv[2], 'wb').write(d[:28 + n] + bytes(b)); print('moved', int(m.sum()), 'of', len(P))
