"""Build dwarf-infantry.blend from the Tripo outputs.

blender -b --python-exit-code 1 -P build_assembly.py -- <media_dir> [out.blend]

<media_dir> is ~/Projects/warlords-media/dwarves/dwarf-infantry/tripo on
pc-gamer (outside git). It must hold:
  body-p2-rig-walk.fbx           P2 body, Tripo biped rig (spec unreal), walk
  clips/slash.fbx, clips/idle.fbx, clips/chop-ttm.fbx
                                 skeleton-only clips retargeted to that rig
  <gear>.plain.glb               one decoded GLB per gear id in GEAR below

Steps: import, face -Y, scale to BODY_HEIGHT, apply transforms, rename the
actions Walk/AttackSlash/AttackTripo/Idle, key Attack (make_attack.py), take
root motion out of Walk, add bone-parented
socket empties, import each gear piece, orient it to the pivot convention in
art/pipeline/README.md, decimate it to the gear budget, parent it to its
socket with an identity local transform, shrink textures to 1K JPEG and pack
everything. Ends with tier 1 shown (apply_tier.py).
"""
import math
import os
import sys
import tempfile

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import apply_tier  # noqa: E402
import make_attack  # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:]
MEDIA = os.path.expanduser(args[0])
OUT = args[1] if len(args) > 1 else os.path.join(HERE, 'dwarf-infantry.blend')

BODY_HEIGHT = 1.35
TEX_SIZE = 1024
GEAR_TRIS = 3000
# gear id -> (source file, kind, longest side in metres)
GEAR = {
    'helmet_t1': ('helmet-hd31.plain.glb', 'helmet', None),
    'helmet_t2': ('helmet-t2-hd31.plain.glb', 'helmet', None),
    'axe_t1': ('axe-hd31.plain.glb', 'weapon', 0.62),
    'axe_t2': ('axe-t2-hd31.plain.glb', 'weapon', 0.62),
    'shield_t1': ('shield-hd31.plain.glb', 'shield', 0.52),
}
# Skeleton-only clips. AttackTripo is take b of the one-handed attack
# (T132, text_to_motion); Attack itself is keyed by make_attack.py.
CLIPS = {'AttackSlash': 'clips/slash.fbx', 'Idle': 'clips/idle.fbx', 'AttackTripo': 'clips/chop-ttm.fbx'}
# Pose-bone location channels that carry travel in Tripo's walk preset.
ROOT_MOTION_BONES = ('pelvis', 'ik_foot_l', 'ik_foot_r', 'ik_hand_gun')


def fcurves(action):
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                yield from bag.fcurves


def import_fbx(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path)
    return [o for o in bpy.data.objects if o not in before]


def import_glb(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.data.objects if o not in before]


def apply_object_transform(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def world_verts(obj):
    return [obj.matrix_world @ v.co for v in obj.data.vertices]


# ---------------------------------------------------------------- body + rig
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
new = import_fbx(os.path.join(MEDIA, 'body-p2-rig-walk.fbx'))
rig = next(o for o in new if o.type == 'ARMATURE')
body = next(o for o in new if o.type == 'MESH')
rig.name = rig.data.name = 'DwarfRig'
body.name = body.data.name = 'DwarfBody'
walk = rig.animation_data.action
walk.name = 'Walk'

for name, rel in CLIPS.items():
    objs = import_fbx(os.path.join(MEDIA, rel))
    arm = next(o for o in objs if o.type == 'ARMATURE')
    act = arm.animation_data.action
    act.name = name
    act.use_fake_user = True
    for o in objs:
        bpy.data.objects.remove(o)
walk.use_fake_user = True

# Tripo rigs face +X (toes along +X): turn to -Y, scale to game height.
height = max(v.z for v in world_verts(body)) - min(v.z for v in world_verts(body))
s = BODY_HEIGHT / height
rig.rotation_euler = (0, 0, math.radians(-90))
rig.scale = (s, s, s)
bpy.context.view_layer.update()
apply_object_transform([rig, body])
for act in bpy.data.actions:
    for fc in fcurves(act):
        if fc.data_path.endswith('.location'):
            for k in fc.keyframe_points:
                k.co[1] *= s
                k.handle_left[1] *= s
                k.handle_right[1] *= s

# Walk in place: remove the linear travel from the root-motion channels.
for fc in fcurves(walk):
    bone = fc.data_path.split('"')[1] if '"' in fc.data_path else ''
    if bone in ROOT_MOTION_BONES and fc.data_path.endswith('.location'):
        ks = fc.keyframe_points
        f0, f1 = ks[0].co[0], ks[-1].co[0]
        d = ks[-1].co[1] - ks[0].co[1]
        if abs(d) > 0.05:
            for k in ks:
                off = d * (k.co[0] - f0) / (f1 - f0)
                k.co[1] -= off
                k.handle_left[1] -= off
                k.handle_right[1] -= off
for act in bpy.data.actions:
    for fc in fcurves(act):
        fc.update()

# Feet on the floor at rest.
bpy.context.view_layer.update()
zmin = min(v.z for v in world_verts(body))
rig.location.z -= zmin
bpy.context.view_layer.update()
apply_object_transform([rig, body])
rig.animation_data.action = bpy.data.actions['Idle']
if rig.animation_data.action.slots:
    rig.animation_data.action_slot = rig.animation_data.action.slots[0]


def bone_world(name, end='head'):
    b = rig.data.bones[name]
    return rig.matrix_world @ (b.head_local if end == 'head' else b.tail_local)


# ---------------------------------------------------------------- sockets
def basis(x, y, z, origin):
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = origin
    return m


def make_socket(name, bone, matrix_world):
    e = bpy.data.objects.new('socket_' + name, None)
    e.empty_display_type = 'ARROWS'
    e.empty_display_size = 0.08
    scene.collection.objects.link(e)
    e.parent = rig
    e.parent_type = 'BONE'
    e.parent_bone = bone
    bpy.context.view_layer.update()
    e.matrix_world = matrix_world
    return e


for pb in rig.pose.bones:
    pb.matrix_basis.identity()
saved_action = rig.animation_data.action
rig.animation_data.action = None
bpy.context.view_layer.update()

verts = world_verts(body)
head_top = max(v.z for v in verts)
cap = [v for v in verts if v.z > head_top - 0.08]
cap_c = Vector((sum(v.x for v in cap) / len(cap), sum(v.y for v in cap) / len(cap), head_top))
# Forehead band: depth (front-back) is not affected by horns or cheek guards.
head_band = [v for v in verts if head_top - 0.10 < v.z < head_top - 0.04]
head_d = max(v.y for v in head_band) - min(v.y for v in head_band)
# Helmet: crown of the skull; front -Y, up +Z.
sock_helmet = make_socket('head_helmet', 'head', basis(Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)), cap_c))
# Shield: centre on the outside (+Z in T-pose) of the left forearm; face
# (-Y local) up, top (+Z local) towards the hand.
fore_l = (bone_world('lowerarm_l') + bone_world('hand_l')) / 2 + Vector((0, 0, 0.05))
sock_shield = make_socket('lowerarm_l_shield', 'lowerarm_l',
                          basis(Vector((0, -1, 0)), Vector((0, 0, -1)), Vector((1, 0, 0)), fore_l))
# Weapon: set in the Idle pose (arm down), where the hold must read well.
# Grip in the right palm; haft (+Z local) forward and up; blade edge (+X
# local) forward and down, at right angles to the haft.
idle = bpy.data.actions['Idle']
rig.animation_data.action = idle
rig.animation_data.action_slot = idle.slots[0]
scene.frame_set(int(idle.frame_range[0]))


def posed(name):
    return rig.matrix_world @ rig.pose.bones[name].head


palm_r = (posed('hand_r') * 0.4 + posed('middle_01_r') * 0.6)
haft = Vector((0, -0.8, 0.6)).normalized()
edge = Vector((0, -0.6, -0.8)).normalized()
sock_weapon = make_socket('hand_r_weapon', 'hand_r', basis(edge, haft.cross(edge), haft, palm_r))
rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
sockets = {'head_helmet': sock_helmet, 'hand_r_weapon': sock_weapon, 'lowerarm_l_shield': sock_shield}


# ---------------------------------------------------------------- gear
def join(objs, name):
    meshes = [o for o in objs if o.type == 'MESH']
    for o in objs:
        if o.type != 'MESH':
            o.select_set(False)
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    obj = meshes[0]
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    for o in objs:
        if o.name in bpy.data.objects and o != obj and o.type != 'MESH':
            bpy.data.objects.remove(o)
    apply_object_transform([obj])
    obj.name = obj.data.name = name
    return obj


def decimate(obj, target):
    obj.data.calc_loop_triangles()
    n = len(obj.data.loop_triangles)
    if n > target:
        mod = obj.modifiers.new('decimate', 'DECIMATE')
        mod.ratio = target / n * 0.97
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)


def set_origin(obj, local_point):
    """Move mesh data so local_point becomes the origin."""
    obj.data.transform(Matrix.Translation(-local_point))


def bbox(obj):
    vs = [v.co for v in obj.data.vertices]
    lo = Vector([min(v[i] for v in vs) for i in range(3)])
    hi = Vector([max(v[i] for v in vs) for i in range(3)])
    return lo, hi


def fit_helmet(obj, sock, need=0.97):
    """Smallest scale and lift at which the dome covers the cranium.

    A cranium vertex is covered when a ray from the centre of the head
    through it meets the helmet beyond the vertex. Scales about the crown
    pivot, then lifts the mesh inside its local frame."""
    from mathutils.bvhtree import BVHTree
    crown = sock.matrix_world.translation
    centre = crown - Vector((0, 0, 0.10))
    skull = [v for v in world_verts(body) if v.z > crown.z - 0.09]
    polys = [tuple(p.vertices) for p in obj.data.polygons]
    rot = sock.matrix_world.to_3x3()
    best = None
    for k in range(9):
        sc = 1.0 + 0.05 * k
        for lift in [i * 0.005 for i in range(21)]:
            pts = [crown + rot @ (v.co * sc + Vector((0, 0, lift))) for v in obj.data.vertices]
            tree = BVHTree.FromPolygons(pts, polys)
            hit = 0
            for v in skull:
                d = v - centre
                loc, _n, _i, dist = tree.ray_cast(centre, d.normalized())
                hit += loc is not None and dist >= d.length - 0.002
            cover = hit / len(skull)
            if os.environ.get('FIT_DEBUG'):
                print(f'  fit {obj.name} x{sc:.2f} +{lift:.2f}: {cover:.2f}')
            if cover >= need:
                best = (sc, lift, cover)
                break
        if best:
            break
    if best is None:
        raise RuntimeError(f'{obj.name}: no scale up to 1.4 and lift up to 10 cm covers the cranium')
    sc, lift, cover = best
    obj.data.transform(Matrix.Scale(sc, 4))
    obj.data.transform(Matrix.Translation((0, 0, lift)))
    print(f'FIT {obj.name}: scale x{sc:.2f}, lift {lift * 100:.0f} cm, cranium covered {cover:.0%}')


gear_root = bpy.data.collections.new('gear')
scene.collection.children.link(gear_root)
tiers = apply_tier.load_tiers()
slot_of = {}
for sock in tiers['sockets']:
    if tiers.get('base', {}).get(sock):
        slot_of[tiers['base'][sock]] = sock
for levels in tiers['tracks'].values():
    for slots in levels.values():
        for sock, gid in slots.items():
            slot_of[gid] = sock

for gid, (fname, kind, length) in GEAR.items():
    if not os.path.exists(os.path.join(MEDIA, fname)):
        print('MISSING gear source', fname, '- skipped; verify.py will fail')
        continue
    obj = join(import_glb(os.path.join(MEDIA, fname)), gid)
    # Tripo GLBs face +X after import: turn the front to -Y.
    obj.data.transform(Matrix.Rotation(math.radians(-90), 4, 'Z'))
    decimate(obj, GEAR_TRIS)
    lo, hi = bbox(obj)
    size = hi - lo
    if kind == 'weapon':
        # Image front is the flat side: haft along Z, blade towards +X.
        obj.data.transform(Matrix.Scale(length / size.z, 4))
        lo, hi = bbox(obj)
        low = [v.co for v in obj.data.vertices if v.co.z < lo.z + 0.35 * (hi.z - lo.z)]
        cx = (min(v.x for v in low) + max(v.x for v in low)) / 2
        cy = (min(v.y for v in low) + max(v.y for v in low)) / 2
        set_origin(obj, Vector((cx, cy, lo.z + 0.24 * (hi.z - lo.z))))
    elif kind == 'helmet':
        obj.data.transform(Matrix.Scale(head_d * 1.3 / size.y, 4))
        lo, hi = bbox(obj)
        set_origin(obj, Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.z - 0.006)))
        fit_helmet(obj, sockets['head_helmet'])
    else:  # shield: face towards -Y, top +Z
        obj.data.transform(Matrix.Scale(length / max(size.x, size.z), 4))
        lo, hi = bbox(obj)
        set_origin(obj, Vector(((lo.x + hi.x) / 2, hi.y, (lo.z + hi.z) / 2)))
    # Tripo gear is a thin shell with an inside: show both faces and keep
    # it opaque (the glTF import turns on culling and alpha hashing).
    for mat in obj.data.materials:
        mat.use_backface_culling = False
        if hasattr(mat, 'surface_render_method'):
            mat.surface_render_method = 'DITHERED'
        bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf:
            for link in list(bsdf.inputs['Alpha'].links):
                mat.node_tree.links.remove(link)
            bsdf.inputs['Alpha'].default_value = 1.0
    sock = sockets[slot_of[gid]]
    obj.parent = sock
    obj.matrix_parent_inverse.identity()
    obj.matrix_basis.identity()
    coll = bpy.data.collections.new(gid)
    gear_root.children.link(coll)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)

# ---------------------------------------------------------------- textures
tmp = tempfile.mkdtemp()
for img in list(bpy.data.images):
    if img.size[0] == 0:
        continue
    if max(img.size) > TEX_SIZE:
        img.scale(TEX_SIZE, TEX_SIZE)
    path = os.path.join(tmp, bpy.path.clean_name(img.name) + '.jpg')
    img.file_format = 'JPEG'
    img.save(filepath=path, quality=90)
    if img.packed_file:
        img.unpack(method='REMOVE')
    img.filepath = path
    img.source = 'FILE'
    img.reload()
    img.pack()
    img.filepath = '//textures/' + os.path.basename(path)

# ---------------------------------------------------------------- floor
# Tripo clips stand 1.5-2.5 cm lower than the rest pose. Lift each clip by
# the median of its per-frame lowest point with a constant root-bone key.
root = rig.pose.bones['root']
up_local = rig.data.bones['root'].matrix_local.to_3x3().inverted()
for name in ('Walk', 'AttackSlash', 'AttackTripo', 'Idle'):
    act = bpy.data.actions[name]
    rig.animation_data.action = act
    rig.animation_data.action_slot = act.slots[0]
    f0, f1 = (int(round(x)) for x in act.frame_range)
    lows = []
    for f in range(f0, f1 + 1, max(1, (f1 - f0) // 24)):
        scene.frame_set(f)
        ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        m = ev.to_mesh()
        lows.append(min((ev.matrix_world @ v.co).z for v in m.vertices))
        ev.to_mesh_clear()
    lows.sort()
    lift = -lows[len(lows) // 2]
    delta = up_local @ Vector((0, 0, lift))
    curves = {fc.array_index: fc for fc in fcurves(act) if fc.data_path == 'pose.bones["root"].location'}
    for i in range(3):
        fc = curves.get(i)
        if fc is None:
            root.location = (0, 0, 0)
            root.keyframe_insert('location', index=i, frame=f0)
            fc = next(c for c in fcurves(act) if c.data_path == 'pose.bones["root"].location' and c.array_index == i)
        for k in fc.keyframe_points:
            k.co[1] += delta[i]
            k.handle_left[1] += delta[i]
            k.handle_right[1] += delta[i]
        fc.update()
    print(f'FLOOR {name}: lifted {lift * 100:.1f} cm')

# ---------------------------------------------------------------- attack
# Keyed from Idle frame 1 after the floor lift, so it stands like Idle.
make_attack.build(rig, scene)

# ---------------------------------------------------------------- finish
rig.animation_data.action = saved_action
rig.animation_data.action_slot = saved_action.slots[0]
scene.frame_start, scene.frame_end = (int(x) for x in saved_action.frame_range)
apply_tier.apply({'armor': 1, 'weapon': 1}, tiers)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
