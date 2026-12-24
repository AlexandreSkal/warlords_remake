"""Key the clips of the RuneLord after the WBC2 unit ADOX (T216).

blender -b --python-exit-code 1 -P make_clips.py -- <dir with runelord.blend and grip.json of rig/body> <out dir>
Walk, Jog and Death take body, legs and left arm from motion capture; the other clips are
tables of key poses, numbered in frames. Everything between is interpolated and the
limbs are solved with IK on every frame.

Space: (forward, left, up) in metres, unit in place at the origin. Degrees:
  pelvis    offset from rest; hips, chest: (yaw, pitch, roll); yaw + turns to the
            left (right shoulder forward), pitch + leans forward; chest adds to hips
  head      (yaw, pitch, roll) in the world
  foot_*    ankle position and pitch (+ = toes down)
  hold      the right hand on the staff, in the world; from the right shoulder in a clip with `shoulder`
  up, rune  where the head of the staff points and where its rune looks (the forearm side of the fist)
  er, el    where the elbows point
  left      0 = left arm free along lu (upper arm) and lf (forearm), its thumb towards lt, 1 = hand on the staff
  slide     how far above the right hand the left one is; palm: where the left palm looks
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
FOOT = .8154                                                                      # from the right hand down to the end of the staff
REST = dict(pelvis=(0, 0, -.012), hips=(0, 0, 0), chest=(0, 3, 0), head=(0, 1, 0), foot_l=(.02, .180, ANKLE, 0), foot_r=(-.05, -.180, ANKLE, 0),
            hold=(.17, -.435, .815), up=(.02, -.03, 1), rune=(1, 0, 0), er=(-.5, -.6, -.7), el=(0, .8, -.6), left=(0,), slide=(.123,), palm=(-.41, .22, .87),
            lu=(-.04, .46, -.89), lf=(.24, .20, -.95), lt=(1, 0, 0), floor=(1,), shoulders=(0, 0, 0, 0))


def heel(forward, left, pitch):
    """Ankle of a planted foot whose heel lifts: the ball of the foot stays where it is."""
    a = math.radians(pitch); return forward + .117 - (.117 * math.cos(a) - .067 * math.sin(a)), left, ANKLE - .067 + .117 * math.sin(a) + .067 * math.cos(a), pitch


# Captured with the head level (T196): the calm, upright walk of the Dwarf Runner, a slow heavy run at his balance speed, the fall of the Dwarf Infantry
WALK = Mocap(LEG, 'proud-walk', 'swing-shoulders-walk', mix=.3, frames=26, reach=1.05, lift=1.3, head=3, open=12)
JOG = Mocap(LEG, 'swing-shoulders-run', frames=16, reach=1.0, lift=1.1, head=5, open=14)
FALL = Mocap(LEG, 'fall-back', times=[(f, f - 1) for f in range(1, 43)] + [(50, 58), (53, 58)])   # (frame, captured frame): as captured, then he lies still sooner
# Sheet w: the staff low at his side in one hand, its head ahead and a little up
SIDE = dict(hold=(.10, -.40, .74), up=(.93, .10, .34), rune=(.30, -.35, -.88), er=(-.8, -.6, -.2), floor=(0,))
# Sheet f: knees bent, leaning forward, both hands push the staff at the enemy
CAST = dict(pelvis=(.03, 0, -.085), hips=(-6, 9, 0), chest=(-26, 12, 0), head=(-3, 6, 0), foot_l=(.15, .185, ANKLE, 0), foot_r=heel(-.05, -.185, 8),
            hold=(.27, -.245, .82), up=(1, .17, .42), rune=(.33, .12, -.92), er=(-.5, -.8, .1), left=(1,), palm=(-.41, .22, .87), el=(-.2, .8, -.8), floor=(0,), shoulders=(38, 6, 0, 0))
THRUST = {**CAST, 'pelvis': (.075, 0, -.105), 'hips': (-6, 12, 0), 'chest': (-24, 14, 0), 'hold': (.365, -.245, .835), 'up': (1, .17, .36), 'foot_r': heel(-.05, -.185, 14), 'shoulders': (42, 14, 0, 0)}
# Sheet a: bent over the head of the staff, he scratches a rune in the ground
DRAW = dict(pelvis=(-.02, 0, -.050), hips=(2, 12, 0), chest=(8, 20, 0), head=(4, 30, 0), hold=(.27, -.33, .74), up=(.62, .22, -.74), rune=(.72, -.42, .50), er=(-.35, -.65, -.8), floor=(1,),
            lu=(-.20, .50, -.84), lf=(.35, .10, -.93), shoulders=(0, 10, 0, 0))
stroke = lambda f, l, **k: {**DRAW, 'up': (f, l, -.74), 'hold': (.27 + (f - .62) * .30, -.33 + (l - .22) * .30, .74), **k}
# On his back, the arm thrown out, the staff beside him with its head past his own, as in sheet d
DOWN = dict(hold=(-.03, -.40, -.02), up=(-1, -.10, .125), rune=(.05, -.80, -.58), er=(-.8, 0, -.35), floor=(1,), lu=(-.22, .94, -.26), lf=(-.05, .98, -.10), lt=(-1, 0, .2))
CLIPS = {
    # Slowed down he walks calmly and leans on the staff: it stands on the ground while the left foot carries him.
    'Walk': dict(loop=True, source='own', mocap=WALK, stick=True, keys={1: {}, WALK.frames + 1: {}}),
    # The second way to move, at his balance speed (T189), the staff as in sheet w.
    'Jog': dict(loop=True, source='w', mocap=JOG, swing=.35, grip=.25, keys={1: SIDE, JOG.frames + 1: SIDE}),
    # Standing: WBC2 holds one frame; ours breathes, the staff stands on the ground.
    'Idle': dict(loop=True, source='stand', keys={
        1: {}, 33: dict(pelvis=(0, .006, -.018), chest=(0, 5, 0), head=(0, 0, 0), lu=(-.03, .49, -.88), lf=(.26, .22, -.94), shoulders=(0, 0, 1.5, 1.5)), 65: {}}),
    # Sheet f: takes the staff in both hands, sinks and points it at the enemy, holds it while the spell leaves, stands up again.
    'Attack': dict(loop=False, source='f', release=19, keys={
        1: {},
        6: dict(pelvis=(-.03, 0, -.020), hips=(-3, -2, 0), chest=(-12, -5, 0), head=(-2, -6, 0), hold=(.22, -.39, .97), up=(-.10, -.02, 1), rune=(1, 0, .1), er=(-.4, -.8, -.5), floor=(0,), lu=(.30, .52, -.80), lf=(.62, -.50, .20), lt=(0, 0, 1), shoulders=(14, 4, 0, 6)),
        9: dict(pelvis=(-.01, 0, -.050), hips=(-5, 3, 0), chest=(-21, 3, 0), head=(-3, 1, 0), foot_l=(.10, .184, .120, -5), hold=(.25, -.29, .95), up=(.55, .10, .84), rune=(.80, .02, -.52), er=(-.4, -.8, -.3), left=(.55,), el=(-.1, .8, -.7), floor=(0,), lu=(.42, .50, -.72), lf=(.70, -.62, .10), lt=(0, 0, 1), shoulders=(28, 5, 0, 4)),
        13: CAST, 16: {**CAST, 'pelvis': (.02, 0, -.095), 'hold': (.255, -.245, .815), 'up': (1, .17, .45)},
        19: THRUST,
        21: {**THRUST, 'pelvis': (.055, 0, -.095), 'chest': (-26, 9, 0), 'head': (-3, 2, 0), 'hold': (.330, -.25, .855), 'up': (1, .18, .52)},
        24: {**THRUST, 'pelvis': (.070, 0, -.102), 'hold': (.357, -.247, .835), 'up': (1, .17, .38)},
        28: {**THRUST, 'pelvis': (.060, 0, -.098), 'hold': (.350, -.247, .83), 'up': (1, .17, .38)},
        33: dict(pelvis=(.02, 0, -.040), hips=(-3, 4, 0), chest=(-15, 6, 0), head=(-2, 4, 0), foot_l=(.10, .184, .120, -4), hold=(.26, -.31, .90), up=(.60, .08, .80), rune=(.80, .02, -.52), er=(-.4, -.8, -.3), left=(.45,), el=(-.1, .8, -.7), floor=(0,), lu=(.36, .50, -.76), lf=(.70, -.50, -.10), lt=(0, 0, 1), shoulders=(22, 4, 0, 2)),
        37: dict(pelvis=(0, 0, -.018), chest=(-4, 4, 0), head=(0, 2, 0), hold=(.19, -.41, .86), up=(.12, -.02, 1), floor=(0,), lu=(.08, .48, -.87), lf=(.45, 0, -.80), shoulders=(4, 0, 0, 0)),
        42: {}}),
    # Sheet a: now and then he draws his own rune in the ground, a peak over a course of stone, and looks at it.
    'IdleRune': dict(loop=False, source='a', keys={
        1: {},
        7: dict(hips=(1, 3, 0), chest=(3, 6, 0), head=(2, 10, 0), hold=(.22, -.40, .92), up=(.62, .06, .70), rune=(.62, -.60, -.25), er=(-.45, -.7, -.7), floor=(0,)),
        13: dict(pelvis=(-.01, 0, -.035), hips=(2, 8, 0), chest=(6, 13, 0), head=(3, 22, 0), hold=(.27, -.36, .84), up=(.88, .12, -.22), rune=(.36, -.60, .72), er=(-.35, -.65, -.8), floor=(0,), shoulders=(0, 6, 0, 0)),
        20: stroke(.48, .06), 28: stroke(.74, .22, head=(6, 27, 0)), 36: stroke(.48, .40, head=(9, 30, 0), chest=(11, 20, 0)),
        41: stroke(.40, .38, floor=(1,), head=(8, 32, 0), chest=(11, 21, 0)), 51: stroke(.40, .06, head=(3, 32, 0), chest=(5, 21, 0)),
        59: dict(pelvis=(-.01, 0, -.025), hips=(1, 5, 0), chest=(4, 10, 0), head=(3, 26, 0), hold=(.26, -.37, .86), up=(.88, .11, -.18), rune=(.36, -.52, .80), er=(-.35, -.65, -.8), floor=(0,), shoulders=(0, 4, 0, 0)),
        66: dict(chest=(2, 5, 0), head=(2, 18, 0), hold=(.22, -.40, .92), up=(.62, .04, .70), rune=(.62, -.60, -.25), er=(-.45, -.7, -.7), floor=(0,)),
        74: {}}),
    # Sheet d: thrown on his back, as captured. In WBC2 the staff flies off; here it is part of the mesh and falls beside him in his hand.
    'Death': dict(loop=False, source='d', mocap=FALL, ease=7, settle=25, shoulder=True, keys={
        1: {},
        6: dict(hold=(.24, -.28, -.02), up=(.18, -.06, 1), rune=(1, -.15, -.15), floor=(0,), lu=(.35, .72, -.50), lf=(.62, .30, .40), lt=(-.5, 0, 1)),
        12: dict(hold=(.22, -.34, .02), up=(-.05, -.12, 1), rune=(.92, -.40, 0), floor=(0,), lu=(.30, .80, -.40), lf=(.60, .45, .30), lt=(-.4, 0, 1)),
        18: dict(hold=(.14, -.36, .08), up=(-.50, -.15, .85), rune=(.60, -.75, .15), floor=(0,), lu=(.30, .90, .10), lf=(.35, .70, .55), lt=(-.9, 0, .4)),
        23: dict(hold=(.04, -.39, .08), up=(-.92, -.12, .36), rune=(.22, -.85, -.35), floor=(0,), lu=(.05, .95, .15), lf=(.05, .90, .40), lt=(-1, 0, .2)),
        27: DOWN, 53: DOWN}),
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
    wood = [staff0 @ (v.co - Vector(g['at'])) for v in mesh.data.vertices if part[v.index] == 1]          # the staff, seen from the right hand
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
        wrist = lambda m: m['upperarm_r'] @ (H['lowerarm_r'] - H['upperarm_r']) + m['lowerarm_r'] @ (H['hand_r'] - H['lowerarm_r'])      # the captured one, seen from the shoulder
        middle = sum((wrist(source(f)[0]) for f in range(1, last)), Vector()) / (last - 1) if source else None
        ahead = max(range(1, last), key=lambda f: -source(f)[1]['foot_l'].y) if clip.get('stick') else 0     # the left foot lands: so does the staff

        def stick(f):
            """The staff as a walking stick: its foot goes with the ground, then swings ahead. Point of the hand and turn of the staff."""
            on = .56; p = ((f - ahead - .5) / (last - 1)) % 1; go = source.stride * on; lift = 0
            if p < on: x = go * (.5 - p / on)
            else:                                                                # leaves and lands with the speed of the ground
                t = (p - on) / (1 - on); m = -source.stride * (1 - on); x = (2 * t ** 3 - 3 * t * t + 1) * -go / 2 + (t ** 3 - 2 * t * t + t) * m + (3 * t * t - 2 * t ** 3) * go / 2 + (t ** 3 - t * t) * m; lift = .075 * math.sin(math.pi * t) ** 2
            foot = Vector((.15 + x, -.405, lift)); hf, hl = .155 + .30 * x, -.425
            hand = Vector((hf, hl, lift + math.sqrt(FOOT ** 2 - (hf - foot.x) ** 2 - (hl - foot.y) ** 2)))
            return W(*hand), basis(W(*(hand - foot)), W(1, 0, 0))

        def solve(f, lift=0):
            k = {c: [curve(xs, [keys[x][c][i] for x in xs], f) for i in range(len(REST[c]))] for c in REST}; m, move = source(f) if source else ({}, {})
            have = 0 if not m else smooth((f - 1) / clip['ease']) if 'ease' in clip else 1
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
                if m: pole = pole.lerp(m['thigh' + s] @ W(1, 0, 0), have); ank = ank.lerp(H['foot' + s] + move['foot' + s] + Vector((0, 0, soles.get((f, s), 0))), have)
                legs(R, P, s, ank, pole)
                for b, a in (('foot', fp), ('ball', 0)): R[b + s] = Matrix.Rotation(w, 3, 'Z') @ Matrix.Rotation(math.radians(a), 3, 'X'); to(b + s)
            # right arm: the hand is fixed to the staff
            hold, piece = W(*k['hold']), aimed(f)
            if clip.get('stick'): hold, piece = stick(f)
            elif clip.get('shoulder'): hold = W(*REST['hold']).lerp(P['upperarm_r'] + (hold if f >= xs[1] else W(*keys[xs[1]]['hold'])), smooth((f - 1) / (xs[1] - 1)))
            elif m:                                                              # rides on the chest, with some of the captured swing
                y = R['spine_03'] @ W(1, 0, 0); yaw = math.atan2(y.x, -y.y); hold = P['spine_03'] + Matrix.Rotation(.6 * yaw, 3, 'Z') @ (hold - H['spine_03']) + (wrist(m) - middle) * clip['swing']; piece = Matrix.Rotation(.35 * yaw, 3, 'Z') @ piece
            low = min((piece @ v).z for v in wood) + hold.z; touch = min(max(k['floor'][0], 0), 1)
            if not clip.get('stick'): hold.z += -low * touch if low > 0 else -low                     # on the ground when asked, never in it
            miss = arm(R, P, '_r', piece @ staff0, g['at'], hold, W(*k['er'])); left = min(max(k['left'][0], 0), 1)
            if m and not clip.get('shoulder'): R.update({b: m[b].to_matrix() for b in ('upperarm_l', 'lowerarm_l')}); R['hand_l'] = m['lowerarm_l'].slerp(m['hand_l'], .4).to_matrix()
            else: R.update({b: t(f) for b, t in free.items()}); R['hand_l'] = R['lowerarm_l']
            if left:                                                             # thumb to the head of the staff
                U = piece.col[0].copy(); held = {}; hand = basis(U, palms(f).col[1]) @ basis(l['along'], (0, 0, -1)).inverted()
                far = arm(held, P, '_l', hand, l['at'], hold + U * k['slide'][0], W(*k['el']))
                for b in held: R[b] = R[b].to_quaternion().slerp(held[b].to_quaternion(), left).to_matrix()
                if left == 1: worst['l'] = max(worst.get('l', (0, 0)), (far[0], f)); worst['wl'] = max(worst.get('wl', (0, 0)), (far[1], f))
            worst['r'] = max(worst.get('r', (0, 0)), (miss[0], f)); worst['wr'] = max(worst.get('wr', (0, 0)), (miss[1], f))
            for b in BONES:
                n, pa = b['name'], b['parent']; p = rig.pose.bones[n]
                q = (rest[n].inverted() @ (R[pa].inverted() if pa else Matrix.Identity(3)) @ R[n] @ rest[n]).to_quaternion()
                if n in prev and q.dot(prev[n]) < 0: q.negate()
                prev[n] = q; p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=f)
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
