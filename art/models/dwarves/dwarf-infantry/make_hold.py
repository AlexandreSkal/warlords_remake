"""Pose the arms and the right hand so the dwarf really holds its gear (T137).

Called by build_assembly.py on the imported clips, before make_attack.py:
  fix_hand_weights  keeps a hidden cap from poking through a bent wrist;
  waist_grip    slims the wrapped part of the haft to the size of the hand;
  carry_arms    swings both arms a little away from the body in Idle and Walk
                (constant offset, the clips keep their motion), so the axe and
                the shield have room;
  fit_grip      finds where the haft lies against the palm, closes fingers and
                thumb around it, and returns the weapon socket matrix;
  fit_shield    returns the shield socket matrix, on the left bracer;
  freeze_hand   keys that hand pose, constant, in every clip.
Everything is solved on the mesh as posed in Idle frame 1.
"""
import math

import bpy
from mathutils import Matrix, Vector

import contact

# bone -> [(world axis, degrees)] added on top of the clip, solved in Idle 1.
CARRY = {
    'upperarm_r': [(Vector((0, 1, 0)), 12)],
    'upperarm_l': [(Vector((0, 1, 0)), -10)],
}
CARRY_ACTIONS = ('Idle', 'Walk')
HAFT_TILT = 3       # degrees the haft crosses the palm, head end towards the fingertips
GRIP_ALONG = 0.98    # grip centre between wrist (0) and knuckles (1)
PALM_PRESS = 0.001   # haft surface sits this deep in the palm skin
CURL = range(0, 101)        # degrees a finger joint may bend from straight
FINGER_HALF = 0.014         # finger bone to skin
THUMB_HALF = 0.017
THUMB_CURL = range(-70, 101)  # the thumb first opens, back towards the wrist
THUMB_OUT = 14              # degrees the thumb turns towards the axe head, clear of the index tip
GRIP_RADIUS = 0.020         # the wrapped grip is waisted to this radius
GRIP_ZONE = (-0.075, -0.050, 0.055, 0.110)  # along the haft: taper in, full, full, taper out
SHIELD_ALONG = 0.88  # shield centre between elbow (0) and wrist (1)
SHIELD_LEAN = 12     # degrees the face looks up in Idle; upright keeps the rim off the shoulder
SHIELD_PRESS = 0.004  # the bracer sits this deep in the back of the shield
HELD = tuple(b for b in contact.HAND_R if b != 'hand_r')


def curves_of(action):
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in list(bag.fcurves):
                    yield bag, fc


def set_action(rig, name):
    act = bpy.data.actions[name]
    rig.animation_data.action = act
    rig.animation_data.action_slot = act.slots[0]
    return act


def idle_start(rig, scene):
    act = set_action(rig, 'Idle')
    scene.frame_set(int(round(act.frame_range[0])))
    bpy.context.view_layer.update()


def turn(rig, bone, axis, deg):
    """Rotate a pose bone about its head, world axis."""
    pb = rig.pose.bones[bone]
    world = rig.matrix_world @ pb.matrix
    head = world.translation.copy()
    pb.matrix = (rig.matrix_world.inverted() @ Matrix.Translation(head) @ Matrix.Rotation(math.radians(deg), 4, axis)
                 @ Matrix.Translation(-head) @ world)
    bpy.context.view_layer.update()


def carry_arms(rig, scene, carry=CARRY):
    for bone, turns in carry.items():
        idle_start(rig, scene)
        pb = rig.pose.bones[bone]
        before = pb.matrix_basis.to_quaternion()
        for axis, deg in turns:
            turn(rig, bone, axis, deg)
        offset = pb.matrix_basis.to_quaternion() @ before.inverted()
        path = f'pose.bones["{bone}"].rotation_quaternion'
        for name in CARRY_ACTIONS:
            fcs = {fc.array_index: fc for _b, fc in curves_of(bpy.data.actions[name]) if fc.data_path == path}
            keys = [fcs[i].keyframe_points for i in range(4)]
            for ks in zip(*keys):
                q = offset @ type(offset)([k.co[1] for k in ks])
                for i, k in enumerate(ks):
                    k.co[1] = q[i]
                    k.handle_left[1] = k.handle_right[1] = q[i]
            for fc in fcs.values():
                fc.update()


def fix_hand_weights(rig, body):
    """Make the hidden cap inside each hand follow the hand (see contact.py)."""
    for side in 'rl':
        for i in contact.stray_hand_verts(rig, body, side, past=0.012):
            for g in list(body.data.vertices[i].groups):
                body.vertex_groups[g.group].remove([i])
            body.vertex_groups[f'hand_{side}'].add([i], 1.0, 'REPLACE')


def waist_grip(axe, radius=GRIP_RADIUS):
    """Slim the wrapped part of the haft so a dwarf hand closes on it."""
    a, b, c, d = GRIP_ZONE
    factor = radius / contact.haft_radius(axe)
    for v in axe.data.vertices:
        z = v.co.z
        if a < z < d:
            t = 1.0 if b <= z <= c else (z - a) / (b - a) if z < b else (d - z) / (d - c)
            t = t * t * (3 - 2 * t)
            v.co.x *= 1 + (factor - 1) * t
            v.co.y *= 1 + (factor - 1) * t
    axe.data.update()


def fit_grip(rig, body, scene, radius):
    """Close the right hand on a haft of this radius.

    Returns the weapon socket matrix and the hand pose {bone: basis}."""
    idle_start(rig, scene)
    groups = contact.dominant(body)
    head = lambda n: rig.matrix_world @ rig.pose.bones[n].head
    wrist = head('hand_r')
    knuckles = head('index_01_r') * 0.5 + head('pinky_01_r') * 0.5
    along = (knuckles - wrist).normalized()
    across = head('index_01_r') - head('pinky_01_r')
    across = (across - along * across.dot(along)).normalized()      # towards the index finger
    palm_dir = along.cross(across)
    tips = head('middle_03_r') - head('middle_01_r')
    if palm_dir.dot(tips) < 0:
        palm_dir.negate()
    haft = (Matrix.Rotation(math.radians(HAFT_TILT), 3, palm_dir) @ across).normalized()
    if (haft - across).dot(along) < 0:
        haft = (Matrix.Rotation(math.radians(-HAFT_TILT), 3, palm_dir) @ across).normalized()

    # Push the haft out of the palm until only PALM_PRESS is inside.
    verts, _ = contact.posed(body)
    origin = wrist.lerp(knuckles, GRIP_ALONG)
    palm = [v for v, g in zip(verts, groups) if g in contact.PALM and abs((v - origin).dot(haft)) < 0.05]
    out = palm_dir - haft * palm_dir.dot(haft)
    out.normalize()
    lo, hi = 0.0, 0.10
    for _ in range(20):
        mid = (lo + hi) / 2
        ok = min(contact.radial(v, origin + out * mid, haft).length for v in palm) >= radius - PALM_PRESS
        lo, hi = (lo, mid) if ok else (mid, hi)
    origin = origin + out * hi

    def nearest(bones):
        vs, _p = contact.posed(body)
        return min(contact.radial(v, origin, haft).length for v, g in zip(vs, groups) if g in bones) - radius

    def end(bone):
        return rig.matrix_world @ rig.pose.bones[bone].tail

    def point(bone):
        d = end(bone) - head(bone)
        return (d - haft * d.dot(haft)).normalized()

    def wrap(bone, following, axis, straight, half, sweep=CURL):
        """Bend a joint from straight until the next joint rides on the haft."""
        d = point(bone)
        turn(rig, bone, axis, math.degrees(math.atan2(d.cross(straight).dot(axis), d.dot(straight))))
        pivot = head(bone)
        reach = (head(following) if following else end(bone)) - pivot
        want, best = radius + half, (9, 0)
        for deg in sweep:
            p = pivot + Matrix.Rotation(math.radians(deg), 3, axis) @ reach
            off = contact.radial(p, origin, haft).length - want
            best = min(best, (abs(off), deg))
            if off <= 0:
                break
        turn(rig, bone, axis, best[1])
        return best[1], round(nearest([bone]) * 1000, 1)

    curl_axis = haft if haft.cross(along).dot(palm_dir) > 0 else -haft
    report = {}
    for finger in contact.FINGERS:
        before = along
        for i in (1, 2, 3):
            bone = f'{finger}_0{i}_r'
            report[bone] = wrap(bone, f'{finger}_0{i + 1}_r' if i < 3 else None, curl_axis, before, FINGER_HALF)
            before = point(bone)
    # The thumb comes over the haft from the other side: point it away from
    # the palm and a little towards the axe head, then bend it over.
    before = palm_dir
    lean = math.tan(math.radians(THUMB_OUT))
    for i in (1, 2, 3):
        bone = f'thumb_0{i}_r'
        aim = (end(bone) - head(bone)).rotation_difference(before + haft * lean)
        axis, angle = aim.to_axis_angle()
        turn(rig, bone, axis, math.degrees(angle))
        if i < 3:
            report[bone] = wrap(bone, f'thumb_0{i + 1}_r', -curl_axis, before, THUMB_HALF, THUMB_CURL)
            before = point(bone)
    # The tip is short and thick: close it until its skin meets the haft.
    pb = rig.pose.bones['thumb_03_r']
    start = pb.matrix_basis.copy()
    for deg in range(THUMB_CURL.start, THUMB_CURL.stop, 2):
        pb.matrix_basis = start
        bpy.context.view_layer.update()     # turn() reads the evaluated pose
        turn(rig, 'thumb_03_r', -curl_axis, deg)
        if nearest(['thumb_03_r']) <= 0:
            break
    report['thumb_03_r'] = deg, round(nearest(['thumb_03_r']) * 1000, 1)
    print('GRIP radius %.1f mm' % (radius * 1000))
    for bone, (deg, gap) in report.items():
        print(f'  {bone}: {deg} deg, skin {gap} mm from the haft')

    hand = {b: rig.pose.bones[b].matrix_basis.copy() for b in HELD}
    # Blade edge (+X local) at right angles to the haft, towards the knuckles.
    edge = (along - haft * along.dot(haft)).normalized()
    m = Matrix((edge, haft.cross(edge), haft)).transposed().to_4x4()
    m.translation = origin
    return m, hand


def fit_shield(rig, body, scene):
    """Socket matrix: shield on the outside of the left bracer, near the wrist.

    Face -Y local (outwards), top +Z local (up in Idle, so the emblem stands
    upright), pivot in the centre of the back."""
    idle_start(rig, scene)
    groups = contact.dominant(body)
    elbow = rig.matrix_world @ rig.pose.bones['lowerarm_l'].head
    wrist = rig.matrix_world @ rig.pose.bones['hand_l'].head
    lean = math.radians(SHIELD_LEAN)
    face = Vector((math.cos(lean), 0, math.sin(lean)))
    top = Vector((-math.sin(lean), 0, math.cos(lean)))
    verts, _ = contact.posed(body)
    centre = elbow.lerp(wrist, SHIELD_ALONG)
    reach = max((v - centre).dot(face) for v, g in zip(verts, groups) if g in contact.FOREARM_L)
    m = Matrix((-face.cross(top), -face, top)).transposed().to_4x4()
    m.translation = centre + face * (reach - SHIELD_PRESS)
    return m


def freeze_hand(rig, scene, hand):
    for act in bpy.data.actions:
        for bag, fc in curves_of(act):
            if fc.data_path.split('"')[1:2] and fc.data_path.split('"')[1] in hand:
                bag.fcurves.remove(fc)
        set_action(rig, act.name)
        f0 = int(round(act.frame_range[0]))
        for bone, basis in hand.items():
            pb = rig.pose.bones[bone]
            pb.rotation_mode = 'QUATERNION'
            pb.matrix_basis = basis
            for path in ('location', 'rotation_quaternion', 'scale'):
                pb.keyframe_insert(path, frame=f0, group=bone)
