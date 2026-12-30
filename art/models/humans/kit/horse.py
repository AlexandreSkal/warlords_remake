"""Skeleton and weights of the horses of the Humans: the mounts of the three riders and the Pegasus (T607).

The names are those of the Griffon (T507): four legs do not fit the humanoid skeleton, `root` is on top as in every unit. At rest all axes are those of
the world, facing -Y, +X its own left: a turn + about X dips the front and swings a hanging leg back.
J: joints in metres, x for the left side. `pelvis spine_01 spine_02 neck_01 head tail_01 tail_02 tail_03`, front leg `upperarm` (shoulder), `lowerarm`
(knee), `hand` (fetlock), hind leg `thigh` (hip), `calf` (stifle), `foot` (hock), `ball` (fetlock). A horse that stands with one leg ahead has
`lowerarm_l`, `lowerarm_r` and so on, each with a positive x too.
"""
import bpy
import numpy as np
from mathutils import Matrix, Vector

LEVEL = Matrix.Identity(3); FRONT, HIND = ('upperarm', 'lowerarm', 'hand'), ('thigh', 'calf', 'foot', 'ball')


def own(J, s):
    """The joints with those of the legs on side s."""
    return {**J, **{k[:-2]: v for k, v in J.items() if k.endswith('_' + s)}}


def bones(J):
    """(name, parent, joint, axes), parents first."""
    B = [('root', None, Vector(), LEVEL)]
    for n, p in (('pelvis', 'root'), ('spine_01', 'pelvis'), ('spine_02', 'spine_01'), ('neck_01', 'spine_02'), ('head', 'neck_01'), ('tail_01', 'pelvis'), ('tail_02', 'tail_01'), ('tail_03', 'tail_02')): B.append((n, p, Vector(J[n]), LEVEL))
    for s, k in (('l', 1), ('r', -1)):
        for leg, top in ((FRONT, 'spine_02'), (HIND, 'pelvis')):
            for i, n in enumerate(leg): x, y, z = own(J, s)[n]; B.append((f'{n}_{s}', f'{leg[i - 1]}_{s}' if i else top, Vector((k * x, y, z)), LEVEL))
    return B


def armature(B):
    data = bpy.data.armatures.new('Armature'); rig = bpy.data.objects.new('Armature', data); bpy.context.scene.collection.objects.link(rig)
    bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    for name, parent, at, axes in B:
        e = data.edit_bones.new(name); e.head = at; e.tail = Vector(at) + axes.col[1] * .1; e.align_roll(axes.col[2])
        if parent: e.parent = data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT'); return rig


def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def weights(co, edges, J, cloth=None, skirt=.4, thick=.125, look=(-.8, .35), low=False, brush=.15, paw=None):
    """Weights by bone name for the points of a horse. cloth(x, y, z): what hangs round the legs, moves with the trunk and only `skirt` of it with the leg under it.
    low: a belly that hangs lower than the elbows (a wolf, T677) is told from the leg by its distance; brush: half the width of the tail.
    paw: way (ahead as -y, z) in which a flat foot leaves its last joint; a hoof goes straight down (T703)."""
    J = {**{k[:-2]: v for k, v in J.items() if k.endswith('_l')}, **J}; n = len(co); X, Y, Z = co.T; W = {b[0]: np.zeros(n) for b in bones(J)}; hang = cloth(X, Y, Z) if cloth else np.zeros(n, bool)

    def chain(share, first, keys):
        left = share.astype(float); rest = first
        for bone, along, a, b in keys: t = ramp(along, a, b); W[rest] += left * (1 - t); left = left * t; rest = bone
        W[rest] += left

    def past(at, way): way = np.array(way, float) / np.hypot(*way); return (Y - at[1]) * way[0] + (Z - at[2]) * way[1]
    t1, t2, t3 = (J[f'tail_0{i}'] for i in (1, 2, 3)); tail = ramp(Y, t1[1] - .06, t1[1] + .03) * (abs(X) < brush) * ((Z < t1[2] + .12) | (Y > t1[1] + .02)); tail = np.where(Z < t1[2] - .32, ((Y > J['foot'][1] + .10) & (abs(X) < brush) | (Y > J['foot'][1] + .05) & (abs(X) < .08)), tail)
    if t3[1] - t1[1] > abs(t3[2] - t1[2]): chain(tail, 'tail_01', [('tail_02', Y, t2[1] - .18, t2[1] + .18), ('tail_03', Y, t3[1] - .18, t3[1] + .18)])      # a dragon holds it out behind (T703)
    else: chain(tail, 'tail_01', [('tail_02', -Z, -t2[2] - .10, -t2[2] + .10), ('tail_03', -Z, -t3[2] - .10, -t3[2] + .10)])
    legs = np.zeros(n)
    middle = J
    for s, k in (('l', 1), ('r', -1)):
        side = X * k > 0; J = own(middle, s)
        for leg, half in ((FRONT, Y < J['spine_01'][1]), (HIND, Y >= J['spine_01'][1])):
            top, low = J[leg[0]], J[leg[-1]]; bottom = J[leg[1]][2] + .42 * (top[2] - J[leg[1]][2]) if leg is FRONT else J['calf'][2] - .06       # below it the leg stands free of the belly
            axis = [np.interp(Z, [J[q][2] for q in leg[::-1]], [J[q][i] for q in leg[::-1]]) for i in (0, 1)]; far = np.hypot(X * k - axis[0], (Y - axis[1]) * .8)
            free = half & side & ~hang; up = (1 - ramp(Z, bottom, top[2] + .16)) * (1 - ramp(far, thick, thick * 2.3)) * ramp(X * k, .0, .09)
            amount = np.where(free, np.where(Z < bottom, np.where(Z < J[leg[1]][2] + (.10 if leg is FRONT and not low else -.10 if leg is FRONT else -.25), 1, 1 - ramp(far, 1.2 * thick, 1.92 * thick)), up), 0) * (1 - tail); under = half & side & hang; amount = np.where(under, skirt * (1 - ramp(Z, bottom - .2, top[2])) * (1 - ramp(far, .10, .34)), amount); legs += amount
            keys = [(f'{q}_{s}', past(J[q], (.5 * (J[leg[i + 2]][1] - J[leg[i]][1]) if i + 2 < len(leg) else (paw or (0, -1))[0], -.5 * (J[leg[i]][2] - J[leg[i + 2]][2]) if i + 2 < len(leg) else (paw or (0, -1))[1])), -.07 if i + 2 < len(leg) else -.045, .07 if i + 2 < len(leg) else .03) for i, q in enumerate(leg[1:])]
            if under.any(): keep = np.where(under, amount, 0); W[f'{leg[0]}_{s}'] += keep; amount = amount - keep
            chain(amount, f'{leg[0]}_{s}', keys)
    J = middle; nk, hd = J['neck_01'], J['head']; way = (hd[1] - nk[1], hd[2] - nk[2]); s1, s2 = J['spine_01'][1], J['spine_02'][1]
    chain(np.clip(1 - legs - tail, 0, 1), 'pelvis', [('spine_01', -Y, -s1 - .17, -s1 + .17), ('spine_02', -Y, -s2 - .16, -s2 + .16), ('neck_01', past(nk, way), -.16, .20), ('head', past(hd, look), -.10, .06)])
    names = list(W); M = np.stack([W[k] for k in names], 1); M[M < .01] = 0; M /= np.maximum(M.sum(1, keepdims=True), 1e-6); a, b = edges.T; near = np.maximum(np.bincount(np.r_[a, b], minlength=n), 1)[:, None]
    soft = (ramp(Z, J['lowerarm'][2], J['lowerarm'][2] + .15) * (1 - ramp(Z, nk[2] - .05, nk[2] + .08)) * .6 * (1 - tail))[:, None]           # crotch, belly and armpits: share with the neighbours
    for _ in range(8): mean = np.zeros_like(M); np.add.at(mean, a, M[b]); np.add.at(mean, b, M[a]); M = M * (1 - soft) + mean / near * soft
    return names, M


def paint(o, names, M):
    """Four bones a point, sum 1."""
    M = M.copy(); M[M < .01] = 0; top = np.argsort(-M, 1)[:, 4:]; np.put_along_axis(M, top, 0, 1); M /= M.sum(1, keepdims=True); o.vertex_groups.clear()
    for i, k in enumerate(names):
        g = o.vertex_groups.new(name=k)
        for v in np.flatnonzero(M[:, i]): g.add([int(v)], float(M[v, i]), 'REPLACE')


def bind(o, rig, names, M):
    paint(o, names, M); o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig


# --- a winged horse with a rider (T651): `wing` in RIDE = dict(root=(x, y, z) where the left arm of the wing leaves the body, spread=size beside the horse,
# joints=(elbow, wrist) in metres from the root). The light wing is the left one as make_light leaves it: 1 long along its Y, tip at +Y, leading edge +Z.
def wing_ends(G):
    r = Vector(G['root']); return [r] + [r + Vector((d, 0, 0)) for d in G['joints']]


def wing_bones(G):
    """Three bones a wing under `spine_02`: shoulder, elbow, wrist; +Y to the tip, +Z out of the upper side."""
    B = []
    for s, k in (('l', 1), ('r', -1)):
        for i, p in enumerate(wing_ends(G)): y = Vector((k, 0, 0)); z = Vector((0, 0, 1)); B.append((f'wing_{s}_0{i + 1}', f'wing_{s}_0{i}' if i else 'spine_02', Vector((k * p.x, p.y, p.z)), Matrix((y.cross(z), y, z)).transposed()))
    return B


def wing(path, k, G):
    """The left wing, spread level and weighted; mirror() makes the right one after the texture, so both share the picture."""
    import join_unit as ju
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); new = [x for x in bpy.data.objects if x not in old]; o = next(x for x in new if x.type == 'MESH'); t = o.matrix_world.copy(); o.parent = None; o.data.transform(t); o.matrix_world = Matrix(); o.name = 'wing'
    for x in new:
        if x != o: bpy.data.objects.remove(x)
    ju.weld(o); o.data.transform(Matrix.Scale(k * G['spread'], 4) @ Matrix(((0, 1, 0, 0), (0, 0, -1, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))); p = ju.points(o); r = Vector(G['root'])
    o.data.transform(Matrix.Translation(r - Vector((p[:, 0].min() + G.get('in_', .05), p[:, 1].min() + G.get('lead', .10), 0)))); x = ju.points(o)[:, 0] - r.x; h = G.get('soft', .14); W = [np.ones(len(x))]       # soft: metres on each side of a joint over which the wing bends
    for a, b in ((0, h + .02), *((d - h, d + h) for d in G['joints'])): t = ramp(x, a, b); W.append(W[-1] * t); W[-2] = W[-2] * (1 - t)
    paint(o, ['spine_02', *(f'wing_l_0{i + 1}' for i in range(len(W) - 1))], np.stack(W, 1)); return o


def mirror(o, part):
    """The faces of this part again on the other side, with the weights of the bones of that side."""
    import bmesh
    swap = {g.index: (o.vertex_groups.get(g.name.replace('_l_', '_r_')) or o.vertex_groups.new(name=g.name.replace('_l_', '_r_'))).index for g in list(o.vertex_groups) if g.name.startswith('wing_l_')}
    bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.verts.layers.int['part']; dl = bm.verts.layers.deform.active; last = max(v[lay] for v in bm.verts) + 1
    own = [f for f in bm.faces if f.verts[0][lay] == part]; new = bmesh.ops.duplicate(bm, geom=list({g for f in own for g in (f, *f.edges, *f.verts)}))['geom']
    for v in new:
        if isinstance(v, bmesh.types.BMVert): v.co.x *= -1; v[lay] = last; d = dict(v[dl].items()); v[dl].clear(); [v[dl].__setitem__(swap.get(g, g), w) for g, w in d.items()]
    bmesh.ops.reverse_faces(bm, faces=[f for f in new if isinstance(f, bmesh.types.BMFace)]); bm.to_mesh(o.data); bm.free(); o.data.update()


def drop(o, B, names):
    """Without these bones: their skin goes with the bone above, as do the bones under them. For a unit that would pass the limit of bones."""
    for k in names:
        up = next(b[1] for b in B if b[0] == k); g = o.vertex_groups.get(k)
        if g:
            to = o.vertex_groups.get(up) or o.vertex_groups.new(name=up); had = [(v.index, e.weight) for v in o.data.vertices for e in v.groups if e.group == g.index]
            for i, w in had: to.add([i], w, 'ADD')
            o.vertex_groups.remove(g)
        B = [(n, up if p == k else p, at, axes) for n, p, at, axes in B if n != k]
    return B
