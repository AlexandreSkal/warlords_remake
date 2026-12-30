"""Puts the Gobshooter in a state (T675); poses of rig/ and clips of animation/ go through here. A state:
  tip     nose down over the wheels, then left side down (degrees), then up (metres)
  winch   degrees, + winds      limbs   bend of the three bones of a limb, + draws the tips to the rear      broken  degrees the left limb hangs down
  seat    metres run to the bow      wheels  roll in degrees, + forward      loose   wheel -> (x, y, heading, tilt outward, roll), its height comes from the mesh
  cord    None: each half of the string runs from the seat to its knob; or {'l': way, 'r': way}, from its hold on the seat to its torn end
  gob     pose of gob.py; None: he is gone (size 0); away: 4 m under the ground too, or the game shows him shrinking between two frames      hop     matrix over him, in metres of the world, instead of the seat's; size: his; lies: he is let down to the ground
"""
import math
import numpy as np
from mathutils import Euler, Matrix, Vector as V
from machine import BONES, CORD, GOBLIN, HUBS, PARTS
from gob import Goblin, SIT
def crossing(me, points, part, who=tuple(HUBS)):
    """Which parts a loose wheel (or another part) passes through: {(wheel, part): faces}. The string, part of the bow, is there as well."""
    from mathutils.bvhtree import BVHTree
    of = np.array([part[q.vertices[0]] for q in me.polygons]); tree = {k: BVHTree.FromPolygons([V(p) for p in points], [me.polygons[i].vertices[:] for i in np.flatnonzero(of == PARTS.index(k))]) for k in PARTS}
    pairs = {(w, k): len(tree[w].overlap(tree[k])) for w in who for k in PARTS if k != w}; return {k: n for k, n in pairs.items() if n}


def string(me, points, part, cord):
    """Faces of the string that pass through the winch, the beam or the goblin. The first 12 cm, tied to the seat, do not count."""
    from mathutils.bvhtree import BVHTree
    rest = np.array([v.co for v in me.vertices]); far = np.minimum(*[np.linalg.norm(rest - np.array(a), axis=1) for a, _ in CORD.values()]) > .12
    of = np.array([part[q.vertices[0]] for q in me.polygons]); p = [V(x) for x in points]; own = [q.vertices[:] for q in me.polygons if all(cord[i] == 1 for i in q.vertices) and any(far[i] for i in q.vertices)]
    cut = BVHTree.FromPolygons(p, own); n = {k: len(cut.overlap(BVHTree.FromPolygons(p, [me.polygons[i].vertices[:] for i in np.flatnonzero(of == PARTS.index(k))]))) for k in ('winch', 'body', 'goblin')}; return {k: x for k, x in n.items() if x}


def flaps(me, part):
    """Faces of the goblin that are blue in his picture (the shoulder flaps and the patch), and all his others."""
    img = next(n.image for n in me.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and 'color' in n.image.name); w, h = img.size; px = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(h, w, 4); uv = np.array([l.uv for l in me.uv_layers[0].data]); blue, other = [], []
    for f in me.polygons:
        if part[f.vertices[0]] == PARTS.index('goblin'): u = uv[list(f.loop_indices)].mean(0); r, g, b = px[int(u[1] * h) % h, int(u[0] * w) % w, :3]; (blue if b > 1.25 * r and b > 1.05 * g else other).append(f.vertices[:])
    at = {}; same = [at.setdefault(tuple(round(x, 4) for x in v.co), v.index) for v in me.vertices]; return blue, other, same


def torn(points, cloth):
    """How often the flaps pass through his arms or body; faces that share a corner do not count."""
    from mathutils.bvhtree import BVHTree
    blue, other, same = cloth; p = [V(x) for x in points]; hits = BVHTree.FromPolygons(p, blue).overlap(BVHTree.FromPolygons(p, other)); return sum(not {same[v] for v in blue[i]} & {same[v] for v in other[j]} for i, j in hits)


ROPE = -.036      # where a torn half of the string points when its end lies on the ground: the mesh ends 5 cm before the middle of the knob it is aimed at
REST = dict(tip=(0, 0, 0), winch=0, limbs=(0, 0, 0), broken=0, seat=0, wheels=0, loose=None, gob=SIT, hop=None, size=1, away=False, lies=False, ground=False, cord=None)
rad = math.radians


class Machine:
    def __init__(self, rig, mesh):
        self.rig, self.mesh, self.b, self.gob = rig, mesh, rig.pose.bones, Goblin(); self.home = {b.name: b.matrix_local.copy() for b in rig.data.bones}; self.up = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}
        me = mesh.data; co = np.array([v.co for v in me.vertices]); part = np.array([d.value for d in me.attributes['part'].data]); of = lambda k: co[part == PARTS.index(k)]
        self.wheel = {w: of(w) - np.array(HUBS[w]) for w in HUBS}; self.hull = of('body'); self.man = of('goblin'); g = {x.index: x.name for x in mesh.vertex_groups}; ids = np.flatnonzero(part == PARTS.index('goblin'))
        self.skin = [[(g[q.group], q.weight) for q in me.vertices[i].groups] for i in ids]
    def low(self, m, p): return float((p @ np.array(m.to_3x3()).T + np.array(m.translation))[:, 2].min())
    def low_goblin(self, m):
        w = np.array([[dict(s).get(k, 0) for k in GOBLIN] for s in self.skin]) if not hasattr(self, 'W') else self.W; self.W = w; d = np.array([np.array(m[k] @ self.home[k].inverted()) for k in GOBLIN]); h = np.c_[self.man, np.ones(len(self.man))]
        return float(np.einsum('vb,bj,vj->v', w, d[:, 2, :], h).min())
    def set(self, state):
        k = {**REST, **state}; m = {}; H = self.home; T = Matrix.Translation; turn = lambda x=0, y=0, z=0: Euler((rad(x), rad(y), rad(z))).to_matrix().to_4x4(); m['root'] = H['root'].copy()
        x, y, up = k['tip']; m['body'] = T((0, 0, up)) @ H['body'] @ turn(x, y)
        if k['ground']: d = self.low(m['body'] @ H['body'].inverted(), self.hull); m['body'] = T((0, 0, .004 - d + up)) @ m['body']                                  # broken: it lies on the ground, never in it, never over it
        def child(n, local=Matrix()): m[n] = m[self.up[n]] @ H[self.up[n]].inverted() @ H[n] @ local
        child('winch', turn(k['winch'])); child('seat', T((0, -k['seat'], 0)))
        for s, w in (('l', 1), ('r', -1)):
            for i, a in enumerate(k['limbs']): child(f'bow_{s}_0{i + 1}', turn(0, k['broken'] if s == 'l' and i == 1 else 0, a * w))
        for s, (a, b) in CORD.items():
            n = 'cord_' + s; a = m['seat'] @ H['seat'].inverted() @ a; end = a + V(k['cord'][s]) if k['cord'] else m[f'bow_{s}_03'] @ H[f'bow_{s}_03'].inverted() @ b; d = V(end) - a
            if k['cord'] and k['ground'] and a.z + d.z < ROPE: d *= (a.z - ROPE) / -d.z                       # its torn end lies on the ground, never in it
            q = m['seat'].to_3x3() @ H['seat'].to_3x3().inverted() @ H[n].to_3x3()
            m[n] = T(a) @ (q.col[1].rotation_difference(d).to_matrix() @ q).to_4x4() @ Matrix.Scale(d.length / (CORD[s][1] - CORD[s][0]).length, 4)      # shorter and thinner alike: the crowds of Unreal know one size of a bone, not three (AnimSequenceTransformProvider.usf)
        for w in HUBS:
            if not k['loose']: m[w] = H[w] @ turn(k['wheels']); continue
            px, py, head, tilt, spin = k['loose'][w]; q = turn(z=head) @ turn(y=tilt if w[-1] == 'l' else -tilt) @ turn(spin); m[w] = T((px, py, .001 - self.low(q, self.wheel[w]))) @ q
        g = self.gob.pose(k['gob'] or SIT); over = k['hop'] if k['hop'] is not None else m['seat'] @ H['seat'].inverted(); g = {n: over @ a for n, a in g.items()}
        if k['ground'] and k['gob']:
            d = self.low_goblin(g)
            if d < .004 or k['lies']: g = {n: T((0, 0, .004 - d)) @ a for n, a in g.items()}
        size = k['size'] if k['gob'] else 0
        if size != 1: c = g['goblin'].translation.copy(); g = {n: T(c) @ Matrix.Scale(max(size, .0001), 4) @ T(-c) @ a for n, a in g.items()}
        if k['away']: g = {n: T((0, 0, -4)) @ a for n, a in g.items()}
        m.update(g)
        for n, b in self.b.items():                                                                 # by hand, so that no update of the scene is needed
            p = self.up[n]; b.rotation_mode = 'QUATERNION'; b.matrix_basis = (m[p] @ H[p].inverted() @ H[n]).inverted() @ m[n] if p else H[n].inverted() @ m[n]
        self.m = m; return k
