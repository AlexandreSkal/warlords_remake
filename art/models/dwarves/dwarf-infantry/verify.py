"""Check the Dwarf Infantry assembly: rig, sockets, gear tiers and actions.

blender -b dwarf-infantry.blend --python-exit-code 1 -P verify.py

Exits non-zero when any check fails. Socket and tier data come from
gear-tiers.json; conventions are in art/pipeline/README.md (section 4).
"""
import hashlib
import itertools
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import apply_tier  # noqa: E402
import contact  # noqa: E402

RIG = 'DwarfRig'
BODY = 'DwarfBody'
VARIANTS = ('AttackDiagonal', 'AttackBackhand', 'AttackLeap', 'AttackShieldBash')
ACTIONS = ('Walk', 'Attack', 'AttackSlash', 'Idle') + VARIANTS
BODY_HEIGHT = 1.35          # metres, without helmet (README: provisional)
HEIGHT_TOL = 0.02
FOLLOW_TOL = 0.001          # gear-to-bone drift allowed during actions (m)
FLOOR_TOL = 0.02
BODY_MAX_TRIS = 20000
GEAR_MAX_TRIS = 4000
ATTACK_SECONDS = (1.0, 1.4)
AXE = 'axe_t1'
AXE_HEAD_Z = 0.45           # axe head along the axe's local +Z (haft)
# Bones compared with Idle frame 1 at the start and end of Attack.
LOOP_BONES = ('pelvis', 'spine_03', 'spine_05', 'head', 'upperarm_l', 'lowerarm_l', 'hand_l',
              'upperarm_r', 'lowerarm_r', 'hand_r', 'thigh_l', 'calf_l', 'foot_l',
              'thigh_r', 'calf_r', 'foot_r')

# Hold (T137): the haft lies in the closed hand, the shield on the forearm.
PALM_DEPTH = 0.004          # haft may press this far into the palm mesh
PALM_GAP = 0.004            # and must come at least this close to it
FINGER_DEPTH = 0.006        # low-poly fingers around a round haft
FINGER_REACH = 0.022        # fingertip centre to haft surface
FINGER_WRAP = 120           # degrees around the haft from the palm to a fingertip
THUMB_WRAP = 90             # degrees from the palm to the thumb tip
SHIELD_ALONG = (0.70, 1.05)  # shield centre between elbow (0) and wrist (1)
SHIELD_GAP = (-0.012, 0.012)  # forearm surface to the back of the shield
BODY_DEPTH = 0.010          # gear inside the body, away from the holding arm
HOLD_ACTIONS = ('Idle', 'Walk', 'Attack') + VARIANTS   # AttackSlash is kept only for reference

# Attack variants (T141): they stand in for Attack, and move like a real blow.
REACH = 0.50                # the striking part is this far in front at the hit (m)
BLADE_LEADS = 0.6           # cosine between the blade edge and the axe's path before the hit
WRIST_BEND = 65             # degrees between forearm and hand
FOOT_SLIDE = 0.004          # metres a foot may move per frame while on the floor
FOOT_DOWN = 0.006           # a ball lower than this above its Idle height is on the floor
JOINT_TURN = (32, 75)       # degrees a joint may turn per frame: outside the strike, in it
DIFFERENT = 0.15            # mean distance between the axe or shield paths of two attacks (m)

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


def pose_of(rig, scene, action, frame):
    set_action(rig, action)
    scene.frame_set(frame)
    return {b: (rig.matrix_world @ rig.pose.bones[b].matrix).copy() for b in LOOP_BONES}


def check_attack(rig, scene):
    """One-handed attack: timing, arc, shield arm, planted feet, loop to Idle."""
    path = os.path.join(HERE, 'clips.json')
    if not check(os.path.exists(path), 'clips.json exists'):
        return
    clips = json.load(open(path))
    spec = clips.get('Attack', {})
    act = bpy.data.actions.get('Attack')
    if not check(act is not None and 'frames' in spec and 'hit' in spec.get('events', {}),
                 'clips.json gives Attack frames and a hit event'):
        return
    f0, f1 = spec['frames']
    fps = spec.get('fps', 24)
    hit = spec['events']['hit']
    a0, a1 = (int(round(x)) for x in act.frame_range)
    check((a0, a1) == (f0, f1), f'Attack action frames {a0}-{a1} match clips.json {f0}-{f1}')
    secs = (f1 - f0 + 1) / fps
    check(ATTACK_SECONDS[0] <= secs <= ATTACK_SECONDS[1],
          f'Attack lasts {secs:.2f} s ({ATTACK_SECONDS[0]}-{ATTACK_SECONDS[1]})')
    check(f0 < hit < f1, f'hit frame {hit} lies inside {f0}-{f1}')
    axe = bpy.data.objects.get(AXE)
    if not check(axe is not None, f'gear {AXE} exists for the arc checks'):
        return
    set_action(rig, 'Attack')
    heads, hand_l, balls, head_bone = [], [], {'ball_l': [], 'ball_r': []}, []
    chest_y = []
    for f in range(f0, f1 + 1):
        scene.frame_set(f)
        heads.append((axe.matrix_world @ Vector((0, 0, AXE_HEAD_Z))).copy())
        hand_l.append((rig.matrix_world @ rig.pose.bones['hand_l'].head).copy())
        chest_y.append((rig.matrix_world @ rig.pose.bones['spine_05'].head).y)
        head_bone.append((rig.matrix_world @ rig.pose.bones['head'].head).z)
        for b in balls:
            balls[b].append((rig.matrix_world @ rig.pose.bones[b].head).copy())
    i_hit = hit - f0
    top = max(range(len(heads)), key=lambda i: heads[i].z)
    check(top < i_hit, f'axe head is highest before the hit (frame {f0 + top}, hit {hit})')
    check(heads[top].z > head_bone[top], f'axe head rises above the head at the top of the wind-up '
          f'({heads[top].z:.2f} m vs {head_bone[top]:.2f} m)')
    speed = [(heads[i + 1] - heads[i]).length for i in range(len(heads) - 1)]
    fast = max(range(len(speed)), key=lambda i: speed[i])
    check(abs(fast - i_hit) <= 2, f'axe head moves fastest near the hit (frame {f0 + fast}->{f0 + fast + 1}, hit {hit})')
    check(all(h.y < c for h, c in zip(hand_l, chest_y)), 'shield hand stays in front of the chest')
    move = max((h - hand_l[0]).length for h in hand_l)
    check(move < 0.15, f'shield hand moves less than 15 cm ({move * 100:.1f} cm)')
    for b, pts in balls.items():
        m = max((p - pts[0]).length for p in pts)
        check(m < 0.02, f'{b} stays planted ({m * 100:.1f} cm)')
    idle = pose_of(rig, scene, 'Idle', int(round(bpy.data.actions['Idle'].frame_range[0])))
    for label, f in (('first', f0), ('last', f1)):
        pose = pose_of(rig, scene, 'Attack', f)
        ang = max(math.degrees(pose[b].to_quaternion().rotation_difference(idle[b].to_quaternion()).angle)
                  for b in LOOP_BONES)
        dist = max((pose[b].translation - idle[b].translation).length for b in LOOP_BONES)
        check(ang <= 3 and dist <= 0.01,
              f'Attack {label} frame matches Idle frame 1 ({ang:.1f} deg, {dist * 100:.1f} cm)')


def check_variants(rig, scene):
    """Every clip of the melee set can replace Attack, and each moves its own way."""
    clips = json.load(open(os.path.join(HERE, 'clips.json')))
    melee = clips.get('sets', {}).get('melee', [])
    names = [e['clip'] for e in melee]
    check(sorted(names) == sorted(('Attack',) + VARIANTS), f'clips.json melee set lists every attack ({names})')
    check(all(e.get('weight', 0) > 0 for e in melee), 'every melee clip has a weight')
    names = [n for n in names if n in bpy.data.actions]
    ref = clips['Attack']
    axe, shield = bpy.data.objects[AXE], bpy.data.objects['shield_t1']
    f0, f1 = ref['frames']
    hit = ref['events']['hit']
    idle = pose_of(rig, scene, 'Idle', int(round(bpy.data.actions['Idle'].frame_range[0])))
    ball0 = {b: (rig.matrix_world @ rig.pose.bones[b].head).copy() for b in ('ball_l', 'ball_r')}
    paths = {}
    for name in names:
        spec = clips[name]
        act = bpy.data.actions[name]
        check(tuple(int(round(x)) for x in act.frame_range) == (f0, f1) and spec['frames'] == [f0, f1]
              and spec['events']['hit'] == hit and spec['fps'] == ref['fps'],
              f'{name}: same frames and hit as Attack ({f0}-{f1}, hit {hit})')
        set_action(rig, name)
        head, boss, edge, bend, balls = [], [], [], [], {'ball_l': [], 'ball_r': []}
        joints = []
        for f in range(f0, f1 + 1):
            scene.frame_set(f)
            m = axe.matrix_world
            head.append(m @ Vector((0.06, 0, AXE_HEAD_Z)))
            edge.append((m.to_3x3() @ Vector((1, 0, 0))).normalized())
            boss.append(shield.matrix_world.translation.copy())
            pb = rig.pose.bones
            joints.append({b: pb[b].matrix_basis.to_quaternion() for b in LOOP_BONES})
            fore = pb['hand_r'].head - pb['lowerarm_r'].head
            hand = (pb['index_01_r'].head + pb['pinky_01_r'].head) / 2 - pb['hand_r'].head
            bend.append(math.degrees(fore.angle(hand)))
            for b in balls:
                balls[b].append((rig.matrix_world @ pb[b].head).copy())
        paths[name] = head + boss
        i = hit - f0
        strike = boss if spec.get('striker') == 'shield' else head
        speed = [(strike[k + 1] - strike[k]).length for k in range(len(strike) - 1)]
        fast = max(range(len(speed)), key=lambda k: speed[k])
        check(abs(fast - i) <= 2, f'{name}: strikes fastest near the hit (frame {f0 + fast}->{f0 + fast + 1}, hit {hit})')
        reach = REACH - 0.15 if strike is boss else REACH
        check(-strike[i].y >= reach, f'{name}: reaches {-strike[i].y:.2f} m in front at the hit (at least {reach:.2f})')
        if strike is head:
            lead = edge[i].dot((head[i] - head[i - 1]).normalized())
            check(lead >= BLADE_LEADS, f'{name}: the blade leads the cut at the hit ({lead:.2f})')
        worst = max(range(len(bend)), key=lambda k: bend[k])
        check(bend[worst] <= WRIST_BEND, f'{name}: wrist bends at most {WRIST_BEND} deg ({bend[worst]:.0f} at frame {f0 + worst})')
        turns = {False: (0, '', 0), True: (0, '', 0)}
        for k in range(len(joints) - 1):
            strike_now = i - 3 <= k <= i + 1
            for b in LOOP_BONES:
                a = math.degrees(joints[k][b].rotation_difference(joints[k + 1][b]).angle)
                turns[strike_now] = max(turns[strike_now], (min(a, 360 - a), b, f0 + k))
        for strike_now, limit in zip((False, True), JOINT_TURN):
            a, b, f = turns[strike_now]
            check(a <= limit, f'{name}: no joint jumps {"in" if strike_now else "outside"} the strike '
                  f'({b} turns {a:.0f} deg at frame {f}, limit {limit})')
        slide = 0.0
        for b, pts in balls.items():
            for k in range(len(pts) - 1):
                if max(pts[k].z, pts[k + 1].z) - ball0[b].z < FOOT_DOWN:
                    slide = max(slide, (pts[k + 1] - pts[k]).to_2d().length)
        check(slide <= FOOT_SLIDE, f'{name}: feet on the floor do not slide ({slide * 1000:.1f} mm per frame)')
        low = min(p.z - ball0[b].z for b, pts in balls.items() for p in pts)
        check(low >= -0.01, f'{name}: feet stay above the floor ({low * 1000:.0f} mm)')
        for label, f in (('first', f0), ('last', f1)):
            pose = pose_of(rig, scene, name, f)
            ang = max(math.degrees(pose[b].to_quaternion().rotation_difference(idle[b].to_quaternion()).angle) for b in LOOP_BONES)
            dist = max((pose[b].translation - idle[b].translation).length for b in LOOP_BONES)
            check(ang <= 1 and dist <= 0.005, f'{name}: {label} frame is Idle frame 1 ({ang:.1f} deg, {dist * 1000:.1f} mm)')
    for a, b in itertools.combinations(paths, 2):
        d = sum((p - q).length for p, q in zip(paths[a], paths[b])) / len(paths[a])
        check(d >= DIFFERENT, f'{a} and {b} move differently (gear paths {d * 100:.0f} cm apart)')


def finger_pose(rig):
    inv = rig.pose.bones['hand_r'].matrix.inverted()
    return {b: inv @ rig.pose.bones[b].matrix for b in contact.HAND_R if b != 'hand_r'}


def check_hold(rig, body, scene, weapons, shield):
    """The axe is held in the hand, the shield on the forearm, nothing cuts the body."""
    groups = contact.dominant(body)
    set_action(rig, 'Idle')
    scene.frame_set(int(round(bpy.data.actions['Idle'].frame_range[0])))
    verts, _ = contact.posed(body)
    palm = [v for v, g in zip(verts, groups) if g in contact.PALM]
    for gid in weapons:
        axe = bpy.data.objects[gid]
        origin, axis = contact.axis_of(axe)
        r = contact.haft_radius(axe)
        near = [contact.radial(p, origin, axis) for p in palm if abs((p - origin).dot(axis)) < 0.05]
        gap = min(v.length for v in near) - r
        check(-PALM_DEPTH <= gap <= PALM_GAP, f'{gid}: haft lies against the palm, not through it ({gap * 1000:.1f} mm)')
        to_palm = sum(near, Vector()) / len(near)
        for finger in contact.FINGERS:
            tip_v = [contact.radial(v, origin, axis) for v, g in zip(verts, groups) if g == f'{finger}_03_r']
            allv = [contact.radial(v, origin, axis) for v, g in zip(verts, groups) if g.startswith(finger + '_0')]
            tip = sum(tip_v, Vector()) / len(tip_v)
            wrap = math.degrees(tip.angle(to_palm))
            deep = r - min(v.length for v in allv)
            check(wrap >= FINGER_WRAP and tip.length - r <= FINGER_REACH and deep <= FINGER_DEPTH,
                  f'{gid}: {finger} finger closes around the haft ({wrap:.0f} deg, tip {1000 * (tip.length - r):.0f} mm '
                  f'from it, {deep * 1000:.1f} mm deep)')
        tip = [contact.radial(v, origin, axis) for v, g in zip(verts, groups) if g == 'thumb_03_r']
        near_tip = min(v.length for v in tip) - r
        side = math.degrees((sum(tip, Vector()) / len(tip)).angle(to_palm))
        check(-FINGER_DEPTH <= near_tip <= PALM_GAP and side >= THUMB_WRAP,
              f'{gid}: thumb closes over the haft ({side:.0f} deg from the palm, {near_tip * 1000:.1f} mm from it)')
    rest = finger_pose(rig)
    for side in 'rl':
        n = len(contact.stray_hand_verts(rig, body, side))
        check(n == 0, f'hand_{side}: nothing inside the hand follows the forearm ({n} vertices)')

    elbow = rig.pose.bones['lowerarm_l'].head
    wrist = rig.pose.bones['hand_l'].head
    m = shield.matrix_world
    along = (m.translation - elbow).dot(wrist - elbow) / (wrist - elbow).length_squared
    check(SHIELD_ALONG[0] <= along <= SHIELD_ALONG[1], f'shield centre sits near the wrist ({along:.2f} of elbow to wrist)')
    back = (m.to_3x3() @ Vector((0, 1, 0))).normalized()
    fore = [v for v, g in zip(verts, groups) if g in contact.FOREARM_L]
    gap = min((v - m.translation).dot(back) for v in fore)
    check(SHIELD_GAP[0] <= gap <= SHIELD_GAP[1], f'shield back rests on the forearm ({gap * 1000:.0f} mm)')

    act = set_action(rig, 'AttackSlash')
    f0, f1 = (int(round(x)) for x in act.frame_range)
    slip = 0.0
    for f in range(f0, f1 + 1, 10):
        scene.frame_set(f)
        now = finger_pose(rig)
        slip = max(slip, max((now[b].translation - rest[b].translation).length for b in rest))
    check(slip <= 0.002, f'AttackSlash: the right hand keeps its grip (finger joints move {slip * 1000:.1f} mm)')
    for name in HOLD_ACTIONS:
        if name not in bpy.data.actions:
            continue    # reported above
        act = set_action(rig, name)
        f0, f1 = (int(round(x)) for x in act.frame_range)
        worst = {}
        slip = 0.0
        for f in sorted(set(range(f0, f1 + 1, max(1, (f1 - f0) // 28))) | {f1}):
            scene.frame_set(f)
            now = finger_pose(rig)
            slip = max(slip, max((now[b].translation - rest[b].translation).length for b in rest))
            verts, polys = contact.posed(body)
            sv, sp = contact.posed(shield)
            for gid in weapons:
                av, _ap = contact.posed(bpy.data.objects[gid])
                worst.setdefault((gid, 'body'), []).append((contact.gear_in_body(av, verts, polys, groups, contact.ARM_R)[0], f))
                worst.setdefault((gid, 'shield'), []).append((contact.depth_inside(av, sv, sp)[0], f))
            worst.setdefault((shield.name, 'body'), []).append((contact.gear_in_body(sv, verts, polys, groups, contact.ARM_L)[0], f))
        check(slip <= 0.002, f'{name}: the right hand keeps its grip (finger joints move {slip * 1000:.1f} mm)')
        for (gid, other), values in worst.items():
            d, f = max(values)
            check(d <= BODY_DEPTH, f'{name}: {gid} does not cut the {other} ({d * 1000:.0f} mm at frame {f})')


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
    check_attack(rig, scene)
    check_variants(rig, scene)
    weapons = sorted(g for g, sock in slot_of.items() if sock == 'hand_r_weapon')
    check_hold(rig, body, scene, weapons, bpy.data.objects['shield_t1'])
    apply_tier.apply({t: 1 for t in tracks}, tiers)


if __name__ == '__main__':
    main()
    print(f'\n{len(failures)} failure(s)')
    if failures:
        sys.exit(1)
