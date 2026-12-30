"""An apron, or another strip that hangs from the belt before both legs, with bones of its own (T680).

unit.py: hang = dict(mask=lambda x, y, z: ..., joints=[(0, y, z), ...], half=width / 2), the last joint is its hem. The bones are `apron_1`, `apron_2`, ... from the
belt down, the first under the pelvis. rig.py makes and weights them, make_clips.py turns them: straight down, but never through the legs behind or into the
ground, and verify.py measures that no leg comes through.
"""
import math
import bpy
import numpy as np
from mathutils import Matrix, Vector

names = lambda U: [f'apron_{i + 1}' for i in range(len(U['hang']['joints']) - 1)] if 'hang' in U else []
parents = lambda U: {n: 'pelvis' if i == 0 else f'apron_{i}' for i, n in enumerate(names(U))}


def strip(U, o, co, skin):
    """The points of the loose pieces that lie whole in the mask."""
    k = skin & U['hang']['mask'](*co.T); same = {}
    for v in map(tuple, co.round(5)): same.setdefault(v, len(same))                  # a seam of the picture does not part a piece
    first = np.array([same[v] for v in map(tuple, co.round(5))]); E = first[np.array([e.vertices[:] for e in o.data.edges])]; part = np.arange(len(same))
    while True:
        was = part.copy(); np.minimum.at(part, E[:, 0], part[E[:, 1]]); np.minimum.at(part, E[:, 1], part[E[:, 0]])
        if (was == part).all(): break
    part = part[first]; k &= ~np.isin(part, part[~k]); assert k.any(), 'no loose piece in the mask of the strip'; return k


def weigh(U, o, co, k):
    """Vertex groups of the strip, whose points are k. A row on a joint goes half with each side."""
    z = co[:, 2]; edge = [j[2] for j in U['hang']['joints']]
    for i, n in enumerate(names(U)):
        g = o.vertex_groups.new(name=n); lo, hi = -9 if i == len(edge) - 2 else edge[i + 1], 9 if i == 0 else edge[i]
        for v in np.flatnonzero(k & (z >= lo - .004) & (z <= hi + .004)): g.add([int(v)], .5 if min(abs(z[v] - lo), abs(z[v] - hi)) <= .004 else 1., 'REPLACE')


def bones(U, rig):
    """In edit mode: each bone runs down to the next joint, +Z ahead."""
    J = [Vector(j) for j in U['hang']['joints']]; e = rig.data.edit_bones
    for n, a, b in zip(names(U), J, J[1:]): x = e.new(n); x.head, x.tail = a, b; x.align_roll(Vector((0, -1, 0))); x.parent = e[parents(U)[n]]; x.use_connect = False


def _legs(U, mesh, of=('thigh', 'calf', 'foot', 'ball', 'pelvis')):
    who = {g.index for g in mesh.vertex_groups if g.name.startswith(of)}; own = {g.index for g in mesh.vertex_groups if g.name.startswith('apron')}
    return np.array([sum(g.weight for g in v.groups if g.group in who) > .5 and not any(g.group in own for g in v.groups) for v in mesh.data.vertices])


def swing(U, rig, mesh, last, loop, body, clear=.014, first=None):
    """Keys the strip for the frames 1 to last of the action that is on: angles ahead of the line of the belly, seen from the hip."""
    J = [Vector(j) for j in U['hang']['joints']]; N = names(U); long = [(b - a).length for a, b in zip(J, J[1:])]; legs = _legs(U, mesh); half = U['hang']['half']; bone = rig.data.bones; sc = bpy.context.scene
    H = bone['pelvis'].head_local; R0 = bone['pelvis'].matrix_local.to_3x3(); frames = []; want = np.zeros((last, len(N))); need = np.zeros((last, len(N)))
    for f in range(1, last + 1):
        sc.frame_set(f); m = rig.pose.bones['pelvis'].matrix; R = m.to_3x3() @ R0.inverted(); hip = m.translation + R @ (J[0] - H); frames.append((np.array(R), np.array(hip))); co = body()[legs]; p = (co - frames[-1][1]) @ frames[-1][0]
        # seen from the hip: x to his left, y back, z up; an angle of 0 is down, 90 is ahead
        p = p[abs(p[:, 0]) < half + .02]; q = np.c_[-p[:, 2], -p[:, 1]]; g = np.array(R).T @ (0, 0, -1); fall = math.atan2(-g[1], -g[2]) if math.hypot(g[1], g[2]) > .2 else 0.; at = np.zeros(2); back = 0.
        for i, L in enumerate(long):
            d = q - at; r = np.hypot(*d.T); k = (r > .07) & (r < L + .03); a = np.arctan2(d[k, 1], d[k, 0]) + np.arcsin(np.clip(clear / r[k], 0, 1)); a = a[abs(a) < 2.2]; least = max(a.max() if len(a) else -.5, -.5 if i == 0 else back - 1.9)
            t = max(min(fall, 1.7), least); z = lambda t: frames[-1][1][2] + (np.array(R) @ (0, -(at[1] + L * math.sin(t)), -(at[0] + L * math.cos(t))))[2]
            while z(t) < .03 and t > least: t -= .02
            want[f - 1, i], need[f - 1, i] = t, least; back = t; at = at + L * np.array((math.cos(t), math.sin(t)))
    n = last - 1 if loop else last; idx = (lambda i: i % n) if loop else (lambda i: min(max(i, 0), n - 1)); w = np.array([1, 4, 6, 4, 1]) / 16
    top = np.array([np.max([want[idx(i + j)] for j in (-1, 0, 1)], 0) for i in range(n)]); soft = np.array([sum(w[j + 2] * top[idx(i + j)] for j in range(-2, 3)) for i in range(n)])
    if not loop and first is not None: s = np.array([max(1 - i / 4, 0) for i in range(n)])[:, None]; soft = soft * (1 - s) + first * s        # begins as he stands
    if not loop and first is not None and np.abs(want[-1] - want[0]).max() < .35: s = np.array([max(1 - (n - 1 - i) / 4, 0) for i in range(n)])[:, None]; soft = soft * (1 - s) + first * s
    A = np.array([soft[idx(f)] for f in range(last)])
    for f in range(last):                                                                # the ground is hard: never into it, not even by the smoothing
        R, hip = frames[f]; at = np.zeros(2)
        for i, L in enumerate(long):
            while (hip + R @ (0, -(at[1] + L * math.sin(A[f, i])), -(at[0] + L * math.cos(A[f, i]))))[2] < .02 and A[f, i] > need[f, i]: A[f, i] -= .004
            at = at + L * np.array((math.cos(A[f, i]), math.sin(A[f, i])))
    if not loop:                                                                         # and it begins to fold in time, not all at once
        for f in range(last - 1, 0, -1): A[f - 1] = np.maximum(np.minimum(A[f - 1], A[f] + .20), np.minimum(need[f - 1], A[f - 1]))
        for f in range(last - 2, -1, -1):                                                # when he lies still, so does it
            if np.abs(want[f] - want[-1]).max() > .01: break
            A[f] = A[-1]
    for f in range(1, last + 1):
        t = A[f - 1]; before = 0.
        for i, b in enumerate(N):
            own = bone[b].matrix_local.to_3x3(); p = rig.pose.bones[b]; p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = (own.inverted() @ Matrix.Rotation(-(t[i] - before), 3, 'X') @ own).to_quaternion(); p.keyframe_insert('rotation_quaternion', frame=f); before = t[i]
    print('  apron', np.degrees(A.min(0)).round(), 'to', np.degrees(A.max(0)).round(), 'degrees'); return A[0]


def through(U, mesh, co, faces):
    """How far a leg comes out before the strip, in metres, in this frame. faces: triangles of the strip that look ahead in the rest pose. The buckle, which is of
    the pelvis, stands ahead of the strip as it should and does not count."""
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons([Vector(c) for c in co], faces); far = 0.
    for i in np.flatnonzero(_legs(U, mesh, ('thigh', 'calf', 'foot', 'ball'))):
        h, n, _, d = t.find_nearest(Vector(co[i]), .12)
        if h is not None and abs((Vector(co[i]) - h).normalized().dot(n)) > .9: far = max(far, (Vector(co[i]) - h).dot(n))
    return far
