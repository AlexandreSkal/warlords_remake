"""Check the Dwarf Infantry FBX files written by export_dwarf_infantry.py.

blender -b --factory-startup --python-exit-code 1 -P check_dwarf_export.py -- <dir>

Re-imports each file in a scene measured in centimetres (as Unreal reads
it) and checks size, bone scale, actions and gear skinning. Exit code 1
when a check fails.
"""
import json
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
MODEL = os.path.join(REPO, 'art', 'models', 'dwarves', 'dwarf-infantry')
OUT = sys.argv[sys.argv.index('--') + 1]
HEIGHT_CM = 135.0
ACTIONS = {'Idle': None, 'Walk': None, 'Attack': None}
failures = []


def check(ok, msg):
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok:
        failures.append(msg)
    return ok


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.scale_length = 0.01


def load(name):
    fresh()
    path = os.path.join(OUT, name)
    if not check(os.path.exists(path), f'{name} exists'):
        return None, []
    bpy.ops.import_scene.fbx(filepath=path)
    rig = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    return rig, meshes


def world_z(meshes):
    zs = [(o.matrix_world @ v.co).z for o in meshes for v in o.data.vertices]
    return min(zs), max(zs)


def bone_scale_ok(rig):
    s = rig.matrix_world.to_scale()
    return all(abs(c - 1) < 1e-3 for c in s)


def clips():
    with open(os.path.join(MODEL, 'clips.json')) as f:
        return json.load(f)


def tiers():
    with open(os.path.join(MODEL, 'gear-tiers.json')) as f:
        return json.load(f)


def gear_bones(t):
    out = {}
    for sock, gid in t.get('base', {}).items():
        out[gid] = t['sockets'][sock]['bone']
    for levels in t['tracks'].values():
        for slots in levels.values():
            for sock, gid in slots.items():
                out[gid] = t['sockets'][sock]['bone']
    return out


def set_action(rig, act, frame):
    rig.animation_data.action = act
    if act.slots:
        rig.animation_data.action_slot = act.slots[0]
    bpy.context.scene.frame_set(frame)


def source_poses(spec):
    """hand_r and pelvis in centimetres at sample frames of the source blend."""
    bpy.ops.wm.open_mainfile(filepath=os.path.join(MODEL, 'dwarf-infantry.blend'))
    rig = bpy.data.objects['DwarfRig']
    samples = {'Attack': spec['Attack']['events']['hit'], 'Walk': 20, 'Idle': 100}
    out = {}
    for name, f in samples.items():
        set_action(rig, bpy.data.actions[name], f)
        out[name] = (f, {b: (rig.matrix_world @ rig.pose.bones[b].head) * 100 for b in ('hand_r', 'pelvis')})
    return out


def main():
    source = source_poses(clips())
    rig, meshes = load('SK_DwarfInfantry.fbx')
    if rig is None:
        return
    check(len(meshes) == 1, f'body file has one mesh ({[m.name for m in meshes]})')
    check(bone_scale_ok(rig), f'armature has scale 1 ({tuple(round(c, 4) for c in rig.matrix_world.to_scale())})')
    lo, hi = world_z(meshes)
    check(abs((hi - lo) - HEIGHT_CM) <= 2.0, f'body is {HEIGHT_CM} cm tall ({hi - lo:.1f})')
    check(abs(lo) <= 2.0, f'feet at 0 ({lo:.1f} cm)')
    foot = rig.matrix_world @ rig.data.bones['foot_l'].head_local
    ball = rig.matrix_world @ rig.data.bones['ball_l'].head_local
    check(ball.y < foot.y, 'toes point to -Y as in the source blend')
    names = {a.name.split('|')[-1]: a for a in bpy.data.actions}
    spec = clips()
    for name in ACTIONS:
        act = names.get(name)
        if not check(act is not None, f'action {name} exported ({sorted(names)})'):
            continue
        f0, f1 = (int(round(x)) for x in act.frame_range)
        if name in spec:
            want = spec[name]['frames'][1] - spec[name]['frames'][0]
            check(f1 - f0 == want, f'{name} keeps {want + 1} frames ({f0}-{f1})')
        else:
            check(f1 - f0 >= 8, f'{name} has frames {f0}-{f1}')
    extra = sorted(set(names) - set(ACTIONS))
    check(not extra, f'no other actions exported ({extra})')
    # Pelvis height in Idle: animation scaled to centimetres with the mesh.
    if 'Idle' in names:
        rig.animation_data.action = names['Idle']
        if names['Idle'].slots:
            rig.animation_data.action_slot = names['Idle'].slots[0]
        bpy.context.scene.frame_set(int(names['Idle'].frame_range[0]))
        pz = (rig.matrix_world @ rig.pose.bones['pelvis'].head).z
        check(50 < pz < 90, f'Idle pelvis at {pz:.1f} cm (animation in centimetres)')
    for name, (f, bones) in source.items():
        if name not in names:
            continue
        # Imported actions start on frame 1 like the source.
        set_action(rig, names[name], f)
        for b, p in bones.items():
            d = ((rig.matrix_world @ rig.pose.bones[b].head) - p).length
            check(d < 0.5, f'{name} frame {f}: {b} matches the source blend ({d:.2f} cm)')

    for gid, bone in sorted(gear_bones(tiers()).items()):
        rig, meshes = load(f'SK_DwarfInfantry_{gid}.fbx')
        if rig is None:
            continue
        if not check(len(meshes) == 1, f'{gid}: one mesh ({[m.name for m in meshes]})'):
            continue
        m = meshes[0]
        check(bone_scale_ok(rig), f'{gid}: armature has scale 1')
        check(not bpy.data.actions, f'{gid}: no animation in the gear file')
        groups = {g.index: g.name for g in m.vertex_groups}
        used = set()
        full = True
        for v in m.data.vertices:
            ws = [(groups[g.group], g.weight) for g in v.groups if g.weight > 1e-4]
            used.update(n for n, _ in ws)
            if len(ws) != 1 or abs(ws[0][1] - 1) > 1e-3:
                full = False
        check(used == {bone} and full, f'{gid}: every vertex weighted 1.0 to {bone} ({sorted(used)})')
        head = rig.matrix_world @ rig.data.bones[bone].head_local
        c = sum((m.matrix_world @ v.co for v in m.data.vertices), Vector()) / len(m.data.vertices)
        check((c - head).length < 45, f'{gid}: piece sits by bone {bone} ({(c - head).length:.1f} cm)')
        # Rigid follow: pose the bone and compare a vertex in bone space.
        pb = rig.pose.bones[bone]
        dg = bpy.context.evaluated_depsgraph_get()

        def probe():
            bpy.context.view_layer.update()
            ev = m.evaluated_get(bpy.context.evaluated_depsgraph_get())
            p = ev.matrix_world @ ev.data.vertices[0].co
            return (rig.matrix_world @ pb.matrix).inverted() @ p
        before = probe()
        pb.rotation_mode = 'XYZ'
        pb.rotation_euler = (0.6, -0.4, 0.3)
        after = probe()
        check((after - before).length < 0.05, f'{gid}: follows {bone} rigidly ({(after - before).length:.3f} cm)')
        del dg


main()
print(f'\n{len(failures)} failure(s)')
if failures:
    sys.exit(1)
