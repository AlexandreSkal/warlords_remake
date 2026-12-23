"""Contact measurements between the dwarf's body and its gear (T137).

Used by build_assembly.py (to place the sockets) and verify.py (to check the
hold). All distances are metres in world space, for the current frame.
"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

FINGERS = ('index', 'middle', 'ring', 'pinky')
PALM = ('hand_r', 'index_metacarpal_r', 'middle_metacarpal_r', 'ring_metacarpal_r', 'pinky_metacarpal_r')
HAND_R = PALM + tuple(f'{f}_0{i}_r' for f in FINGERS + ('thumb',) for i in (1, 2, 3))
ARM_R = HAND_R + ('lowerarm_r', 'lowerarm_twist_01_r', 'lowerarm_twist_02_r')
FOREARM_L = ('lowerarm_l', 'lowerarm_twist_01_l', 'lowerarm_twist_02_l')
ARM_L = FOREARM_L + tuple(b[:-1] + 'l' for b in HAND_R)
GRIP_HALF = 0.03    # the haft slice the hand closes on, either side of the pivot


def dominant(body):
    """Vertex index -> name of its heaviest vertex group."""
    names = {g.index: g.name for g in body.vertex_groups}
    return [names[max(v.groups, key=lambda g: g.weight).group] if v.groups else '' for v in body.data.vertices]


def stray_hand_verts(rig, body, side, past=0.02):
    """Vertices inside the hand that still follow the forearm (rest pose).

    Tripo's hand has a hidden inner cap weighted to lowerarm: it stays behind
    when the wrist bends and pokes out through the back of the hand."""
    groups = dominant(body)
    wrist = rig.matrix_world @ rig.data.bones[f'hand_{side}'].head_local
    knuckle = rig.matrix_world @ rig.data.bones[f'middle_01_{side}'].head_local
    along = (knuckle - wrist).normalized()
    out = []
    for v, g in zip(body.data.vertices, groups):
        d = body.matrix_world @ v.co - wrist
        if g.startswith('lowerarm') and d.length < 0.13 and d.dot(along) > past:
            out.append(v.index)
    return out


def posed(obj):
    """World-space vertices and polygons of an object as posed now."""
    ev = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = ev.to_mesh()
    verts = [ev.matrix_world @ v.co for v in mesh.vertices]
    polys = [tuple(p.vertices) for p in mesh.polygons]
    ev.to_mesh_clear()
    return verts, polys


def haft_radius(axe):
    """Mean radius of the haft where the hand holds it."""
    r = [Vector((v.co.x, v.co.y)).length for v in axe.data.vertices if abs(v.co.z) < GRIP_HALF]
    return sum(r) / len(r)


def axis_of(axe):
    m = axe.matrix_world
    return m.translation.copy(), (m.to_3x3() @ Vector((0, 0, 1))).normalized()


def radial(p, origin, axis):
    """Vector from the haft axis to p, at right angles to the axis."""
    d = p - origin
    return d - axis * d.dot(axis)


def depth_inside(points, verts, polys):
    """Deepest of points inside the closed mesh (0 when all are outside)."""
    tree = BVHTree.FromPolygons(verts, polys)
    worst, where = 0.0, None
    for p in points:
        loc, normal, _i, dist = tree.find_nearest(p, 0.12)
        if loc is None or (p - loc).dot(normal) >= 0 or dist <= worst:
            continue
        # The nearest face can lie: confirm with the parity of two rays.
        inside = True
        for d in (Vector((0.31, 0.17, 0.93)), Vector((-0.42, 0.87, 0.26))):
            d.normalize()
            hits, start = 0, p
            while hits < 40:
                hit = tree.ray_cast(start, d)
                if hit[0] is None:
                    break
                hits += 1
                start = hit[0] + d * 1e-5
            inside &= hits % 2 == 1
        if inside:
            worst, where = dist, p.copy()
    return worst, where


def gear_in_body(gear_points, verts, polys, groups, ignore):
    """Depth of gear points inside the body, away from the limb that holds it."""
    depth, where = 0.0, None
    skip = set(ignore)
    held = BVHTree.FromPolygons(verts, [p for p in polys if groups[p[0]] in skip])
    free = [p for p in gear_points if (held.find_nearest(p, 0.02)[0] is None)]
    depth, where = depth_inside(free, verts, polys)
    return depth, where
