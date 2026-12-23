"""Check the Dwarf Infantry assembly: rig, sockets, gear tiers and actions.

blender -b dwarf-infantry.blend --python-exit-code 1 -P verify.py

Exits non-zero when any check fails. Socket and tier data come from
gear-tiers.json; conventions are in art/pipeline/README.md (section 4).
"""
import hashlib
import itertools
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import apply_tier  # noqa: E402

RIG = 'DwarfRig'
BODY = 'DwarfBody'
ACTIONS = ('Walk', 'Attack', 'Idle')
BODY_HEIGHT = 1.35          # metres, without helmet (README: provisional)
HEIGHT_TOL = 0.02
FOLLOW_TOL = 0.001          # gear-to-bone drift allowed during actions (m)
FLOOR_TOL = 0.02
BODY_MAX_TRIS = 20000
GEAR_MAX_TRIS = 4000

failures = []


def check(ok, msg):
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok:
        failures.append(msg)
    return ok


def tris(obj):
    deps = bpy.context.evaluated_depsgraph_get()
    mesh = obj.evaluated_get(deps).to_mesh()
    mesh.calc_loop_triangles()
    n = len(mesh.loop_triangles)
    obj.evaluated_get(deps).to_mesh_clear()
    return n


def world_min_z(obj):
    deps = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(deps)
    mesh = ev.to_mesh()
    z = min((ev.matrix_world @ v.co).z for v in mesh.vertices)
    ev.to_mesh_clear()
    return z


def is_identity(m, tol=1e-5):
    return all(abs(m[i][j] - (1.0 if i == j else 0.0)) < tol for i in range(4) for j in range(4))


def snapshot(rig, tiers):
    """Hash of everything a tier swap must not change."""
    h = hashlib.sha256()
    for b in rig.data.bones:
        h.update(b.name.encode() + repr([round(x, 6) for row in b.matrix_local for x in row]).encode())
    for name in ACTIONS:
        act = bpy.data.actions.get(name)
        if act is None:
            continue
        for layer in getattr(act, 'layers', []):
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        h.update(fc.data_path.encode() + bytes([fc.array_index]))
                        h.update(repr([tuple(round(c, 6) for c in k.co) for k in fc.keyframe_points]).encode())
    for sock in tiers['sockets']:
        o = bpy.data.objects.get('socket_' + sock)
        if o:
            h.update(repr([round(x, 6) for row in o.matrix_local for x in row]).encode())
            h.update((o.parent_bone or '').encode())
    for gid in apply_tier.all_gear_ids(tiers):
        o = bpy.data.objects.get(gid)
        if o:
            h.update(repr([round(x, 6) for row in o.matrix_local for x in row]).encode())
            h.update((o.parent.name if o.parent else '').encode())
    return h.hexdigest()


def visible_gear(tiers, socket):
    out = []
    for gid in apply_tier.all_gear_ids(tiers):
        o = bpy.data.objects.get(gid)
        if o and o.parent and o.parent.name == 'socket_' + socket and not o.hide_render and not o.hide_get():
            out.append(gid)
    return sorted(out)


def set_action(rig, name):
    act = bpy.data.actions[name]
    rig.animation_data.action = act
    if hasattr(rig.animation_data, 'action_slot') and act.slots:
        rig.animation_data.action_slot = act.slots[0]
    return act


def main():
    tiers = apply_tier.load_tiers()
    scene = bpy.context.scene
    rig = bpy.data.objects.get(RIG)
    body = bpy.data.objects.get(BODY)
    if not check(rig is not None and rig.type == 'ARMATURE', f'armature {RIG} exists'):
        return
    if not check(body is not None and body.type == 'MESH', f'mesh {BODY} exists'):
        return
    check(any(m.type == 'ARMATURE' and m.object == rig for m in body.modifiers), 'body is skinned to the rig')
    check(tris(body) <= BODY_MAX_TRIS, f'body has at most {BODY_MAX_TRIS} triangles ({tris(body)})')

    # Rest pose: scale, facing, floor.
    if rig.animation_data:
        rig.animation_data.action = None
    for pb in rig.pose.bones:
        pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    height = body.dimensions.z * body.matrix_world.to_scale().z
    check(abs(height - BODY_HEIGHT) <= HEIGHT_TOL, f'body height {height:.3f} m is {BODY_HEIGHT} ± {HEIGHT_TOL}')
    check(is_identity(rig.matrix_world) and is_identity(body.matrix_world), 'rig and body transforms are applied')
    for side in 'lr':
        foot = rig.matrix_world @ rig.data.bones['foot_' + side].head_local
        ball = rig.matrix_world @ rig.data.bones['ball_' + side].head_local
        check(ball.y < foot.y - 0.02, f'toes of foot_{side} point to -Y (front)')
    check(abs(world_min_z(body)) <= FLOOR_TOL, f'rest pose stands on the floor ({world_min_z(body):.3f})')

    # Sockets.
    for sock, spec in tiers['sockets'].items():
        o = bpy.data.objects.get('socket_' + sock)
        if check(o is not None and o.type == 'EMPTY', f'socket_{sock} exists'):
            check(o.parent == rig and o.parent_type == 'BONE' and o.parent_bone == spec['bone'],
                  f'socket_{sock} is parented to bone {spec["bone"]}')

    # Gear objects.
    slot_of = {}
    for gid in apply_tier.all_gear_ids(tiers):
        for sock in tiers['sockets']:
            if gid in tiers.get('base', {}).values() and tiers['base'].get(sock) == gid:
                slot_of[gid] = sock
        for levels in tiers['tracks'].values():
            for slots in levels.values():
                for sock, g in slots.items():
                    if g == gid:
                        slot_of[gid] = sock
    for gid, sock in sorted(slot_of.items()):
        coll = bpy.data.collections.get(gid)
        o = bpy.data.objects.get(gid)
        check(coll is not None and o is not None and o.name in coll.objects, f'gear {gid} has its collection and object')
        if o is None:
            continue
        check(o.parent is not None and o.parent.name == 'socket_' + sock, f'gear {gid} is parented to socket_{sock}')
        check(is_identity(o.matrix_parent_inverse) and is_identity(o.matrix_basis),
              f'gear {gid} sits at its socket with an identity local transform')
        check(o.animation_data is None or o.animation_data.action is None, f'gear {gid} has no animation of its own')
        lo = Vector([min(c[i] for c in o.bound_box) for i in range(3)])
        hi = Vector([max(c[i] for c in o.bound_box) for i in range(3)])
        check(all(lo[i] - 0.01 <= 0 <= hi[i] + 0.01 for i in range(3)),
              f'gear {gid} pivot lies inside the piece')
        if o.type == 'MESH':
            n = tris(o)
            check(n <= GEAR_MAX_TRIS, f'gear {gid} has at most {GEAR_MAX_TRIS} triangles ({n})')

    # Tier combinations.
    before = snapshot(rig, tiers)
    tracks = sorted(tiers['tracks'])
    combos = list(itertools.product(*[sorted(tiers['tracks'][t], key=int) for t in tracks]))
    for combo in combos:
        levels = dict(zip(tracks, (int(c) for c in combo)))
        chosen = apply_tier.apply(levels, tiers)
        for sock, gid in chosen.items():
            vis = visible_gear(tiers, sock)
            check(vis == [gid], f'{levels}: socket {sock} shows only {gid} (shows {vis})')
    apply_tier.apply({t: 2 for t in tracks}, tiers)
    apply_tier.apply({t: 1 for t in tracks}, tiers)
    check(snapshot(rig, tiers) == before, 'tier swaps 1 -> 2 -> 1 leave rig, actions, sockets and gear transforms unchanged')

    # Actions: gear follows its bone, walk in place, floor contact.
    # Hidden objects are not re-evaluated, so show every piece while sampling.
    for gid in slot_of:
        o = bpy.data.objects.get(gid)
        if o:
            for c in o.users_collection:
                c.hide_viewport = False
            o.hide_set(False)
    if rig.animation_data is None:
        rig.animation_data_create()
    for name in ACTIONS:
        if not check(name in bpy.data.actions, f'action {name} exists'):
            continue
        act = set_action(rig, name)
        f0, f1 = (int(round(x)) for x in act.frame_range)
        check(f1 - f0 >= 8, f'{name} has frames {f0}-{f1}')
        frames = sorted(set(list(range(f0, f1 + 1, max(1, (f1 - f0) // 12))) + [f1]))
        rel0 = {}
        drift = {}
        pelvis = []
        lows = []
        for f in frames:
            scene.frame_set(f)
            for gid, sock in slot_of.items():
                o = bpy.data.objects.get(gid)
                if o is None:
                    continue
                bone = tiers['sockets'][sock]['bone']
                rel = (rig.matrix_world @ rig.pose.bones[bone].matrix).inverted() @ o.matrix_world
                if gid not in rel0:
                    rel0[gid] = rel
                drift[gid] = max(drift.get(gid, 0.0), (rel.translation - rel0[gid].translation).length)
            pelvis.append((rig.matrix_world @ rig.pose.bones['pelvis'].head).copy())
            lows.append(world_min_z(body))
        for gid, d in sorted(drift.items()):
            check(d <= FOLLOW_TOL, f'{name}: {gid} stays on its bone (drift {d * 1000:.2f} mm)')
        check(min(lows) >= -FLOOR_TOL and min(lows) <= FLOOR_TOL,
              f'{name}: lowest point touches the floor ({min(lows):.3f})')
        if name == 'Walk':
            xy = [Vector((p.x, p.y)) for p in pelvis]
            check((xy[-1] - xy[0]).length <= 0.02, f'Walk ends where it started ({(xy[-1] - xy[0]).length:.3f} m)')
            # Forward/back (Y) is travel; side-to-side (X) is the walk's sway.
            fwd = max(abs(p.y - xy[0].y) for p in xy)
            sway = max(p.x for p in xy) - min(p.x for p in xy)
            check(fwd <= 0.08, f'Walk stays in place (pelvis moves {fwd:.3f} m forward/back; sway {sway:.3f} m)')
            check(max(lows) <= 0.04, f'Walk keeps a foot on the floor in every sampled frame ({max(lows):.3f})')
    apply_tier.apply({t: 1 for t in tracks}, tiers)


if __name__ == '__main__':
    main()
    print(f'\n{len(failures)} failure(s)')
    if failures:
        sys.exit(1)
