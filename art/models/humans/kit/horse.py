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


def weights(co, edges, J, cloth=None, skirt=.4, thick=.125):
    """Weights by bone name for the points of a horse. cloth(x, y, z): what hangs round the legs, moves with the trunk and only `skirt` of it with the leg under it."""
    J = {**{k[:-2]: v for k, v in J.items() if k.endswith('_l')}, **J}; n = len(co); X, Y, Z = co.T; W = {b[0]: np.zeros(n) for b in bones(J)}; hang = cloth(X, Y, Z) if cloth else np.zeros(n, bool)

    def chain(share, first, keys):
        left = share.astype(float); rest = first
        for bone, along, a, b in keys: t = ramp(along, a, b); W[rest] += left * (1 - t); left = left * t; rest = bone
        W[rest] += left

    def past(at, way): way = np.array(way, float) / np.hypot(*way); return (Y - at[1]) * way[0] + (Z - at[2]) * way[1]
    t1, t2, t3 = (J[f'tail_0{i}'] for i in (1, 2, 3)); tail = ramp(Y, t1[1] - .06, t1[1] + .03) * (abs(X) < .15) * ((Z < t1[2] + .12) | (Y > t1[1] + .02)); tail = np.where(Z < t1[2] - .32, ((Y > J['foot'][1] + .10) & (abs(X) < .15) | (Y > J['foot'][1] + .05) & (abs(X) < .08)), tail)
    chain(tail, 'tail_01', [('tail_02', -Z, -t2[2] - .10, -t2[2] + .10), ('tail_03', -Z, -t3[2] - .10, -t3[2] + .10)])
    legs = np.zeros(n)
    middle = J
    for s, k in (('l', 1), ('r', -1)):
        side = X * k > 0; J = own(middle, s)
        for leg, half in ((FRONT, Y < J['spine_01'][1]), (HIND, Y >= J['spine_01'][1])):
            top, low = J[leg[0]], J[leg[-1]]; bottom = J[leg[1]][2] + .42 * (top[2] - J[leg[1]][2]) if leg is FRONT else J['calf'][2] - .06       # below it the leg stands free of the belly
            axis = [np.interp(Z, [J[q][2] for q in leg[::-1]], [J[q][i] for q in leg[::-1]]) for i in (0, 1)]; far = np.hypot(X * k - axis[0], (Y - axis[1]) * .8)
            free = half & side & ~hang; up = (1 - ramp(Z, bottom, top[2] + .16)) * (1 - ramp(far, thick, thick * 2.3)) * ramp(X * k, .0, .09)
            amount = np.where(free, np.where(Z < bottom, np.where(Z < J[leg[1]][2] + (.10 if leg is FRONT else -.25), 1, 1 - ramp(far, .15, .24)), up), 0) * (1 - tail); under = half & side & hang; amount = np.where(under, skirt * (1 - ramp(Z, bottom - .2, top[2])) * (1 - ramp(far, .10, .34)), amount); legs += amount
            keys = [(f'{q}_{s}', past(J[q], (.5 * (J[leg[i + 2]][1] - J[leg[i]][1]) if i + 2 < len(leg) else 0, -.5 * (J[leg[i]][2] - J[leg[i + 2]][2]) if i + 2 < len(leg) else -1)), -.07 if i + 2 < len(leg) else -.045, .07 if i + 2 < len(leg) else .03) for i, q in enumerate(leg[1:])]
            if under.any(): keep = np.where(under, amount, 0); W[f'{leg[0]}_{s}'] += keep; amount = amount - keep
            chain(amount, f'{leg[0]}_{s}', keys)
    J = middle; nk, hd = J['neck_01'], J['head']; way = (hd[1] - nk[1], hd[2] - nk[2]); s1, s2 = J['spine_01'][1], J['spine_02'][1]
    chain(np.clip(1 - legs - tail, 0, 1), 'pelvis', [('spine_01', -Y, -s1 - .17, -s1 + .17), ('spine_02', -Y, -s2 - .16, -s2 + .16), ('neck_01', past(nk, way), -.16, .20), ('head', past(hd, (-.8, .35)), -.10, .06)])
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
