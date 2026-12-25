"""Key the clips of the Daemon as a heavy bat-winged creature, no longer after the WBC2 sheets (T332, owner).

blender -b --python-exit-code 1 -P make_clips.py -- <dir of rig/body v002: daemon.blend, grip.json> <out dir> <clip>
blender -b --python-exit-code 1 -P make_clips.py -- <dir of rig/body v002> <out dir> join
One clip per Blender, so they run at the same time: Idle first, since Attack and Death start from its lash; join puts
them in daemon-clips.blend. build.sh does all of it.
He never stands (owner, T244): the height is in the clip (pelvis key). How he moves and why: README.md.

Idle, Walk and Run are wing beats written as waves, two beats in a loop, the second one softer: the wing goes down open
and comes up folded, wrist and tip follow late, the body is thrown up by the beat and the legs hang after it.
Attack and Death are a few keys for each part of the body on its own frames, with smooth curves that do not stop at a key,
and every part a little later than the one that pulls it. The lash is never keyed: lash.py swings it from the hand.

Blender axes, metres, degrees; he faces -Y, his left is +X:
  at      pelvis from rest: left, back, up
  pelvis, chest, head   lean forward, turn to his left, tilt to his left
  legs    thigh, calf, foot of the left leg, then of the right one (+ back), in the world
  clav_r, clav_l        shoulder up, shoulder forward
  r_at    right fist from the shoulder; r_to where the lash leaves it; r_face the fingers; r_elbow the elbow
  l_up, l_fore          direction of the left upper arm and forearm
  wing_l, wing_r        up: tip over the shoulder; pitch: front edge up (0) or ahead (90), in the world; spread: back to the feet (+);
                        then wrist and tip: bent up (+), folded back (+)
"""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../rig'), os.path.join(HERE, '../../../../pipeline/tools')]
import lash, poses
from captured import curve
basis = poses.basis; FPS = 24; tau = 2 * math.pi; sin, cos = math.sin, math.cos
SOFT = {'at': 0, 'pelvis': 0, 'chest': 1, 'head': .5, 'legs': 2, 'clav_r': 1, 'clav_l': 2, 'l_up': 2, 'l_fore': 3.5, 'wing_l': 0, 'wing_r': 0}      # Attack, Death: frames later than keyed
LATE = {'legs': (0, 1.5, 3, .5, 2, 3.5), 'wing_l': (0, 0, 0, 1.2, 2.2, 1.2, 2.2), 'wing_r': (0, 0, 0, 1.2, 2.2, 1.2, 2.2)}


def spline(xs, ys, x):
    """Natural cubic through the keys: speed and pull go on through a key, nothing stops there."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float); n = len(xs); h = np.diff(xs); A = np.eye(n); b = np.zeros(n)
    for i in range(1, n - 1): A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; b[i] = 6 * ((ys[i + 1] - ys[i]) / h[i] - (ys[i] - ys[i - 1]) / h[i - 1])
    A[0, :2], A[-1, -2:] = (2, 1), (1, 2); m = np.linalg.solve(A, b); i = int(np.clip(np.searchsorted(xs, x) - 1, 0, n - 2)); a, c = xs[i + 1] - x, x - xs[i]      # starts and ends at rest
    return float((m[i] * a ** 3 + m[i + 1] * c ** 3) / (6 * h[i]) + (ys[i] / h[i] - m[i] * h[i] / 6) * a + (ys[i + 1] / h[i] - m[i + 1] * h[i] / 6) * c)


def flight(frames, speed, high, lean, legs, wing, beat, bob, sway, arm, left, wind, look=0, drift=0):
    """A loop of two wing beats. lean: pelvis, chest, head; wing: middle of up, pitch, spread; beat: reach of up, pitch, then bend of wrist and tip by the air, their folds, and how far the fan swings with the beat."""
    def at(w):
        t = tau * 2 * w; a = t - .22 * cos(t) + .22; s = tau * w; big = 1 + .10 * cos(s + .6); down = lambda late: sin(a - late)                     # a: 0 top, pi bottom; faster down than up; big: first beat stronger
        fold = lambda late: ((1 - sin(a - late)) / 2) ** 1.6; tilt = drift * sin(s)
        def one(side):
            b = big * (1 + side * .03 * sin(s)); return [wing[0] + beat[0] * b * cos(a) - side * tilt * .6, wing[1] + beat[1] * down(.15), wing[2] + 9 * fold(-.2),
                                                       -7 + beat[2] * b * down(.45) + beat[6] * b * cos(a - .3), -9 + beat[3] * b * down(.95) + .6 * beat[6] * b * cos(a - .6), beat[4] * fold(-.25), beat[5] * fold(.25)]
        l = [x + sway * y * sin(a - z) for x, y, z in zip(legs, (2.2, 4.5, 6, 1.6, 4, 5.5), (1.3, 2.1, 2.8, 1.6, 2.5, 3.2))]
        k = dict(at=[drift * .012 * sin(s), .035 * sway * sin(a - .5), high - bob * big * sin(a - .25)],
                 pelvis=[lean[0] + sway * 1.8 * sin(a - .9), 1.5 * drift * .3 * sin(s - .5), tilt * .8],
                 chest=[lean[1] - sway * 2.6 * sin(a - .2), 1.2 * drift * .3 * sin(s), tilt], head=[lean[2] + sway * 1.2 * sin(a - .9), look * sin(s - .9), -tilt * .5], legs=l,
                 clav_r=[-3 + 4 * cos(a - .5), 0], clav_l=[-3 + 4 * cos(a - .5), 0], wing_l=one(1), wing_r=one(-1), **{c: list(v) for c, v in arm.items()}, **{c: list(v) for c, v in left.items()})
        k['r_at'][2] += .035 * sway * sin(a - 1.2); k['r_at'][1] += .03 * sway * sin(a - 1.8); k['r_to'][2] += .08 * sway * sin(a - 2.2)
        k['l_up'][2] += .05 * sway * sin(a - 1.1); k['l_up'][0] += .04 * sway * sin(a - 1.4); k['l_fore'][2] += .10 * sway * sin(a - 1.8)
        return k
    return dict(frames=frames, beat=at, speed=speed, wind=wind)


ARM = lambda at, to, face, elbow: dict(r_at=at, r_to=to, r_face=face, r_elbow=elbow)
LOOPS = {
    # He hangs under his wings: chest up, one knee drawn up, feet limp, whip hand low.
    'Idle': flight(64, None, 1.42, (16, 20, 8), (-22, 34, 62, 4, 48, 80), (-6, 40, 2), (22, 14, 13, 17, 22, 18, 20), .13, 1,
                   ARM((-.28, -.46, -.54), (-.12, -.95, -.10), (-.12, -.16, -.98), (-.7, .7, -.1)), dict(l_up=(.50, .02, -.86), l_fore=(.16, -.62, -.77)), .3, look=9, drift=3),
    # Slow flight: leans into it, legs begin to trail.
    'Walk': flight(52, 300, 1.42, (36, 34, 10), (14, 58, 88, 32, 74, 106), (0, 54, 0), (29, 14, 15, 19, 26, 20, 16), .12, 1.1,
                   ARM((-.28, -.42, -.55), (-.10, -.92, -.25), (-.10, .22, -.97), (-.7, .7, 0)), dict(l_up=(.52, -.10, -.84), l_fore=(.18, -.62, -.76)), 3, look=3, drift=2),
    # Fast flight: long line, chest higher than the hips, one knee bent, whip trailing under him.
    'Run': flight(40, 600, 1.45, (62, 52, 14), (54, 82, 116, 70, 100, 134), (10, 74, -2), (36, 14, 24, 27, 21, 20, 4), .13, 1.2,
                  ARM((-.27, -.45, -.56), (-.10, -.80, -.45), (-.10, .45, -.82), (-.7, .7, .1)), dict(l_up=(.46, .12, -.88), l_fore=(.20, -.30, -.93)), 6, look=0, drift=1.5),
}
WING = lambda *w: dict(wing_l=w, wing_r=w)
IDLE = LOOPS['Idle']['beat'](0)
KEYS = {
    # Weight first: he sinks and turns away, the wings go up; then hips, chest, elbow and hand come forward one after another while the wings slam down.
    # The hand stops at frame 26 and the wave runs out along the lash.
    'Attack': dict(last=56, hit=28, air=lambda f: .25 if f < 28 else 1 + 3.5 * max(0, 1 - abs(f - 35) / 8), back=True, keys=dict(
        at={7: (0, .06, 1.28), 14: (-.05, .20, 1.50), 19: (-.04, .16, 1.62), 24: (.02, -.22, 1.22), 28: (.04, -.38, .92), 34: (.02, -.26, 1.00), 44: (0, -.04, 1.38)},
        pelvis={7: (22, -8, 0), 14: (6, -24, -4), 19: (8, -20, -4), 23: (26, 8, 2), 28: (38, 18, 4), 35: (30, 10, 2), 45: (17, 1, 0)},
        chest={7: (24, -16, 0), 14: (2, -44, -8), 19: (-4, -42, -10), 24: (34, 14, 4), 28: (54, 32, 8), 35: (42, 20, 4), 45: (22, 3, 0)},
        head={7: (10, 2, 0), 14: (6, -8, 0), 19: (6, -8, 0), 24: (18, 2, 0), 28: (28, 8, 0), 36: (20, 6, 0), 46: (9, 0, 0)},
        legs={7: (-26, 30, 60, -4, 44, 76), 14: (4, 62, 92, 28, 88, 118), 19: (14, 76, 108, 40, 98, 130), 24: (-10, 50, 86, 16, 74, 110), 28: (-24, 24, 56, 6, 50, 84), 35: (-24, 28, 54, 4, 46, 78), 45: (-20, 40, 70, 6, 54, 86)},
        clav_r={7: (0, 6), 14: (10, -16), 19: (24, -12), 24: (18, 10), 28: (2, 20), 36: (-2, 8), 46: (0, 0)}, clav_l={14: (6, 14), 19: (4, 16), 28: (2, -14), 40: (0, 0)},
        r_at={6: (-.18, -.58, -.42), 11: (-.60, -.18, -.46), 15: (-.66, .30, .04), 19: (-.46, .26, .54), 22: (-.30, -.14, .74), 24: (-.12, -.62, .46), 26: (-.02, -.80, .06), 29: (-.02, -.76, -.10), 35: (-.20, -.68, -.36), 45: (-.20, -.40, -.58)},
        hand={6: ((-.05, -.90, .42), (0, -.42, -.90)), 11: ((-.25, -.40, .88), (-.80, -.30, -.40)), 15: ((-.05, .55, .83), (-.95, .10, -.05)), 19: ((.02, .86, .30), (-.20, -.30, .92)), 22: ((.05, .25, .97), (0, -.96, .25)),
              24: ((.05, -.70, .70), (.02, -.72, -.70)), 26: ((.05, -.99, -.02), (.05, .02, -.99)), 29: ((.05, -.98, -.18), (.05, .18, -.98)), 35: ((-.10, -.88, -.46), (-.10, .46, -.88)), 45: ((-.08, -.94, -.16), (-.08, -.10, -.98))},
        r_elbow={6: (-.7, .7, -.3), 11: (-.2, .6, -.8), 15: (-.1, .2, -1), 19: (-.6, -.5, -.7), 22: (-.95, -.2, -.3), 24: (-.95, .1, .1), 29: (-.9, .3, .2), 45: (-.7, .7, -.1)},
        l_up={7: (.55, -.30, -.78), 14: (.62, -.76, -.10), 19: (.66, -.74, .06), 24: (.80, -.22, -.44), 28: (.72, .34, -.60), 36: (.62, .22, -.75), 46: (.52, .04, -.86)},
        l_fore={7: (.20, -.80, -.56), 14: (.18, -.96, .16), 19: (.24, -.95, .20), 24: (.40, -.86, -.28), 28: (.42, -.60, -.66), 36: (.26, -.62, -.74), 46: (.17, -.62, -.77)},
        wing={7: (-14, 46, 4, -14, -14, 10, 8), 13: (4, 32, 8, 10, 2, 16, 12), 18: (12, 22, 0, 30, 20, 0, 0), 21: (6, 32, -4, 28, 24, -4, -4), 25: (-16, 46, -2, 14, 20, -2, 0), 29: (-27, 44, 2, -4, 2, 6, 4), 36: (-12, 38, 8, -14, -18, 20, 16), 43: (12, 32, 2, 8, -4, 8, 8), 50: (2, 46, 0, 16, 10, 2, 2)})),
    # Struck in the chest: thrown back, the wings lose the air and stream up as he drops; knees and chest hit, the wings come down last.
    'Death': dict(last=64, settle=30, still=56, air=lambda f: 1, calm=46, ground=.08, keys=dict(
        at={6: (0, .16, 1.46), 12: (0, .26, 1.30), 20: (0, .24, .52), 24: (0, .20, -.20), 27: (0, .16, -.88), 30: (0, .12, -1.12), 36: (0, .10, -1.13), 45: (0, .10, -1.13), 64: (0, .10, -1.13)},
        pelvis={6: (4, 6, 4), 12: (8, 10, 8), 20: (38, 12, 9), 27: (80, 6, 4), 30: (90, 4, 0), 36: (90, 4, 0), 64: (90, 4, 0)}, chest={5: (-14, 12, 6), 12: (4, 14, 10), 20: (44, 12, 8), 27: (78, 6, 3), 31: (92, 6, 0), 36: (92, 6, 0), 64: (92, 6, 0)},
        head={4: (-26, 6, 0), 9: (-16, 10, 6), 14: (20, 12, 8), 20: (48, 22, 0), 27: (62, 40, 0), 31: (86, 48, 0), 36: (84, 48, 0), 64: (84, 48, 0)},
        legs={6: (-40, -4, 30, -18, 14, 50), 12: (-24, 26, 60, -2, 48, 84), 20: (40, 76, 116, 48, 92, 132), 27: (74, 80, 118, 72, 88, 118), 30: (92, 106, 140, 88, 112, 136), 36: (91, 88, 142, 87, 86, 137), 64: (91, 88, 142, 87, 86, 137)},
        clav_r={10: (14, 0), 30: (8, 0), 64: (8, 0)}, clav_l={10: (14, 0), 30: (8, 0), 64: (8, 0)},
        r_at={6: (-.60, -.42, -.20), 12: (-.58, -.36, .30), 20: (-.58, -.30, .46), 27: (-.56, -.56, .14), 31: (-.55, -.62, .02), 64: (-.55, -.62, .02)},
        hand={6: ((-.50, -.70, .40), (-.60, -.30, .10)), 12: ((-.40, -.50, .70), (-.6, -.7, .2)), 20: ((-.40, -.80, .50), (-.6, -.75, .1)), 31: ((-.35, -.93, 0), (-.6, -.8, -.1)), 64: ((-.35, -.93, 0), (-.6, -.8, -.1))},
        r_elbow={12: (-.8, .6, .1), 31: (-1, .3, .3), 64: (-1, .3, .3)},
        l_up={6: (.80, -.50, -.10), 12: (.76, -.40, .45), 20: (.80, -.30, .50), 28: (.92, -.35, .05), 34: (.93, -.35, -.05), 64: (.93, -.35, -.05)}, l_fore={6: (.60, -.70, .20), 12: (.60, -.30, .75), 20: (.50, -.70, .50), 28: (.45, -.89, .08), 34: (.45, -.89, -.02), 64: (.45, -.89, -.02)},
        wing={5: (4, 32, 4, 8, -2, 12, 8), 12: (12, 34, 8, 34, 24, 22, 16), 20: (30, 62, 8, 34, 28, 18, 14), 27: (48, 84, 10, 22, 22, 12, 12), 32: (28, 92, 12, 10, 14, 12, 12), 38: (-6, 93, 14, -12, -4, 12, 12), 46: (-15, 92, 14, -16, -8, 14, 12), 64: (-15, 92, 14, -16, -8, 14, 12)})),
}


def turned(lean, yaw=0, tilt=0): return Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(tilt), 3, 'Y') @ Matrix.Rotation(math.radians(lean), 3, 'X')
def between(a, b, t): return a.to_quaternion().slerp(b.to_quaternion(), t).to_matrix()
FLIP = Matrix.Diagonal((-1, 1, 1)); STROKE = -22                                  # the beat goes down and forward, up and back


def table(clip):
    """Values of each part on every frame, from keys on its own frames."""
    last, res = clip['last'], {}; own = dict(clip['keys']); hand = own.pop('hand'); w = own.pop('wing')
    own['wing_l'] = w; own['wing_r'] = {f: tuple(x + d for x, d in zip(v, clip.get('right', (0,) * 7))) for f, v in w.items()}
    if 'settle' not in clip: own = {c: {**k, last: IDLE[c]} for c, k in own.items()}; hand = {**hand, last: (IDLE['r_to'], IDLE['r_face'])}
    own = {c: {1: IDLE[c], **k} for c, k in own.items()}; hand = {1: (IDLE['r_to'], IDLE['r_face']), **hand}; end = clip.get('settle', last)
    q = [basis(*v).to_quaternion() for v in hand.values()]
    for a, b in zip(q, q[1:]):
        if a.dot(b) < 0: b.negate()
    down = clip.get('settle', 1e9); t_ = lambda f: min(max((f - down + 10) / 8, 0), 1); path = lambda xs, ys, f: spline(xs, ys, f) if t_(f) == 0 else spline(xs, ys, f) * (1 - t_(f)) + curve(xs, ys, f) * t_(f)      # on the ground nothing swings past its key
    for f in range(1, last + 1):
        k = {}; ramp = max(min((f - 1) / 8, (end - f) / 8, 1), 0)
        for c, t in own.items():
            late = LATE.get(c, (0,) * 7); xs = sorted(t); k[c] = [path(xs, [t[x][i] for x in xs], f - (SOFT.get(c, 0) + late[i]) * ramp) for i in range(len(IDLE[c]))]
        res[f] = (k, Quaternion([path(list(hand), [x[i] for x in q], f) for i in range(4)]).normalized().to_matrix())
    return res


def main():
    src, out, name = sys.argv[sys.argv.index('--') + 1:]; os.makedirs(out, exist_ok=True); grip = json.load(open(os.path.join(src, 'grip.json')))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'daemon.blend')); rig, mesh, sc = bpy.data.objects['Armature'], bpy.data.objects['Daemon'], bpy.context.scene; sc.render.fps = FPS
    rig.animation_data_clear()
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    B = rig.data.bones; rest = {b.name: b.matrix_local.to_3x3() for b in B}; H = {b.name: b.head_local.copy() for b in B}; par = {b.name: b.parent.name if b.parent else None for b in B}
    H['weapon_r'] = H['hand_r']; joints = [H[b] for b in poses.LASH] + [V(grip['whip']['end'])]; g = grip['r']
    part = np.array([d.value for d in mesh.data.attributes['part'].data]); cloth = np.array([d.value for d in mesh.data.attributes['cloth'].data]); names = {v.index: v.name for v in mesh.vertex_groups}
    main_ = np.array([names[max(v.groups, key=lambda x: x.weight).group] for v in mesh.data.vertices])
    trunk = (part == 0) & (cloth != 3) & (cloth != 1) & ~np.array([n.startswith(('hand', 'lowerarm', 'upperarm')) for n in main_]); wing = {s: [np.isin(main_, [f'wing_{s}_{i:02d}' for i in range(j, 4)]) for j in (1, 2, 3)] for s in 'lr'}
    arms = {s: np.isin(main_, [f'hand_{s}', f'lowerarm_{s}']) & (part == 0) for s in 'lr'}
    for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'

    def skin():
        m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); return co.reshape(-1, 3)

    def pose(k, aimed=None):
        """World turns and heads of all bones but the lash."""
        T = {'root': Matrix.Identity(3), 'pelvis': turned(*k['pelvis']), 'spine_03': turned(*k['chest']), 'head': turned(*k['head'])}
        T['spine_01'], T['spine_02'], T['neck_01'] = between(T['pelvis'], T['spine_03'], .3), between(T['pelvis'], T['spine_03'], .65), between(T['spine_03'], T['head'], .45)
        hips = Matrix.Rotation(math.radians(k['pelvis'][1]), 3, 'Z') @ Matrix.Rotation(math.radians(k['pelvis'][2] * .6), 3, 'Y')
        for i, (s, o) in enumerate((('l', 1), ('r', -1))):
            a = k['legs'][i * 3:i * 3 + 3]; T['thigh_' + s], T['calf_' + s] = hips @ turned(a[0], 0, -5 * o), hips @ turned(a[1], 0, -2 * o); T['foot_' + s] = T['ball_' + s] = hips @ turned(a[2])
            up, fore = k['clav_' + s]; T['clavicle_' + s] = T['spine_03'] @ Matrix.Rotation(math.radians(-up * o), 3, 'Y') @ Matrix.Rotation(math.radians(-fore * o), 3, 'Z')
            up, pitch, spread, b2, b3, f2, f3 = k['wing_' + s]; X = lambda d: Matrix.Rotation(math.radians(d), 3, 'X')
            body = Matrix.Rotation(math.radians(k['chest'][1]), 3, 'Z') @ Matrix.Rotation(math.radians(k['chest'][2]), 3, 'Y')
            t = X(STROKE) @ Matrix.Rotation(math.radians(-up), 3, 'Y') @ X(pitch - STROKE) @ Matrix.Rotation(math.radians(spread), 3, 'Y'); w = [t]
            for bend, fold in ((b2, f2), (b3, f3)): t = t @ poses.turn(0, fold, bend); w.append(t)
            for b, t in zip(poses.WINGS[s], w): T[b] = body @ (t if o > 0 else FLIP @ t @ FLIP)
        P = {'root': H['root'], 'pelvis': H['pelvis'] + V(k['at'])}
        def heads():
            for b in B:
                n = b.name
                if n.startswith('whip'): continue
                q = par[n]; T.setdefault(n, T[q]) if q else None
                if n not in ('root', 'pelvis'): P[n] = P[q] + T[q] @ (H[n] - H[q])
        low = (-.3, -1, .1)
        for b, d in (('upperarm_l', k['l_up']), ('lowerarm_l', k['l_fore'])): T[b] = basis(d, low) @ basis((1, 0, 0), (0, -1, 0)).inverted()
        T['hand_l'] = T['lowerarm_l']; T.update(dict.fromkeys(('upperarm_r', 'lowerarm_r', 'hand_r'), T['spine_03'])); heads()
        hand = (aimed or basis(k['r_to'], k['r_face'])) @ basis(g['along'], g['away']).inverted(); info = poses.arm(rig, T, 'r', hand, (g['at'], P['upperarm_r'] + V(k['r_at']), k['r_elbow']), P['upperarm_r'])
        heads(); T['weapon_r'], P['weapon_r'] = T['hand_r'], P['hand_r']; return T, P, info

    def key(f, T, P, whip, prev):
        world = {**T, **dict(zip(poses.LASH, whip))}
        for b in B:
            n, q = b.name, par[b.name]; r = (rest[n].inverted() @ (world[q].inverted() if q else Matrix.Identity(3)) @ world[n] @ rest[n]).to_quaternion()
            if n in prev and r.dot(prev[n]) < 0: r.negate()
            prev[n] = r; p = rig.pose.bones[n]; p.rotation_quaternion = r; p.keyframe_insert('rotation_quaternion', frame=f)
        p = rig.pose.bones['pelvis']; p.location = rest['pelvis'].inverted() @ (P['pelvis'] - H['pelvis']); p.keyframe_insert('location', frame=f)

    def settle(states, solved, last, land):
        """What lies on the ground touches it and is never in it: first the body, then arms and wings."""
        fix = {}; first = states[land][0]
        for f in (*range(land, last + 1), *range(land - 6, land)):               # on the ground first; the frames before it take a growing part of the same change
            k = {c: list(v) for c, v in states[f][0].items()}; w = float(f >= land)
            if f < land: k = {c: [x + (b - a) * (f - land + 6) / 6 for x, a, b in zip(v, first[c], fix[land][c])] for c, v in k.items()}
            for _ in range(8):
                s = pose(k, states[f][1]); key(f, *s[:2], [s[0]['hand_r']] * 6, {}); sc.frame_set(f); bpy.context.view_layer.update(); co = skin(); low = co[trunk, 2].min(); up = low * (w if low > 0 else 1); k['at'][2] -= up
                for s_ in 'lr':
                    lo = co[arms[s_], 2].min() - up
                    if s_ == 'r': k['r_at'][2] -= (lo - .01) * (w if lo > .01 else 1)
                    else: k['l_up'][2] -= (lo - .01) * .9 * (w if lo > .01 else 1); k['l_fore'][2] -= (lo - .01) * .6 * (w if lo > .01 else 1)
                    for i, j, by in ((0, 0, 24), (1, 3, 26), (2, 4, 40)):
                        lo = co[wing[s_][i], 2].min() - up
                        if lo < .03: k['wing_' + s_][j] += (.03 - lo) * by
            fix[f] = k
        for f, k in fix.items():                                                 # evenly over the neighbours
            near = [fix.get(j, fix[last] if j > last else {c: list(v) for c, v in states[j][0].items()}) for j in (f - 1, f, f + 1)]
            states[f] = ({c: [np.dot((.25, .5, .25), [n[c][i] for n in near]) if c != 'at' else k[c][i] for i in range(len(k[c]))] for c in k}, states[f][1]); solved[f] = pose(*states[f])

    piece = lambda n: os.path.join(out, f'clip-{n}')
    if name == 'join':
        info = {}
        for n in (*LOOPS, *KEYS):
            with bpy.data.libraries.load(piece(n) + '.blend') as (there, here): here.actions = [n]
            bpy.data.actions[n].use_fake_user = True; info[n] = json.load(open(piece(n) + '.json'))['info']
        rig.animation_data_create(); rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_start, sc.frame_end = 1, info['Idle']['frames'][1] - 1; sc.frame_set(1)
        json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'daemon-clips.blend'), compress=True); return
    act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act; loop = name in LOOPS
    if loop: clip = LOOPS[name]; last = clip['frames'] + 1; states = {f: (clip['beat']((f - 1) / (last - 1)), None) for f in range(1, last + 1)}
    else: clip = KEYS[name]; last = clip['last']; states = table(clip)
    solved = {f: pose(*s) for f, s in states.items()}
    if 'settle' in clip: settle(states, solved, last, clip['settle'])
    if 'still' in clip: solved.update({f: solved[clip['still']] for f in range(clip['still'], last + 1)})
    body = {f: s[:2] for f, s in solved.items()}
    if loop: whips, ropes = lash.swing(body, last, joints, H, loop=True, wind=clip['wind'])
    else:
        idle = json.load(open(piece('Idle') + '.json')); first = [Matrix(m) for m in idle['lash']]
        whips, ropes = lash.swing(body, last, joints, H, start=np.array(idle['rope']), wind=.3, air=clip['air'], calm=clip.get('calm'), ground=clip.get('ground', .04)); whips[1] = first
        if 'still' in clip: whips.update({f: whips[clip['still']] for f in range(clip['still'], last + 1)})
        if clip.get('back'): whips = lash.home(whips, last, first)
    print('TIP', name, ' '.join(f'{f}:{-p[-1][1]:.2f},{p[-1][2]:.2f}' for f, p in ropes.items()))
    prev = {}; [key(f, *solved[f][:2], whips[f], prev) for f in range(1, last + 1)]
    far = max(solved, key=lambda f: solved[f][2]['reach missing']); print('CLIP', name, last, far, solved[far][2]); info = dict(frames=[1, last], fps=FPS, loop=loop)
    if clip.get('speed'): info['flySpeed'] = clip['speed']
    if 'hit' in clip: info['events'] = {'hit': clip['hit']}
    json.dump(dict(info=info, lash=[[list(r) for r in m] for m in whips[1]], rope=ropes[1].tolist()), open(piece(name) + '.json', 'w'))
    bpy.ops.wm.save_as_mainfile(filepath=piece(name) + '.blend', compress=True)


main()
