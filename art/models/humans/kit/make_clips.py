"""Key the clips of a Human with a long piece in his hands (T607). The engine is that of the RuneLord (T216, T218).

blender -b --python-exit-code 1 -P make_clips.py -- <unit> <dir with <unit>.blend and grip.json> <out dir> [only=Walk,Run]
The keys are in ../<unit>/animation/keys.py: REST, CLIPS, LEG, ANKLE and FOOT_OUT.
Captured clips take body and legs from motion capture; with left=1 both hands stay on the piece.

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
  Main hand: `hand` in unit.py, r if not there; er, ru, rf, rt belong to it and el, lu, lf, lt to the other one.
  draw, nock, arrow, tip   (a bow) how far behind the bow the other hand is; 1 = the string is in it; 1 = the arrow is in it,
            else in the quiver; where the arrow points before it lies on the bow
  drop      (clip) lowers the hips of a captured walk, so that the straight leg still reaches the ground
  reach     (clip) 1 = the hips never go higher than both legs reach the ground: no foot is pulled up by a breath (T679)
  go        (clip) (from, to, metres): the hips go that much further forward than captured, so that a body falls over feet that stay (T679)
  late      (clip) (from, to): from the first of these frames the piece is loose, the arm stays as it held it, and by the second it goes as captured (T679)
  bend      how far left and right hand are bent back, in degrees (palms ahead when a mage pushes)
  Without a piece both arms are free: lu, lf, lt and ru, rf, rt.
  hold2, up2, rune2, loose2   (`other` in unit.py) the same for what the other hand holds; its elbow is el, its loose arm lu, lf, lt
  burst     (clip) after this frame nothing of him is left: he is far under the ground (a Titan)
  gone      (clip) from frame a to frame b his hand is empty, the piece flies (T638)
  floor     1 = the staff touches the ground with its lowest point
  In a captured clip (T648):
  ride      1 = hold goes with the chest, 0 = it stays where it is in the world (a spear on the ground); ride2 for hold2
  trace     1 = the hand with the piece goes where the captured hand goes, hold no longer counts; up and rune still turn the piece. trace2: the other piece
  own       1 = the piece turns as the captured hand does, up and rune no longer count (a captured blow with a sword, T668)
  own2      1 = the other piece turns as the captured hand does, up2 and rune2 no longer count
  turn      1 = hold, up and rune are seen from his chest and turn with it, for a blow in which he spins round
  other     (clip) keys of its own for the other piece, at other frames than those of the first
  splay     (clip) (from, to, share) or (from, to, left, right): lying on his face the knees turn out to the sides, or they prop his belly off the ground (T669)
  steps     (clip) {'_l': [(from, to), ...], '_r': ...}: the frames in which a foot stands: its ball stays on one spot, also when the heel
            comes up. Between two of them it is lifted over (`lift` metres, .10), after the last one it goes as captured; so no foot slides (T669)
  nod       (clip) [(frame, degrees), ...]: the head bends that much further to the chest than the captured one, the neck half of it (T669)
  lay       (clip) (from, to, metres): lying on his face his feet go that much further back, for the same reason, and feet, elbows and hands come down to the ground (T673);
            a fourth value: how far the feet come down, .09 (T703)
  thick     (clip) with `lay`: (elbows, left wrist, right wrist), how high they lie over the ground, for arms thicker than .11 (T679)
  lock      (clip) the standing foot of a run stays on its spot of the ground
  toes      (clip) share of the captured bend of the toes, for a push-off that snaps (T669)
  over      (clip) pelvis, hips, chest, head and feet of the keys are added to the captured body, as far as they differ from REST: a mage who
            sinks and leans into his spell while he goes on breathing, one foot a step ahead (T680)
  spread    degrees the captured arms go further from the trunk (left, right)
  arms      (left, right) 1 = the captured arm goes along lu and lf, ru and rf instead, to lie on the ground (T669)
  loose     the arm goes as captured, not along ru and rf
  round     1 = the elbow of the other arm points as captured and its hand turns round the shaft by itself, as its forearm comes
  easy      1 = the piece rolls in the fist until the wrist is straight on its forearm, rune no longer counts, and with both hands on it
            hold comes nearer until the other arm reaches it: a swing with two hands (T727)
  slip      metres the shaft slides up through the fist, for a longer reach and a shorter end behind the hand (T727)
  drag      1 = the piece tips in the hand until its lowest point lies on the ground; the hand stays where it is (T727)
  both      (clip) (from, to): a blow with two hands on the piece in front of his chest, where the trunk makes the way and the arms hardly move (T727): the elbows
            (er, el) turn with the chest like hold and up do by `turn`, `shoulders` are added to the captured ones, and nothing stops at a key on its way.
            With `loop` the hands stay on it and the curves go on over the seam: blow after blow.
            From the first to the second frame the other hand is on the piece; before and after it comes and goes. calm: frames over which the roll of the hands is smoothed
  flow      (clip) the curves go on through every key instead of stopping where they turn, and over the seam of a loop (T727)
  calm      (clip) also for one hand with `easy` in every key: frames over which its roll is smoothed, so that it never turns over at once (T727)
  part      (clip) (clip, from, to): a part of another clip as a clip of its own
  row       (clip) [(clip, fade), ...]: clips one after the other, each faded in over the last frames of the one before, to look at what the game does (T727)
  clear     (clip) with `easy`: metres that hand and forearm keep from the middle of his trunk, for a belly as broad as a barrel (T727)
  shoulders left forward, right forward, left up, right up
"""
import json, math, os, runpy, sys
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../../../pipeline/tools')]
from captured import Take, curve, plant, through
from humanoid_rig import BONES
sys.path.insert(0, HERE)
import hang

unit, src, out, *more = sys.argv[sys.argv.index('--') + 1:]; only = [n for a in more if a.startswith('only=') for n in a[5:].split(',')]
U = runpy.run_path(os.path.join(os.environ.get('KIT_UNITS', os.path.join(HERE, '..')), unit, 'rig/unit.py'))['U']; C = runpy.run_path(os.path.join(os.environ.get('KIT_UNITS', os.path.join(HERE, '..')), unit, 'animation/keys.py'))
FPS, FOOT_OUT, ANKLE, LEG, REST, CLIPS = 24, C['FOOT_OUT'], C['ANKLE'], C['LEG'], {'ride': (1,), 'trace': (0,), 'ride2': (1,), 'trace2': (0,), 'own2': (0,), 'own': (0,), 'spread': (0, 0), 'arms': (0, 0), 'round': (0,), 'easy': (0,), 'slip': (0,), 'drag': (0,), 'turn': (0,), 'draw': (0,), 'nock': (0,), 'arrow': (0,), 'tip': (1, 0, 0), 'bend': (0, 0), 'loose2': (0,), 'hold2': (0, 0, 0), 'up2': (0, 0, 1), 'rune2': (1, 0, 0), **({} if U.get('piece') else dict(hold=(.3, -.3, 1), up=(0, 0, 1), rune=(1, 0, 0), er=(0, -1, 0), el=(0, 1, 0), left=(0,), slide=(0,), palm=(0, 1, 0), loose=(1,), floor=(0,))), **C['REST']}, C['CLIPS']
M, F, O, BOW = ('_l', '_r', 1, 'bow' in U) if U.get('hand') == 'l' else ('_r', '_l', -1, False)      # the hand that holds the piece, the other one, the side of the first
BARE, TWO = not U.get('piece'), bool(U.get('other'))
W = lambda f, l, u: Vector((l, -f, u))                                           # (forward, left, up) to Blender
SIDES = (('_l', 1), ('_r', -1))
SECOND = ('hold2', 'up2', 'rune2', 'loose2', 'ride2', 'trace2', 'own2') + (('el',) if TWO else ())
MIDDLE = ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head')
smooth = lambda t: (lambda t: t * t * (3 - 2 * t))(min(max(t, 0), 1))


def turn(yaw, pitch, roll=0):
    return Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(pitch), 3, 'X') @ Matrix.Rotation(math.radians(roll), 3, 'Y')


def basis(a, b):
    a = Vector(a).normalized(); b = Vector(b); b = (b - a * b.dot(a)).normalized(); return Matrix((a, b, a.cross(b))).transposed()


def lock(feet, s, step, n, locks):
    """Moves the ankle so that the point of the sole that touches goes with the ground, `step` metres a frame; what is left over goes into the swing."""
    down = [f for f in range(1, n + 1) if feet[f][:, 2].min() < .006 and feet[f % n + 1][:, 2].min() < .012]
    if not down or len(down) == n: return
    first = next(f for f in down if (f - 2) % n + 1 not in down); stand = [first]
    while stand[-1] % n + 1 in down: stand.append(stand[-1] % n + 1)
    off, run = {first: Vector()}, Vector()
    for f in stand: v = feet[f][:, 2].argmin(); go = feet[f % n + 1][v] - feet[f][v]; run = run - Vector((go[0], go[1] - step, 0)); off[f % n + 1] = run.copy()
    mean = sum(off.values(), Vector()) / len(off); off = {f: v - mean for f, v in off.items()}; a, b = off[stand[-1] % n + 1], off[first]; swing = n - len(stand)
    for i in range(1, swing): w = smooth(i / swing); off[(stand[-1] + i) % n + 1] = a.lerp(b, w)
    for f, v in off.items(): locks[f, s] = locks.get((f, s), Vector()) + v
    locks[n + 1, s] = locks[1, s]


def path(clip_keys, xs, value, curve=curve):
    """Turns along the keys, as four curves without sign jumps."""
    q = [value(clip_keys[x]).to_quaternion() for x in xs]
    for a, b in zip(q, q[1:]):
        if a.dot(b) < 0: b.negate()
    return lambda f: Quaternion([curve(xs, [k[i] for k in q], f) for i in range(4)]).normalized().to_matrix()


def main():
    os.makedirs(out, exist_ok=True); grip = json.load(open(os.path.join(src, 'grip.json')))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(src, unit + '.blend')); rig = bpy.data.objects['Armature']; mesh = bpy.data.objects[U['name']]; sc = bpy.context.scene; sc.render.fps = FPS
    rig.animation_data_clear()
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    rest = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}; H = {b.name: b.head_local.copy() for b in rig.data.bones}; par = {b['name']: b['parent'] for b in BONES}
    names = {g.index: g.name for g in mesh.vertex_groups}; part = np.array([d.value for d in mesh.data.attributes['part'].data])
    share = lambda v, *k: sum(g.weight for g in v.groups if names[g.group].startswith(k))
    trunk = np.array([part[v.index] == 0 and share(v, 'clavicle', 'upperarm', 'lowerarm', 'hand', 'calf', 'foot', 'ball') < .4 and not share(v, 'apron') for v in mesh.data.vertices])
    if 'rags' in U: trunk &= ~np.array([d.value == 3 and v.co.z < U['rags'] for v, d in zip(mesh.data.vertices, mesh.data.attributes['cloth'].data)])      # the loose points of a cloth do not hold a fallen body up (T673)
    knees = np.array([part[v.index] == 0 and share(v, 'thigh', 'calf') > .8 and v.co.z > .2 for v in mesh.data.vertices])
    if 'rags' in U: knees &= np.array([d.value != 3 for d in mesh.data.attributes['cloth'].data])
    sole = {s: np.array([share(v, 'foot' + s, 'ball' + s) > .5 for v in mesh.data.vertices]) for s, _ in SIDES}
    g = grip['staff']; staff0 = basis(g['up'], g['front']).inverted(); l = grip[F[1]]; info = {}
    home = Vector(g['at']); own = Matrix.Identity(3) if BARE else rig.data.bones['weapon' + M].matrix_local.to_3x3(); wood = [Vector()] if BARE else [staff0 @ (v.co - home) for v in mesh.data.vertices if part[v.index] == 1 and share(v, 'weapon' + M) > .5]          # the staff, seen from the right hand
    if TWO: g2 = grip['second']; second0 = basis(g2['up'], g2['front']).inverted(); home2 = Vector(g2['at']); own2 = rig.data.bones['weapon' + F].matrix_local.to_3x3(); wood2 = [second0 @ (v.co - home2) for v in mesh.data.vertices if part[v.index] == 2]
    for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'

    def body():
        m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); return co.reshape(-1, 3)

    twist, kept, ring, lap = None, {}, False, False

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
        if twist is not None: tw += 2 * math.pi * round((twist.get(s, tw) - tw) / (2 * math.pi)); twist[s] = tw          # goes on past half a turn, does not jump to the other side
        up_, low_ = (.15 * math.sin(tw), tw - .4 * math.sin(tw)) if lap else (tw * .15, tw * .6)          # blow after blow: after a whole turn nothing is left of it in the wrist and the shoulder
        R[u] = Matrix.Rotation(up_, 3, du.normalized()) @ basis(du, hinge) @ basis(a, s0).inverted(); R[f] = Matrix.Rotation(low_, 3, x) @ fore; R[h] = hand
        return (to - e).length, math.degrees((hand @ b).angle(df))

    if 'hang' in U: assert not only or only[0] == 'Idle', 'the apron needs Idle first'
    def made(name, poses, clip):
        """An action of poses that are there already: [{bone: (turn, place)}, ...]."""
        act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data.action = act; last_ = {}
        for f, pose_ in enumerate(poses, 1):
            for n, (q, at) in pose_.items():
                p = rig.pose.bones[n]; q = -q if n in last_ and q.dot(last_[n]) < 0 else q; last_[n] = q; p.rotation_quaternion = q; p.location = at
                for c in ('rotation_quaternion', 'location'): p.keyframe_insert(c, frame=f)
        info[name] = dict(frames=[1, len(poses)], fps=FPS, loop=False, wbc2=clip['source'], wbc2Frames=[1], motion=[], **({'events': {'hit': clip['hit']}} if 'hit' in clip else {})); print('CLIP', name, len(poses))

    def poses_of(name, a=1, b=None):
        rig.animation_data.action = bpy.data.actions[name]; r_ = []
        for f in range(a, (b or info[name]['frames'][1]) + 1): sc.frame_set(f); r_.append({p.name: (p.rotation_quaternion.copy(), p.location.copy()) for p in rig.pose.bones})
        return r_

    for name, clip in sorted(CLIPS.items(), key=lambda c: ('part' in c[1] or 'row' in c[1], 'hang' in U and c[0] != 'Idle')):      # an apron begins every blow as it hangs in Idle
        if only and name not in only: continue
        if 'part' in clip: made(name, poses_of(*clip['part']), clip); continue
        if 'row' in clip:                                                        # as the game plays them: from one to the next in `fade` frames, while both go on
            row = []
            for n_, fade in clip['row']:
                new = poses_of(n_); k_ = min(fade, len(row)); mix = [{b: ((lambda q0, q1: q0.slerp(q1 if q0.dot(q1) > 0 else -q1, (i + 1) / (k_ + 1)))(row[-k_ + i][b][0], new[i][b][0]), row[-k_ + i][b][1].lerp(new[i][b][1], (i + 1) / (k_ + 1))) for b in new[i]} for i in range(k_)]
                row = (row[:-k_] + mix if k_ else row[:-1]) + new[k_:] if row else new
            made(name, row, clip); continue
        keys = {k: {**REST, **v} for k, v in clip['keys'].items()}; xs = sorted(keys); last = xs[-1]; keys2 = {k: {**REST, **v} for k, v in clip.get('other', clip['keys']).items()}; xs2 = sorted(keys2); source, soles, lifts, prev, worst, locks = clip.get('mocap'), {}, {}, {}, {}, {}
        act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act
        ring = (clip.get('both') or clip.get('flow')) and clip['loop']                                  # blow after blow without an end: the curves go on over the seam
        lap = ring and clip.get('both')
        def flow(x_, y_, x, run=through if clip.get('both') or clip.get('flow') else curve):
            if not ring: return run(x_, y_, x)
            n_ = x_[-1] - x_[0]; return run([v - n_ for v in x_[:-1]] + list(x_) + [v + n_ for v in x_[1:]], list(y_[:-1]) + list(y_) + list(y_[1:]), x)
        near, raw, shafts = {}, {}, {}          # which side of a hand looks along its forearm, as wished and smoothed over the frames
        aimed = path(keys, xs, lambda k: basis(W(*k['up']), W(*k['rune'])), flow); aimed2 = path(keys2, xs2, lambda k: basis(W(*k['up2']), W(*k['rune2']))); palms = path(keys, xs, lambda k: basis(W(*k['up']), W(*k['palm'])))
        free = {b: path(keys, xs, lambda k, c=c: basis(W(*k[c]), W(*k['lt'])) @ basis(W(0, -O, 0), W(1, 0, 0)).transposed()) for b, c in (('upperarm' + F, 'lu'), ('lowerarm' + F, 'lf'))}
        fallen = {b: path(keys, xs, lambda k, c=c: basis(W(*k[c]), W(*k['rt'])) @ basis(W(0, O, 0), W(1, 0, 0)).transposed()) for b, c in (('upperarm' + M, 'ru'), ('lowerarm' + M, 'rf'))}
        wrist = lambda m, M=M: m['upperarm' + M] @ (H['lowerarm' + M] - H['upperarm' + M]) + m['lowerarm' + M] @ (H['hand' + M] - H['lowerarm' + M])      # the captured one, seen from the shoulder
        middle = sum((wrist(source(f)[0]) for f in range(1, last)), Vector()) / (last - 1) if source else None

        middle2 = sum((wrist(source(f)[0], F) for f in range(1, last)), Vector()) / (last - 1) if source else None

        pose = lambda f: (lambda t, v: {s: H['foot' + s] + v['foot' + s] + t['foot' + s] @ (H['ball' + s] - H['foot' + s]) for s, _ in SIDES})(*source(f))      # where the balls of the feet are
        home_ = lambda a, b: [1] if a == 1 else [last] if b == last else range(a, b + 1)                        # begins and ends where he stands
        stands = {s: [(a, b, sum((pose(f)[s] for f in home_(a, b)), Vector()) / len(home_(a, b))) for a, b in v] for s, v in clip.get('steps', {}).items()}

        def step(f, s, ank, foot):
            """The ankle over a ball that stands, or on its way to the next spot."""
            at = lambda n, spot: (spot - foot.to_matrix() @ (H['ball' + s] - H['foot' + s])).to_2d(); sole = lambda n: soles.get((n, s), 0); v = stands[s]
            for (a, b, spot), after in zip(v, [*v[1:], None]):
                if a <= f <= b: return Vector((*at(f, spot), ank.z))
                if after and b < f < after[0]:
                    t = (f - b) / (after[0] - b); w = smooth((t - .1) / .8); return Vector((*at(f, spot.lerp(after[2], w)), max(ank.z, ank.z - sole(f) + sole(b) * (1 - t) + sole(after[0]) * t) + clip.get('lift', .10) * 4 * t * (1 - t)))
            t = smooth((f - v[-1][1]) / 5); return Vector((*at(f, v[-1][2]).lerp(ank.to_2d(), t), ank.z))

        def solve(f, lift=0):
            nonlocal twist
            if f == 1: twist = {} if isinstance(source, Take) or clip.get('both') or clip.get('flow') else None
            k = {c: [flow(x_, [k_[x][c][i] for x in x_], f) for i in range(len(REST[c]))] for c in REST for x_, k_ in [(xs2, keys2) if c in SECOND else (xs, keys)]}; m, move = source(f) if source else ({}, {})
            have = 1 if m else 0
            to = lambda b: R.__setitem__(b, R[b].to_quaternion().slerp(m[b], have).to_matrix()) if m else None
            R, P = {'root': Matrix.Identity(3)}, {}; put = lambda b: P.__setitem__(b, P[par[b]] + R[par[b]] @ (H[b] - H[par[b]]))
            P['pelvis'] = H['pelvis'] + W(*k['pelvis']).lerp(move.get('pelvis', Vector()), have) + Vector((0, 0, lift - clip.get('drop', 0))); R['pelvis'] = turn(*k['hips'])
            if 'go' in clip: a, b, by = clip['go']; P['pelvis'] = P['pelvis'] + W(by * smooth((f - a) / (b - a)), 0, 0)
            if clip.get('reach') and m:
                for s, _ in SIDES:
                    hip = P['pelvis'] + m['pelvis'].to_matrix() @ (H['thigh' + s] - H['pelvis']); v = H['foot' + s] + move['foot' + s] + Vector((0, 0, soles.get((f, s), 0))) - hip
                    far = ((H['calf' + s] - H['thigh' + s]).length + (H['foot' + s] - H['calf' + s]).length) * .995; P['pelvis'].z -= max(-v.z - math.sqrt(max(far * far - v.x * v.x - v.y * v.y, 0)), 0) * (1 - smooth((v.to_2d().length / far - .5) / .2))
            for i, b in enumerate(MIDDLE[1:4]): R[b] = turn(*(h + c * (i + 1) / 3 for h, c in zip(k['hips'], k['chest'])))
            R['head'] = turn(*k['head']); R['neck_01'] = R['spine_03'].to_quaternion().slerp(R['head'].to_quaternion(), .5).to_matrix()
            for b in MIDDLE: to(b)
            if clip.get('over'):
                less = lambda c: [a - b for a, b in zip(k[c], REST[c])]; dh, dc = less('hips'), less('chest'); P['pelvis'] += W(*less('pelvis')); R['pelvis'] = turn(*dh) @ R['pelvis']
                for i, b in enumerate(MIDDLE[1:4]): D = turn(*(h + c * (i + 1) / 3 for h, c in zip(dh, dc))); R[b] = D @ R[b]
                N = turn(*less('head')); R['head'] = N @ R['head']; R['neck_01'] = D.to_quaternion().slerp(N.to_quaternion(), .5).to_matrix() @ R['neck_01']; m = {**m, **{b + s: D.to_quaternion() @ m[b + s] for b in ('clavicle', 'upperarm', 'lowerarm', 'hand') for s, _ in SIDES}}
            if 'nod' in clip:
                a = curve(*zip(*clip['nod']), f)
                for b, part_ in (('neck_01', .5), ('head', 1)): R[b] = Quaternion(R['spine_03'] @ Vector((1, 0, 0)), math.radians(a * part_)).to_matrix() @ R[b]
            for b in MIDDLE[1:]: put(b)
            for (s, o), forth, up in zip(SIDES, k['shoulders'][:2], k['shoulders'][2:]):
                R['clavicle' + s] = R['spine_03'] @ Matrix.Rotation(math.radians(-o * forth), 3, 'Z') @ Matrix.Rotation(math.radians(-o * up), 3, 'Y'); to('clavicle' + s)
                if clip.get('both') and m: Y_ = R['spine_03']; R['clavicle' + s] = Y_ @ Matrix.Rotation(math.radians(-o * forth), 3, 'Z') @ Matrix.Rotation(math.radians(-o * up), 3, 'Y') @ Y_.transposed() @ R['clavicle' + s]
                put('clavicle' + s); put('upperarm' + s); put('thigh' + s)
                fa, fl, fu, fp = k['foot' + s]; w = math.radians(FOOT_OUT * o)
                pole = Matrix.Rotation(math.radians(k['hips'][0] * .5), 3, 'Z') @ W(math.cos(w), math.sin(w), 0); ank = W(fa, fl, fu)
                if clip.get('limp'): pole = pole.lerp(R['pelvis'] @ W(1, .15 * o, 0), smooth(-fp / 30))      # off the ground the knees point where his belly does
                bent = m['thigh' + s] @ W(1, 0, 0) if m else None
                if isinstance(source, Take):                                     # the knee goes where the captured one goes, also when he leaps
                    shin = m['calf' + s] @ (H['foot' + s] - H['calf' + s]); knee = m['thigh' + s] @ (H['calf' + s] - H['thigh' + s]); line = (knee + shin).normalized(); bent = bent.lerp((bent * .03 + knee - line * knee.dot(line)).normalized(), source.share(f))
                if m: pole = pole.lerp(bent, have); ank = ank.lerp(H['foot' + s] + move['foot' + s] + Vector((0, 0, soles.get((f, s), 0))) + locks.get((f, s), Vector()), have)
                if clip.get('over'): a = [x - y for x, y in zip(k['foot' + s], REST['foot' + s])]; ank = ank + W(a[0], a[1], a[2] if soles else 0)
                if s in stands: ank = step(f, s, ank, m['foot' + s])
                if 'lay' in clip: a, b, w_, *deep = clip['lay']; back = ank - P['thigh' + s]; back.z = 0; low_ = smooth((f - a) / (b - a)); ank = ank + back.normalized() * w_ * low_; ank.z -= (deep or [.09])[0] * low_
                if 'splay' in clip: a, b, *w_ = clip['splay']; w_ = w_[0 if s == '_l' else -1]; pole = pole.normalized().lerp(R['pelvis'] @ W(0, o, 0), w_ * smooth((f - a) / (b - a)))
                legs(R, P, s, ank, pole)
                for b, a in (('foot', fp), ('ball', min(fp, 0))): R[b + s] = Matrix.Rotation(w, 3, 'Z') @ Matrix.Rotation(math.radians(a), 3, 'X'); to(b + s)
                if 'toes' in clip: R['ball' + s] = R['foot' + s].to_quaternion().slerp(R['ball' + s].to_quaternion(), clip['toes']).to_matrix()
            for (s, o), a in zip(SIDES, k['spread'] if m else ()):
                if a: away = Quaternion(R['spine_03'] @ W(1, 0, 0), math.radians(o * a)); m.update({b + s: away @ m[b + s] for b in ('upperarm', 'lowerarm', 'hand')})
            for (s, _), a in zip(SIDES, k['arms'] if m else ()):
                a = min(max(a, 0), 1)                                            # a flowing curve goes a little beyond its keys
                if a: ways = free if s == F else fallen; m.update({b + s: m[b + s].slerp(ways[b + s](f).to_quaternion(), a) for b in ('upperarm', 'lowerarm')}); m['hand' + s] = m['hand' + s].slerp(m['lowerarm' + s], a)
            # right arm: the hand is fixed to the staff
            hold, piece = W(*k['hold']), aimed(f)
            if m:                                                              # rides on the chest, with some of the captured swing
                y = R['spine_03'] @ W(1, 0, 0); yaw = math.atan2(y.x, -y.y); hold = hold.lerp(P['spine_03'] + Matrix.Rotation((.6 + .4 * k['turn'][0]) * yaw, 3, 'Z') @ (hold - H['spine_03']) + (wrist(m) - middle) * clip.get('swing', 0), k['ride'][0]); piece = Matrix.Rotation((.35 + .65 * k['turn'][0]) * yaw * k['ride'][0] * (1 - k['trace'][0]), 3, 'Z') @ piece
                piece = piece.to_quaternion().slerp((m['hand' + M].to_matrix() @ staff0.inverted()).to_quaternion(), k['own'][0]).to_matrix()
                hold = hold.lerp(P['upperarm' + M] + wrist(m) + piece @ staff0 @ (Vector(g['at']) - H['hand' + M]), k['trace'][0])
            if clip.get('both') and m: k['er'], k['el'] = ([v.y * -1, v.x, v.z] for v in (Matrix.Rotation(yaw * k['turn'][0], 3, 'Z') @ W(*k[c]) for c in ('er', 'el')))
            elbow = lambda side, w, own: own if not w else own.normalized().lerp((m['upperarm' + side] @ (H['lowerarm' + side] - H['upperarm' + side])).normalized(), w)
            if k['easy'][0] > 0:
                keep, up_ = None if twist is None else dict(twist), piece.col[0].copy()
                for _ in range(3 if clip.get('clear') else 0):
                    mid = P['spine_02'].lerp(P['spine_03'], .5); out_ = hold - mid; out_.z = 0; ahead_ = R['spine_03'] @ W(1, 0, 0); ahead_.z = 0
                    if out_.length < clip['clear']: hold = hold + (out_ + ahead_.normalized() * .05).normalized() * (clip['clear'] - out_.length) * k['easy'][0]
                for _ in range(4):                                                   # neither arm is longer than it is
                    for s_, more_, share_ in ((F, k['slide'][0], k['left'][0]), (M, 0, 1)):
                        way = hold + up_ * more_ - P['upperarm' + s_]; far = (H['lowerarm' + s_] - H['upperarm' + s_]).length + (H['hand' + s_] - H['lowerarm' + s_]).length + .03; hold = hold - way.normalized() * max(way.length - far, 0) * min(max(share_, 0), 1) * k['easy'][0]
                for _ in range(0 if clip.get('both') else 4):
                    tried = {}; arm(tried, P, M, piece @ staff0, g['at'], hold, elbow(M, k['trace'][0] if m else 0, W(*k['er']))); fore = tried['lowerarm' + M] @ (H['hand' + M] - H['lowerarm' + M])
                    along_ = abs(up_.dot(fore.normalized())); piece = piece.to_quaternion().slerp(basis(up_, fore).to_quaternion(), min(k['easy'][0], 1) * (1 - smooth((along_ - .9) / .09))).to_matrix()          # in line with the forearm no roll is better than another
                twist = keep
                if clip.get('calm') and not clip.get('both'):                    # one hand: its roll is smoothed over the frames, surest where the shaft stands across the forearm
                    if (M, f) in near: piece = basis(up_, near[M, f])
                    else: shafts[f] = up_; raw[M, f] = piece.col[1].copy() * math.sqrt(max(1 - up_.dot(fore.normalized()) ** 2, .02))
            if clip.get('both') and m:
                back_ = Matrix.Rotation(-yaw, 3, 'Z'); up_, rune_ = piece.col[0].copy(), piece.col[1].copy(); w_ = min(max(k['easy'][0], 0), 1); keep = None if twist is None else dict(twist)
                if (M, f) in near: piece = basis(up_, back_.transposed() @ near[M, f])
                tried = {}; arm(tried, P, M, piece @ staff0, g['at'], hold, elbow(M, 0, W(*k['er']))); fore = tried['lowerarm' + M] @ (H['hand' + M] - H['lowerarm' + M]); shafts[f] = back_ @ up_; raw[M, f] = back_ @ ((fore - up_ * fore.dot(up_)) / fore.length * w_ + rune_ * (1 - w_)); twist = keep
            if k['drag'][0] > 0:
                aside_ = piece.col[0].cross(Vector((0, 0, 1))).normalized(); rest_ = piece.copy(); a_, b_ = -60., 60.          # turned down about a level line
                for _ in range(14):
                    mid_ = (a_ + b_) / 2; piece = Matrix.Rotation(math.radians(mid_), 3, aside_) @ rest_; gap = min((piece @ v).z for v in wood) + hold.z + piece.col[0].z * k['slip'][0]
                    if gap > 0: b_ = mid_
                    else: a_ = mid_
                piece = rest_.to_quaternion().slerp(piece.to_quaternion(), min(k['drag'][0], 1)).to_matrix()
            low = min((piece @ v).z for v in wood) + hold.z + piece.col[0].z * k['slip'][0]; touch = min(max(k['floor'][0], 0), 1)
            hold.z += -low * touch if low > 0 else -low                     # on the ground when asked, never in it
            miss = arm(R, P, M, piece @ staff0, g['at'], hold, elbow(M, k['trace'][0] if m else 0, W(*k['er']))); left = min(max(k['left'][0], 0), 1); loose = min(max(k['loose'][0], 0), 1)
            if loose:                                                            # the arm goes its own way
                if isinstance(source, Take):
                    was = {**R}
                    if 'late' in clip:                                          # held as it was, seen from the chest, while the piece leaves it
                        a, b = clip['late']; m = dict(m); q0 = kept.setdefault(name, {b_: (was[par[b_]].inverted() @ was[b_]).to_quaternion() for b_ in (*fallen, 'hand' + M)}) if f >= a else {}; w_ = smooth((f - a) / (b - a))
                        for b_ in fallen if q0 else (): R[b_] = R[par[b_]] @ q0[b_].slerp(m[par[b_]].inverted() @ m[b_], w_).to_matrix()
                        if q0: R['hand' + M] = R['lowerarm' + M] @ q0['hand' + M].slerp(Quaternion(), w_).to_matrix()
                    else:
                        for b in fallen: a = par[b]; R[b] = R[a] @ (was[a].inverted() @ was[b]).to_quaternion().slerp(m[a].inverted() @ m[b], loose).to_matrix()
                        R['hand' + M] = R['lowerarm' + M] @ (was['lowerarm' + M].inverted() @ was['hand' + M]).to_quaternion().slerp(Quaternion(), loose).to_matrix()
                else:
                    for b, t in fallen.items(): R[b] = R[b].to_quaternion().slerp(m[b] if m else t(f).to_quaternion(), loose).to_matrix()
                if not isinstance(source, Take): R['hand' + M] = R['hand' + M].to_quaternion().slerp(R['lowerarm' + M].to_quaternion(), loose).to_matrix()
            if m: R.update({b: m[b].to_matrix() for b in ('upperarm' + F, 'lowerarm' + F)}); R['hand' + F] = m['lowerarm' + F].slerp(m['hand' + F], .4).to_matrix()
            else: R.update({b: t(f) for b, t in free.items()}); R['hand' + F] = R['lowerarm' + F]
            if BARE:
                if m: R.update({b: m[b].to_matrix() for b in ('upperarm' + M, 'lowerarm' + M)}); R['hand' + M] = m['lowerarm' + M].slerp(m['hand' + M], .4).to_matrix()
                for (s, o), a in zip(SIDES, k['bend']): R['hand' + s] = R['hand' + s] @ Matrix.Rotation(math.radians(-o * a), 3, 'Y')
            if TWO:
                hold2, piece2 = W(*k['hold2']), aimed2(f); loose2 = min(max(k['loose2'][0], 0), 1)
                if m: y = R['spine_03'] @ W(1, 0, 0); yaw = math.atan2(y.x, -y.y); hold2 = hold2.lerp(P['spine_03'] + Matrix.Rotation(.6 * yaw, 3, 'Z') @ (hold2 - H['spine_03']) + (wrist(m, F) - middle2) * clip.get('swing2', clip.get('swing', 0)), k['ride2'][0]); piece2 = Matrix.Rotation(.35 * yaw * k['ride2'][0], 3, 'Z') @ piece2; piece2 = piece2.to_quaternion().slerp((m['lowerarm' + F].slerp(m['hand' + F], .4).to_matrix() @ second0.inverted()).to_quaternion(), k['own2'][0]).to_matrix(); hold2 = hold2.lerp(P['upperarm' + F] + wrist(m, F) + piece2 @ second0 @ (Vector(g2['at']) - H['hand' + F]), k['trace2'][0])
                low = min((piece2 @ v).z for v in wood2) + hold2.z; hold2.z += max(-low, 0); held = {}; far = arm(held, P, F, piece2 @ second0, g2['at'], hold2, elbow(F, k['trace2'][0] if m else 0, W(*k['el'])))
                for b in held: R[b] = held[b].to_quaternion().slerp(R[b].to_quaternion(), loose2).to_matrix()
                if not loose2: worst['l'] = max(worst.get('l', (0, 0)), (far[0], f)); worst['wl'] = max(worst.get('wl', (0, 0)), (far[1], f))
            share = min(max(k['round'][0], 0), 1)
            if left:                                                             # thumb to the head of the staff
                side_ = elbow(F, share if m and not clip.get('both') else 0, W(*k['el'])); up_ = piece.col[0].copy(); held = {}; hand = basis(up_, palms(f).col[1]) @ basis(l['along'], (0, 0, -1)).inverted()
                was_ = None if twist is None else dict(twist)
                far = arm(held, P, F, hand, l['at'], hold + up_ * k['slide'][0] - piece.col[1] * k['draw'][0], side_)
                if clip.get('both') and m:
                    for _ in range(1 if (F, f) in near else 3):
                        ahead = held['lowerarm' + F] @ (H['hand' + F] - H['lowerarm' + F]); raw[F, f] = back_ @ (ahead - up_ * ahead.dot(up_)) / ahead.length; side = back_.transposed() @ near.get((F, f), raw[F, f])
                        hand = basis(up_, side.cross(up_) * -O) @ basis(l['along'], (0, 0, -1)).inverted(); twist = None if was_ is None else dict(was_); far = arm(held, P, F, hand, l['at'], hold + up_ * k['slide'][0], side_)
                for _ in range(3 if share and not clip.get('both') else 0):          # the hand goes round the shaft until it is straight on its forearm
                    ahead = held['lowerarm' + F] @ (H['hand' + F] - H['lowerarm' + F]); turned = basis(up_, ahead.cross(up_) * -O) @ basis(l['along'], (0, 0, -1)).inverted()
                    hand = hand.to_quaternion().slerp(turned.to_quaternion(), share).to_matrix(); twist = None if was_ is None else dict(was_); far = arm(held, P, F, hand, l['at'], hold + up_ * k['slide'][0], side_)
                if isinstance(source, Take):                                     # joint by joint, or an arm that lets go turns the wrong way round
                    was = {**R}
                    for b in ('upperarm' + F, 'lowerarm' + F, 'hand' + F): a = par[b]; R[b] = R[a] @ (was[a].inverted() @ was[b]).to_quaternion().slerp((held.get(a, was[a]).inverted() @ held[b]).to_quaternion(), left).to_matrix()
                else:
                    for b in held: R[b] = R[b].to_quaternion().slerp(held[b].to_quaternion(), left).to_matrix()
                if left == 1: worst['l'] = max(worst.get('l', (0, 0)), (far[0], f)); worst['wl'] = max(worst.get('wl', (0, 0)), (far[1], f))
            if not loose: worst['r'] = max(worst.get('r', (0, 0)), (miss[0], f)); worst['wr'] = max(worst.get('wr', (0, 0)), (miss[1], f))
            if 'lay' in clip and f > clip['lay'][0]:                             # his own weight brings the arms down
                w_ = smooth((f - clip['lay'][0]) / (clip['lay'][1] - clip['lay'][0]))
                for s, _ in SIDES:
                    at_ = P['upperarm' + s]
                    for i, (b, end, high) in enumerate((('upperarm' + s, 'lowerarm' + s, clip.get('thick', (.11, .11))[0]), ('lowerarm' + s, 'hand' + s, clip.get('thick', (.11, .11))[1 if s == '_l' else -1]))):
                        v = R[b] @ (H[end] - H[b]); d = v.copy(); d.z = min(max(high - at_.z, -.97 * v.length), .97 * v.length); flat_ = Vector((v.x, v.y, 0)); d = flat_.normalized() * math.sqrt(v.length ** 2 - d.z ** 2) + Vector((0, 0, d.z))
                        q = Quaternion().slerp(v.rotation_difference(d), w_).to_matrix()
                        for c in ('upperarm' + s, 'lowerarm' + s, 'hand' + s)[i:]: R[c] = q @ R[c]
                        at_ = at_ + R[b] @ (H[end] - H[b])
                    if 'thick' in clip:                                          # and a big hand lies along the ground, its fingers not in it
                        v = R['hand' + s] @ (H['hand' + s] - H['lowerarm' + s]); d = Vector((v.x, v.y, max(v.z, 0))); R['hand' + s] = Quaternion().slerp(v.rotation_difference(d), w_).to_matrix() @ R['hand' + s]
            for b in BONES:
                n, pa = b['name'], b['parent']; p = rig.pose.bones[n]
                q = (rest[n].inverted() @ (R[pa].inverted() if pa else Matrix.Identity(3)) @ R[n] @ rest[n]).to_quaternion()
                if n in prev and q.dot(prev[n]) < 0: q.negate()
                prev[n] = q; p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=f)
            grip_at = P['upperarm' + M] + R['upperarm' + M] @ (H['lowerarm' + M] - H['upperarm' + M]) + R['lowerarm' + M] @ (H['hand' + M] - H['lowerarm' + M]) + R['hand' + M] @ (home - H['hand' + M])
            if not BARE: p = rig.pose.bones['weapon' + M]; q = (own.inverted() @ R['hand' + M].inverted() @ (piece @ staff0) @ own).to_quaternion(); at = own.inverted() @ R['hand' + M].inverted() @ (hold - grip_at)
            if not loose and not BARE: q, at = Quaternion(), own.inverted() @ Vector(g['up']) * k['slip'][0]                         # fixed in the hand
            if not BARE and 'weapon' + M in prev and q.dot(prev['weapon' + M]) < 0: q.negate()
            if not BARE: prev['weapon' + M] = q; p.rotation_quaternion = q; p.location = at; p.keyframe_insert('rotation_quaternion', frame=f); p.keyframe_insert('location', frame=f)
            if 'gone' in clip or any('gone' in c for c in CLIPS.values()): a, b = clip.get('gone', (0, 0)); p.scale = [.001 if a <= f <= b else 1] * 3; p.keyframe_insert('scale', frame=f)
            if TWO:
                at2 = P['upperarm' + F] + R['upperarm' + F] @ (H['lowerarm' + F] - H['upperarm' + F]) + R['lowerarm' + F] @ (H['hand' + F] - H['lowerarm' + F]) + R['hand' + F] @ (home2 - H['hand' + F]); p = rig.pose.bones['weapon' + F]; back = own2.inverted() @ R['hand' + F].inverted()
                q, at = ((back @ (piece2 @ second0) @ own2).to_quaternion(), back @ (hold2 - at2)) if loose2 else (Quaternion(), Vector())
                if 'weapon' + F in prev and q.dot(prev['weapon' + F]) < 0: q.negate()
                prev['weapon' + F] = q; p.rotation_quaternion = q; p.location = at; p.keyframe_insert('rotation_quaternion', frame=f); p.keyframe_insert('location', frame=f)
            if BOW:
                point = P['upperarm' + F] + R['upperarm' + F] @ (H['lowerarm' + F] - H['upperarm' + F]) + R['lowerarm' + F] @ (H['hand' + F] - H['lowerarm' + F]) + R['hand' + F] @ (Vector(l['at']) - H['hand' + F]); pulled = k['nock'][0] > .5
                turned = piece @ staff0; rest_s = rig.data.bones['string'].matrix_local.to_3x3(); p = rig.pose.bones['string']; p.rotation_quaternion = Quaternion()
                p.location = rest_s.inverted() @ turned.inverted() @ (point - (hold + turned @ (H['string'] - home))) if pulled else Vector()
                p.keyframe_insert('rotation_quaternion', frame=f); p.keyframe_insert('location', frame=f)
                p = rig.pose.bones['arrow']; own_a = rig.data.bones['arrow'].matrix_local.to_3x3(); S = R['spine_03']
                if k['arrow'][0] > .5:                                           # in the fingers, its head over the hand on the bow, or along tip
                    to_ = hold + piece.col[0] * U['bow']['shelf'] - point if pulled else W(*k['tip']); d = basis(to_, piece.col[0] if abs(to_.normalized().dot(piece.col[0])) < .9 else W(0, 1, 0)) @ basis(own_a.col[1], own_a.col[2]).inverted()
                    p.rotation_quaternion = (own_a.inverted() @ S.inverted() @ d @ own_a).to_quaternion(); p.location = own_a.inverted() @ S.inverted() @ (point - (P['spine_03'] + S @ (H['arrow'] - H['spine_03'])))
                else: p.rotation_quaternion = Quaternion(); p.location = Vector()
                p.keyframe_insert('rotation_quaternion', frame=f); p.keyframe_insert('location', frame=f)
            p = rig.pose.bones['pelvis']; p.location = rest['pelvis'].inverted() @ (P['pelvis'] - H['pelvis'] - Vector((0, 0, 4 * (f > clip.get('burst', 1e9))))); p.keyframe_insert('location', frame=f)

        if source:                                                               # soles on the ground: down when that foot carries him, never below
            low, feet = {}, {}
            for f in range(1, last + 1):
                solve(f); sc.frame_set(f); co = body()
                for s, _ in SIDES: feet[f, s] = co[sole[s]]; low[f, s] = co[sole[s], 2].min()
            soles.update(plant(low, feet, last, clip['loop'], source.stride, clip.get('grip', .35), getattr(source, 'press', False)))
            for f in range(1, last + 1) if stands else ():                        # a leg that does not reach puts the foot elsewhere: out of the ground once more
                solve(f); sc.frame_set(f); co = body()
                for s, _ in SIDES: soles[f, s] += max(-co[sole[s], 2].min(), 0)
            for _ in range(3 if clip.get('lock') else 0):
                for f in range(1, last + 1): solve(f); sc.frame_set(f); co = body(); feet.update({(f, s): co[sole[s]] for s, _ in SIDES})
                for s, _ in SIDES: lock({f: feet[f, s] for f in range(1, last + 1)}, s, source.stride / (last - 1), last - 1, locks)
        if clip.get('both') and not ring: keys[1] = {**keys[1], 'left': (0,)}; solve(1); alone = {n + s: rig.pose.bones[n + s].rotation_quaternion.copy() for s in (F, M) for n in ('upperarm', 'lowerarm', 'hand')}; keys[1] = keys[last] = {**keys[1], 'left': (1,)}; prev.clear()
        for _ in range(4 if clip.get('both') else 1 if clip.get('calm') else 0):                            # where a shaft lies along the forearm no roll is better than another: the frames around decide
            for f in range(1, last + 1): solve(f)
            for s in (M, F) if clip.get('both') else (M,):
                e_, was_, angles, sure, axes = None, None, [], [], []; row = [*range(1, last)] * 3 + [1] if ring else [*range(1, last + 1)]; skip = last - 1 if ring else 0
                for f in row:                                                    # as an angle round the shaft, against a side that goes along with it
                    u_ = shafts[f]; e_ = W(0, 0, 1) if e_ is None else e_; e_ = (e_ - u_ * e_.dot(u_)).normalized(); v = raw[s, f]; t = math.atan2(v.dot(u_.cross(e_)), v.dot(e_)); t += 2 * math.pi * round(((was_ if was_ is not None else t) - t) / (2 * math.pi)); was_ = t
                    angles.append(t); sure.append(v.length_squared + 1e-4); axes.append((e_.copy(), u_.cross(e_)))
                for f in range(1, last + 1):
                    k_ = f - 1 + skip; w_ = [c * math.exp(-((i - k_) / clip.get('calm', 3)) ** 2 / 2) for i, c in enumerate(sure)]; t = sum(a * b for a, b in zip(w_, angles)) / sum(w_); w_ = smooth(min(f - 1, last - f) / 4) if s == M and not ring else 1
                    t = angles[k_] * (1 - w_) + t * w_; near[s, f] = axes[k_][0] * math.cos(t) + axes[k_][1] * math.sin(t)
        worst.clear()
        for f in range(1, last + 1):
            solve(f)
            if 'settle' not in clip: continue
            for _ in range(3):                                                   # he comes to rest on the ground, never in it
                w = min(max((f - clip['settle'] + 3) / 3, 0), 1); co = body(); low = co[trunk, 2].min(); low = min(low, co[knees, 2].min() + .015) if 'go' in clip else low; low -= clip.get('bed', 0)      # bed: metres of stiff armour under him
                if w or low < 0: lifts[f] = lifts.get(f, 0) - low * (w if low > 0 else 1)
                solve(f, lifts.get(f, 0))
        if clip.get('both') and not ring:                                        # the other hand comes to the piece until the first of these frames, and leaves it from the second
            for n, a, b in [(n + s, clip['both'][0] - 2 * (s == M), clip['both'][1] + 2 * (s == M)) for s in (F, M) for n in ('upperarm', 'lowerarm', 'hand')]:      # the one that always holds it is there first: a straight arm does not snap when it bends
                p = rig.pose.bones[n]; q = []
                for f in range(1, last + 1): sc.frame_set(f); q.append(p.rotation_quaternion.copy())
                free_ = alone[n]
                for way in (range(a, 0, -1), range(b, last + 1)):
                    near_ = None
                    for f in way:
                        e_ = a if f <= a else b; x_ = e_ + (1 if f > e_ else -1) * 4 * (1 - math.exp(-abs(f - e_) / 4)) - 1; i = min(int(x_), last - 2)          # far from there the piece is somewhere else: he comes from the pose near it
                        d = free_.inverted() @ q[i].slerp(q[i + 1] if q[i].dot(q[i + 1]) > 0 else -q[i + 1], x_ - i); d = -d if d.dot(near_ or Quaternion()) < 0 else d; near_ = d          # always the same way round
                        w_ = smooth((f - 1) / (a - 1) if f <= a else (last - f) / (last - b)); axis, angle = d.to_axis_angle(); p.rotation_quaternion = free_ @ Quaternion(axis, angle * w_); p.keyframe_insert('rotation_quaternion', frame=f)
        if 'hang' in U: hung = hang.swing(U, rig, mesh, last, clip['loop'], body, first=None if clip['loop'] else still); still = hung if name == 'Idle' else still
        print('CLIP', name, last, {k: (round(v[0], 3), v[1]) for k, v in worst.items()})
        n = {'stand': 1, 'own': 0, **U['sheets']}[clip['source']]
        info[name] = dict(frames=[1, last], fps=FPS, loop=clip['loop'], wbc2=clip['source'], wbc2Frames=[1 + round(i * (last - 1) / (n if clip['loop'] else n - 1)) for i in range(n)])
        if source: info[name]['motion'] = [d['credit'] for d in source.d]
        if source and clip['loop'] and source.stride: info[name].update(strideMetres=round(source.stride, 3), walkSpeed=round(100 * source.stride * FPS / (last - 1)))
        info[name].update({'events': {e: clip[e] for e in ('hit', 'release', 'burst') if e in clip}} if {'hit', 'release', 'burst'} & set(clip) else {})
    first = 'Idle' if 'Idle' in info else next(iter(info)); rig.animation_data.action = bpy.data.actions[first]; sc.frame_start, sc.frame_end = 1, info[first]['frames'][1] - 1; sc.frame_set(1)
    json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, unit + '-clips.blend'), compress=True)


main()
