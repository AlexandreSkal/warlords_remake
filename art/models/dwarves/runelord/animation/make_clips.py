"""Key the clips of the RuneLord after the WBC2 unit ADOX (T216, T218).

blender -b --python-exit-code 1 -P make_clips.py -- <dir with runelord.blend and grip.json of rig/body> <out dir>
Walk and Jog take body, legs and left arm from motion capture; the other clips are
tables of key poses after the WBC2 frames, numbered in frames. Everything between is interpolated and the
limbs are solved with IK on every frame.

Space: (forward, left, up) in metres, unit in place at the origin. Degrees:
  pelvis    offset from rest; hips, chest: (yaw, pitch, roll); yaw + turns to the
            left (right shoulder forward), pitch + leans forward; chest adds to hips
  head      (yaw, pitch, roll) in the world
  foot_*    ankle position and pitch (+ = toes down)
  hold      the right hand on the staff, in the world
  up, rune  where the head of the staff points and where its rune looks (the forearm side of the fist)
  er, el    where the elbows point
  left      0 = left arm free along lu (upper arm) and lf (forearm), its thumb towards lt, 1 = hand on the staff
  slide     how far above the right hand the left one is; palm: where the left palm looks
  loose     1 = the staff left the right hand: hold, up and rune go on for the staff alone, the arm
            follows ru and rf, its thumb towards rt
  floor     1 = the staff touches the ground with its lowest point
  shoulders left forward, right forward, left up, right up
"""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../../../../pipeline/tools')]
from captured import Mocap, curve, plant
from humanoid_rig import BONES

FPS, FOOT_OUT, ANKLE, LEG = 24, 9, .095, .532                                     # LEG: hip to ankle, straight
# As WBC2 holds it standing and walking: low at his side in one hand, its head ahead and a little up
REST = dict(pelvis=(0, 0, -.012), hips=(0, 0, 0), chest=(0, 3, 0), head=(0, 2, 0), foot_l=(.02, .180, ANKLE, 0), foot_r=(-.05, -.180, ANKLE, 0),
            hold=(.10, -.40, .74), up=(.93, .10, .36), rune=(.30, -.35, -.88), er=(-.8, -.6, -.2), el=(0, .8, -.6), left=(0,), slide=(.123,), palm=(-.41, .22, .87),
            lu=(.06, .43, -.90), lf=(.62, .04, -.78), lt=(1, 0, .3), ru=(.2, -.9, -.3), rf=(.5, -.8, -.1), rt=(0, 0, 1), loose=(0,), floor=(0,), shoulders=(0, 0, 0, 0))


def heel(forward, left, pitch):
    """Ankle of a planted foot whose heel lifts: the ball of the foot stays where it is."""
    a = math.radians(pitch); return forward + .117 - (.117 * math.cos(a) - .067 * math.sin(a)), left, ANKLE - .067 + .117 * math.sin(a) + .067 * math.cos(a), pitch


# Captured with the head level (T196): the calm, upright walk of the Dwarf Runner, a slow heavy run at his balance speed, the fall of the Dwarf Infantry
WALK = Mocap(LEG, 'proud-walk', 'swing-shoulders-walk', mix=.3, frames=26, reach=1.05, lift=1.3, head=3, open=12)
JOG = Mocap(LEG, 'swing-shoulders-run', frames=16, reach=1.0, lift=1.1, head=5, open=14)
# The Sprint of the Dwarf Runner with a stride for his own speed in the match (T324)
SPRINT = Mocap(LEG, 'long-run', frames=20, reach=.72, roll=1.24, bob=.7, start=3, head=5, open=14, upright=14, calm=.5)
# Sheet f: he sinks on both feet and bends over the staff, both hands push it at the enemy and hold it there
CAST = dict(pelvis=(-.045, 0, -.115), hips=(-4, 14, 0), chest=(-22, 22, 0), head=(-2, 22, 0),
            hold=(.27, -.245, .78), up=(1, .17, .44), rune=(.33, .12, -.92), er=(-.5, -.8, .1), left=(1,), el=(-.2, .8, -.8), shoulders=(38, 8, 0, 0))
THRUST = {**CAST, 'pelvis': (-.030, 0, -.135), 'hips': (-4, 17, 0), 'chest': (-20, 26, 0), 'head': (-2, 26, 0), 'hold': (.345, -.245, .80), 'up': (1, .17, .47), 'shoulders': (42, 14, 0, 0)}


def sweep(right, steep=.70, **k):
    """Sheet a: the head of the staff on the ground, `right` degrees to his right, its wings level."""
    a = math.radians(right); f, l = math.cos(a), -math.sin(a); c = math.sqrt(1 - steep ** 2); return dict(up=(c * f, c * l, -steep), rune=(-steep * f, -steep * l, -c), er=(-.8, -.6, .1), floor=(1,), **k)


FLAT = dict(pelvis=(-.42, 0, -.50), hips=(0, -88, 0), chest=(0, 0, 0), head=(0, -84, 0), foot_l=(.075, .20, .11, -72), foot_r=(.09, -.20, .11, -74), hold=(-.54, -.86, .06), up=(-1, .04, .018), rune=(.018, 0, 1), loose=(1,), floor=(1,),
            ru=(.42, -.88, -.16), rf=(.46, -.86, -.12), lu=(.50, .84, -.16), lf=(.93, .20, .02), lt=(0, 0, 1))
CLIPS = {
    # Sheet w: calm and upright, the staff rides at his side. Motion captured.
    'Walk': dict(loop=True, source='w', mocap=WALK, swing=.35, keys={1: {}, WALK.frames + 1: {}}),
    # The second way to move, at his balance speed (T189); WBC2 has only the walk.
    'Jog': dict(loop=True, source='w', mocap=JOG, swing=.35, grip=.25, keys={1: {}, JOG.frames + 1: {}}),
    # The faster way to move, at the speed the match gives him (T324)
    'Sprint': dict(loop=True, source='own', mocap=SPRINT, swing=.35, grip=.18, keys={1: {}, SPRINT.frames + 1: {}}),
    # Standing: WBC2 holds one frame; ours breathes.
    'Idle': dict(loop=True, source='stand', keys={
        1: {}, 33: dict(pelvis=(0, .006, -.018), chest=(0, 5, 0), head=(0, 1, 0), hold=(.102, -.403, .735), up=(.93, .10, .345), lu=(.07, .46, -.89), lf=(.63, .06, -.77), shoulders=(0, 0, 1.5, 1.5)), 65: {}}),
    # Sheet f, frame by frame: the left hand comes over, both hands push, he holds it, and stands up again.
    'Attack': dict(loop=False, source='f', release=19, keys={
        1: {},
        5: dict(pelvis=(-.010, 0, -.040), hips=(-1, 5, 0), chest=(-6, 9, 0), head=(-1, 9, 0), hold=(.15, -.35, .75), up=(.96, .13, .38), rune=(.32, -.12, -.91), er=(-.7, -.7, -.1), lu=(.34, .46, -.82), lf=(.86, -.36, -.30), lt=(.5, 0, 1), shoulders=(14, 2, 0, 0)),
        9: dict(pelvis=(-.030, 0, -.085), hips=(-3, 10, 0), chest=(-15, 16, 0), head=(-2, 16, 0), hold=(.21, -.29, .765), up=(1, .15, .41), rune=(.33, .04, -.92), er=(-.6, -.75, 0), left=(.6,), el=(-.1, .8, -.7), lu=(.42, .44, -.79), lf=(.84, -.48, -.22), lt=(.4, 0, 1), shoulders=(28, 5, 0, 0)),
        13: CAST, 19: THRUST,
        22: {**THRUST, 'pelvis': (-.036, 0, -.128), 'chest': (-21, 24, 0), 'hold': (.325, -.245, .80), 'up': (1, .17, .50)},
        25: {**THRUST, 'hold': (.342, -.245, .80)}, 31: {**THRUST, 'pelvis': (-.034, 0, -.130), 'hold': (.335, -.245, .795)},
        35: dict(pelvis=(-.020, 0, -.070), hips=(-2, 8, 0), chest=(-12, 13, 0), head=(-1, 13, 0), hold=(.20, -.30, .765), up=(1, .14, .41), rune=(.33, .02, -.92), er=(-.6, -.75, 0), left=(.45,), el=(-.1, .8, -.7), lu=(.40, .46, -.79), lf=(.84, -.44, -.26), lt=(.4, 0, 1), shoulders=(24, 4, 0, 0)),
        39: dict(pelvis=(-.004, 0, -.025), chest=(-3, 5, 0), head=(0, 5, 0), hold=(.12, -.385, .745), lu=(.18, .45, -.87), lf=(.76, -.10, -.60), shoulders=(6, 0, 0, 0)),
        42: {}}),
    # Sheet a: bends over, sets the head of the staff on the ground and sweeps it to his right, straightening up and following it with his eyes, as if drawing a rune.
    'IdleRune': dict(loop=False, source='a', keys={
        1: {},
        6: dict(hips=(1, 3, 0), chest=(3, 7, 0), head=(-2, 12, 0), hold=(.13, -.40, .74), up=(1, .04, .02), rune=(.02, -.25, -.97), er=(-.8, -.6, 0)),
        12: dict(pelvis=(-.02, 0, -.030), hips=(2, 9, 0), chest=(8, 20, -4), head=(-4, 34, 0), hold=(.18, -.385, .70), shoulders=(0, 12, 0, -4), lu=(-.05, .48, -.88), lf=(.45, .10, -.88), **{k: v for k, v in sweep(4).items() if k not in ('floor', 'up', 'rune')}, up=(.85, -.05, -.50), rune=(-.50, -.05, -.85)),
        18: dict(pelvis=(-.03, 0, -.045), hips=(2, 12, 0), chest=(9, 25, -5), head=(-8, 42, 0), hold=(.20, -.39, .66), shoulders=(0, 14, 0, -6), lu=(-.08, .48, -.88), lf=(.42, .10, -.90), **sweep(12)),
        26: dict(pelvis=(-.03, 0, -.045), hips=(1, 12, 0), chest=(7, 24, -5), head=(-16, 42, 0), hold=(.20, -.40, .66), shoulders=(0, 14, 0, -6), lu=(-.08, .48, -.88), lf=(.42, .10, -.90), **sweep(20)),
        37: dict(pelvis=(-.02, 0, -.035), hips=(-3, 8, 0), chest=(-3, 17, -6), head=(-34, 36, 0), hold=(.13, -.46, .66), shoulders=(0, 8, 0, -5), lu=(0, .48, -.88), lf=(.50, .08, -.86), **sweep(34, .72)),
        48: dict(pelvis=(-.01, 0, -.045), hips=(-6, 5, 0), chest=(-8, 16, -12), head=(-52, 30, 0), hold=(.05, -.48, .72), shoulders=(0, 10, 0, -10), lu=(.05, .46, -.88), lf=(.58, .05, -.82), **sweep(46, .72)),
        55: dict(pelvis=(-.01, 0, -.045), hips=(-6, 5, 0), chest=(-8, 16, -12), head=(-52, 30, 0), hold=(.05, -.48, .72), shoulders=(0, 10, 0, -10), lu=(.05, .46, -.88), lf=(.58, .05, -.82), **sweep(46, .72)),
        58: dict(pelvis=(-.01, 0, -.022), hips=(-5, 4, 0), chest=(-10, 11, -6), head=(-46, 26, 0), hold=(.05, -.50, .75), shoulders=(0, 7, 0, -7), lu=(.05, .46, -.88), lf=(.58, .05, -.82), up=(.56, -.62, -.50), rune=(-.33, .37, -.84), er=(-.8, -.6, .05)),
        64: dict(hips=(-3, 2, 0), chest=(-7, 6, 0), head=(-24, 15, 0), hold=(.10, -.425, .74), up=(.86, -.42, -.02), rune=(.05, -.10, -1), er=(-.8, -.6, 0)),
        74: {}}),
    # Sheet d: doubled over by the blow, thrown up and back, rolls over his back with his legs in the air and ends flat. The staff leaves his hand, turns over in the air and lands at his right.
    'Death': dict(loop=False, source='d', settle=21, limp=True, keys={
        1: {},
        5: dict(pelvis=(-.09, 0, -.100), hips=(0, 16, 0), chest=(0, 38, 0), head=(0, 46, 0), hold=(.17, -.39, .60), up=(.92, .08, .40), er=(-.9, -.6, .1), lu=(.30, .84, -.30), lf=(.60, .60, -.50), lt=(.4, 0, 1)),
        8: dict(pelvis=(-.13, 0, -.110), hips=(0, 14, 0), chest=(0, 46, 0), head=(0, 52, 0), foot_l=(.03, .180, .100, -3), hold=(.17, -.40, .58), up=(.90, .06, .44), er=(-.9, -.6, .1), lu=(.40, .88, -.10), lf=(.70, .55, -.40), lt=(.4, 0, 1)),
        11: dict(pelvis=(-.24, 0, -.010), hips=(0, -26, 0), chest=(0, 46, 0), head=(0, 18, 0), foot_l=(.12, .17, .42, -45), foot_r=(.08, -.17, .30, -35), hold=(-.01, -.41, .74), up=(.45, -.05, .90), rune=(.88, -.15, -.42), lu=(.62, .76, .10), lf=(.82, .50, .05), lt=(-.2, 0, 1), ru=(.35, -.80, -.45), rf=(.62, -.70, -.25)),
        14: dict(pelvis=(-.34, 0, -.120), hips=(0, -46, 0), chest=(0, 44, 0), head=(0, -2, 0), foot_l=(.07, .17, .68, -70), foot_r=(.05, -.17, .62, -66), hold=(.02, -.60, .76), up=(-.50, -.12, .86), rune=(.86, 0, .50), loose=(1,), lu=(.66, .74, .10), lf=(.88, .42, .10), lt=(-.3, 0, 1), ru=(.42, -.86, -.25), rf=(.66, -.74, 0)),
        16.5: dict(pelvis=(-.40, 0, -.320), hips=(0, -60, 0), chest=(0, 40, 0), head=(0, -14, 0), foot_l=(-.05, .17, .66, -84), foot_r=(-.05, -.17, .58, -80), hold=(-.16, -.70, .68), up=(-1, -.10, .18), rune=(.18, 0, 1), loose=(1,), lu=(.62, .78, .05), lf=(.84, .50, .15), lt=(-.2, 0, 1), ru=(.42, -.90, -.10), rf=(.60, -.78, .10)),
        19: dict(pelvis=(-.42, 0, -.440), hips=(0, -74, 0), chest=(0, 26, 0), head=(0, -36, 0), foot_l=(-.17, .17, .66, -96), foot_r=(-.17, -.17, .58, -92), hold=(-.32, -.78, .46), up=(-1, -.12, -.04), rune=(-.04, 0, 1), loose=(1,), lu=(.58, .80, 0), lf=(.84, .48, .12), lt=(-.1, 0, 1), ru=(.40, -.92, 0), rf=(.55, -.82, .10)),
        22: dict(pelvis=(-.42, 0, -.480), hips=(0, -86, 0), chest=(0, 10, 0), head=(0, -62, 0), foot_l=(-.28, .17, .67, -102), foot_r=(-.20, -.17, .53, -98), hold=(-.44, -.83, .27), up=(-1, -.18, -.24), rune=(-.24, 0, 1), loose=(1,), lu=(.54, .82, -.06), lf=(.88, .40, .05), lt=(0, 0, 1), ru=(.40, -.91, -.10), rf=(.50, -.86, 0)),
        25: dict(pelvis=(-.42, 0, -.495), hips=(0, -88, 0), chest=(0, 2, 0), head=(0, -78, 0), foot_l=(-.20, .17, .63, -100), foot_r=(-.02, -.18, .36, -88), hold=(-.51, -.85, .15), up=(-1, -.10, -.10), rune=(-.10, 0, 1), loose=(1,), lu=(.52, .83, -.12), lf=(.90, .32, .03), lt=(0, 0, 1), ru=(.42, -.89, -.14), rf=(.48, -.87, -.08)),
        29: {**FLAT, 'foot_l': (-.04, .18, .42, -92), 'foot_r': (.08, -.195, .14, -76), 'hold': (-.54, -.86, .07)},
        33: {**FLAT, 'foot_l': (.05, .195, .16, -78)}, 36: FLAT, 46: FLAT}),
}
W = lambda f, l, u: Vector((l, -f, u))                                           # (forward, left, up) to Blender
SIDES = (('_l', 1), ('_r', -1))
MIDDLE = ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head')
smooth = lambda t: (lambda t: t * t * (3 - 2 * t))(min(max(t, 0), 1))


def turn(yaw, pitch, roll=0):
    return Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(pitch), 3, 'X') @ Matrix.Rotation(math.radians(roll), 3, 'Y')


def basis(a, b):
    a = Vector(a).normalized(); b = Vector(b); b = (b - a * b.dot(a)).normalized(); return Matrix((a, b, a.cross(b))).transposed()


def path(clip_keys, xs, value):
    """Turns along the keys, as four curves without sign jumps."""
    q = [value(clip_keys[x]).to_quaternion() for x in xs]
    for a, b in zip(q, q[1:]):
        if a.dot(b) < 0: b.negate()
    return lambda f: Quaternion([curve(xs, [k[i] for k in q], f) for i in range(4)]).normalized().to_matrix()


def main():
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); grip = json.load(open(os.path.join(src, 'grip.json')))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'runelord.blend')); rig = bpy.data.objects['Armature']; mesh = bpy.data.objects['RuneLord']; sc = bpy.context.scene; sc.render.fps = FPS
    rig.animation_data_clear()
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    rest = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}; H = {b.name: b.head_local.copy() for b in rig.data.bones}; par = {b['name']: b['parent'] for b in BONES}
    names = {g.index: g.name for g in mesh.vertex_groups}; part = np.array([d.value for d in mesh.data.attributes['part'].data])
    share = lambda v, *k: sum(g.weight for g in v.groups if names[g.group].startswith(k))
    trunk = np.array([part[v.index] == 0 and share(v, 'clavicle', 'upperarm', 'lowerarm', 'hand', 'calf', 'foot', 'ball') < .4 for v in mesh.data.vertices])
    sole = {s: np.array([share(v, 'foot' + s, 'ball' + s) > .5 for v in mesh.data.vertices]) for s, _ in SIDES}
    g = grip['staff']; staff0 = basis(g['up'], g['front']).inverted(); l = grip['l']; info = {}
    home = Vector(g['at']); own = rig.data.bones['weapon_r'].matrix_local.to_3x3(); wood = [staff0 @ (v.co - home) for v in mesh.data.vertices if part[v.index] == 1]          # the staff, seen from the right hand
    for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'

    def body():
        m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); return co.reshape(-1, 3)

    def limb(a, target, la, lb, pole):
        """Two bones from a to the target, bending towards pole: middle joint, end, hinge."""
        v = target - a; n = min(max(v.length, abs(la - lb) + .01), (la + lb) * .9985); v.normalize(); q = (pole - v * pole.dot(v)).normalized()
        c = (la * la + n * n - lb * lb) / (2 * la * n); k = a + v * la * c + q * la * math.sqrt(max(1 - c * c, 0)); return k, a + v * n, q.cross(v)

    def legs(R, P, s, ank, pole):
        a = P['thigh' + s]; k, e, hinge = limb(a, ank, *((H[y + s] - H[x + s]).length for x, y in (('thigh', 'calf'), ('calf', 'foot'))), pole)
        for b, ch, d in (('thigh', 'calf', k - a), ('calf', 'foot', e - k)):
            r = (H[ch + s] - H[b + s]).normalized(); R[b + s] = basis(d, hinge) @ basis(r, W(1, 0, 0).cross(r)).transposed()

    def arm(R, P, s, hand, point, goal, pole):
        """The hand turned as given, its point at the goal; the forearm takes most of the twist. How far it is out of reach, and the bend of the wrist."""
        u, f, h = 'upperarm' + s, 'lowerarm' + s, 'hand' + s; a, b = H[f] - H[u], H[h] - H[f]; to = goal - hand @ (Vector(point) - H[h])
        k, e, _ = limb(P[u], to, a.length, b.length, pole); du, df = k - P[u], e - k; hinge = du.cross(df).normalized(); s0 = Vector((0, 0, 1 if s == '_r' else -1))
        fore = basis(df, hinge) @ basis(b, s0).inverted(); q = (hand @ fore.inverted()).to_quaternion(); x = df.normalized(); tw = 2 * math.atan2(Vector((q.x, q.y, q.z)).dot(x), q.w); tw = (tw + math.pi) % (2 * math.pi) - math.pi
        R[u] = Matrix.Rotation(tw * .15, 3, du.normalized()) @ basis(du, hinge) @ basis(a, s0).inverted(); R[f] = Matrix.Rotation(tw * .6, 3, x) @ fore; R[h] = hand
        return (to - e).length, math.degrees((hand @ b).angle(df))

    for name, clip in CLIPS.items():
        keys = {k: {**REST, **v} for k, v in clip['keys'].items()}; xs = sorted(keys); last = xs[-1]; source, soles, lifts, prev, worst = clip.get('mocap'), {}, {}, {}, {}
        act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act
        aimed = path(keys, xs, lambda k: basis(W(*k['up']), W(*k['rune']))); palms = path(keys, xs, lambda k: basis(W(*k['up']), W(*k['palm'])))
        free = {b: path(keys, xs, lambda k, c=c: basis(W(*k[c]), W(*k['lt'])) @ basis(W(0, 1, 0), W(1, 0, 0)).transposed()) for b, c in (('upperarm_l', 'lu'), ('lowerarm_l', 'lf'))}
        fallen = {b: path(keys, xs, lambda k, c=c: basis(W(*k[c]), W(*k['rt'])) @ basis(W(0, -1, 0), W(1, 0, 0)).transposed()) for b, c in (('upperarm_r', 'ru'), ('lowerarm_r', 'rf'))}
        wrist = lambda m: m['upperarm_r'] @ (H['lowerarm_r'] - H['upperarm_r']) + m['lowerarm_r'] @ (H['hand_r'] - H['lowerarm_r'])      # the captured one, seen from the shoulder
        middle = sum((wrist(source(f)[0]) for f in range(1, last)), Vector()) / (last - 1) if source else None

        def solve(f, lift=0):
            k = {c: [curve(xs, [keys[x][c][i] for x in xs], f) for i in range(len(REST[c]))] for c in REST}; m, move = source(f) if source else ({}, {})
            have = 1 if m else 0
            to = lambda b: R.__setitem__(b, R[b].to_quaternion().slerp(m[b], have).to_matrix()) if m else None
            R, P = {'root': Matrix.Identity(3)}, {}; put = lambda b: P.__setitem__(b, P[par[b]] + R[par[b]] @ (H[b] - H[par[b]]))
            P['pelvis'] = H['pelvis'] + W(*k['pelvis']).lerp(move.get('pelvis', Vector()), have) + Vector((0, 0, lift)); R['pelvis'] = turn(*k['hips'])
            for i, b in enumerate(MIDDLE[1:4]): R[b] = turn(*(h + c * (i + 1) / 3 for h, c in zip(k['hips'], k['chest'])))
            R['head'] = turn(*k['head']); R['neck_01'] = R['spine_03'].to_quaternion().slerp(R['head'].to_quaternion(), .5).to_matrix()
            for b in MIDDLE: to(b)
            for b in MIDDLE[1:]: put(b)
            for (s, o), forth, up in zip(SIDES, k['shoulders'][:2], k['shoulders'][2:]):
                R['clavicle' + s] = R['spine_03'] @ Matrix.Rotation(math.radians(-o * forth), 3, 'Z') @ Matrix.Rotation(math.radians(-o * up), 3, 'Y'); to('clavicle' + s)
                put('clavicle' + s); put('upperarm' + s); put('thigh' + s)
                fa, fl, fu, fp = k['foot' + s]; w = math.radians(FOOT_OUT * o)
                pole = Matrix.Rotation(math.radians(k['hips'][0] * .5), 3, 'Z') @ W(math.cos(w), math.sin(w), 0); ank = W(fa, fl, fu)
                if clip.get('limp'): pole = pole.lerp(R['pelvis'] @ W(1, .15 * o, 0), smooth(-fp / 30))      # off the ground the knees point where his belly does
                if m: pole = pole.lerp(m['thigh' + s] @ W(1, 0, 0), have); ank = ank.lerp(H['foot' + s] + move['foot' + s] + Vector((0, 0, soles.get((f, s), 0))), have)
                legs(R, P, s, ank, pole)
                for b, a in (('foot', fp), ('ball', min(fp, 0))): R[b + s] = Matrix.Rotation(w, 3, 'Z') @ Matrix.Rotation(math.radians(a), 3, 'X'); to(b + s)
            # right arm: the hand is fixed to the staff
            hold, piece = W(*k['hold']), aimed(f)
            if m:                                                              # rides on the chest, with some of the captured swing
                y = R['spine_03'] @ W(1, 0, 0); yaw = math.atan2(y.x, -y.y); hold = P['spine_03'] + Matrix.Rotation(.6 * yaw, 3, 'Z') @ (hold - H['spine_03']) + (wrist(m) - middle) * clip['swing']; piece = Matrix.Rotation(.35 * yaw, 3, 'Z') @ piece
            low = min((piece @ v).z for v in wood) + hold.z; touch = min(max(k['floor'][0], 0), 1)
            hold.z += -low * touch if low > 0 else -low                     # on the ground when asked, never in it
            miss = arm(R, P, '_r', piece @ staff0, g['at'], hold, W(*k['er'])); left = min(max(k['left'][0], 0), 1); loose = min(max(k['loose'][0], 0), 1)
            if loose:                                                            # the arm goes its own way
                for b, t in fallen.items(): R[b] = R[b].to_quaternion().slerp(t(f).to_quaternion(), loose).to_matrix()
                R['hand_r'] = R['hand_r'].to_quaternion().slerp(R['lowerarm_r'].to_quaternion(), loose).to_matrix()
            if m: R.update({b: m[b].to_matrix() for b in ('upperarm_l', 'lowerarm_l')}); R['hand_l'] = m['lowerarm_l'].slerp(m['hand_l'], .4).to_matrix()
            else: R.update({b: t(f) for b, t in free.items()}); R['hand_l'] = R['lowerarm_l']
            if left:                                                             # thumb to the head of the staff
                U = piece.col[0].copy(); held = {}; hand = basis(U, palms(f).col[1]) @ basis(l['along'], (0, 0, -1)).inverted()
                far = arm(held, P, '_l', hand, l['at'], hold + U * k['slide'][0], W(*k['el']))
                for b in held: R[b] = R[b].to_quaternion().slerp(held[b].to_quaternion(), left).to_matrix()
                if left == 1: worst['l'] = max(worst.get('l', (0, 0)), (far[0], f)); worst['wl'] = max(worst.get('wl', (0, 0)), (far[1], f))
            if not loose: worst['r'] = max(worst.get('r', (0, 0)), (miss[0], f)); worst['wr'] = max(worst.get('wr', (0, 0)), (miss[1], f))
            for b in BONES:
                n, pa = b['name'], b['parent']; p = rig.pose.bones[n]
                q = (rest[n].inverted() @ (R[pa].inverted() if pa else Matrix.Identity(3)) @ R[n] @ rest[n]).to_quaternion()
                if n in prev and q.dot(prev[n]) < 0: q.negate()
                prev[n] = q; p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=f)
            grip_at = P['upperarm_r'] + R['upperarm_r'] @ (H['lowerarm_r'] - H['upperarm_r']) + R['lowerarm_r'] @ (H['hand_r'] - H['lowerarm_r']) + R['hand_r'] @ (home - H['hand_r'])
            p = rig.pose.bones['weapon_r']; q = (own.inverted() @ R['hand_r'].inverted() @ (piece @ staff0) @ own).to_quaternion(); at = own.inverted() @ R['hand_r'].inverted() @ (hold - grip_at)
            if not loose: q, at = Quaternion(), Vector()                         # fixed in the hand
            if 'weapon_r' in prev and q.dot(prev['weapon_r']) < 0: q.negate()
            prev['weapon_r'] = q; p.rotation_quaternion = q; p.location = at; p.keyframe_insert('rotation_quaternion', frame=f); p.keyframe_insert('location', frame=f)
            p = rig.pose.bones['pelvis']; p.location = rest['pelvis'].inverted() @ (P['pelvis'] - H['pelvis']); p.keyframe_insert('location', frame=f)

        if source:                                                               # soles on the ground: down when that foot carries him, never below
            low, feet = {}, {}
            for f in range(1, last + 1):
                solve(f); sc.frame_set(f); co = body()
                for s, _ in SIDES: feet[f, s] = co[sole[s]]; low[f, s] = co[sole[s], 2].min()
            soles.update(plant(low, feet, last, clip['loop'], source.stride, clip.get('grip', .35)))
        worst.clear()
        for f in range(1, last + 1):
            solve(f)
            if 'settle' not in clip: continue
            for _ in range(3):                                                   # he comes to rest on the ground, never in it
                w = min(max((f - clip['settle'] + 3) / 3, 0), 1); low = body()[trunk, 2].min()
                if w or low < 0: lifts[f] = lifts.get(f, 0) - low * (w if low > 0 else 1)
                solve(f, lifts.get(f, 0))
        print('CLIP', name, last, {k: (round(v[0], 3), v[1]) for k, v in worst.items()})
        n = {'w': 16, 'f': 16, 'a': 16, 'd': 16, 'stand': 1, 'own': 0}[clip['source']]
        info[name] = dict(frames=[1, last], fps=FPS, loop=clip['loop'], wbc2=clip['source'], wbc2Frames=[1 + round(i * (last - 1) / (n if clip['loop'] else n - 1)) for i in range(n)])
        if source: info[name]['motion'] = [d['credit'] for d in source.d]
        if source and clip['loop']: info[name]['strideMetres'] = round(source.stride, 3)
        if 'release' in clip: info[name]['events'] = {'release': clip['release']}
    rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_start, sc.frame_end = 1, info['Idle']['frames'][1] - 1; sc.frame_set(1)
    json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'runelord-clips.blend'), compress=True)


main()
