"""Key the clips of a rider and his horse (T607).

blender -b --factory-startup --python-exit-code 1 -P ride_clips.py -- <unit> <rig dir of ride.py> <out dir>
The horse: hooves are placed on the ground and the legs follow them (front: shoulder, knee, fetlock; hind: hip, stifle, hock, fetlock). Its gaits are written as the
order of the four hooves; the ground they push back in a stance gives the speed. The rider: his seat gives with the back of the horse, the arms follow what they hold.
Every unit has the same movements (CLIPS); ../<unit>/animation/keys.py may change values: SPEED of the gaits in cm/s, CLIPS by name.

Space of a key: (forward, left, up) in metres, degrees; yaw + turns left, pitch + front down, roll + leans to its left.
  body      pelvis of the horse: forward, left, up from rest; turn: yaw, pitch, roll of all; back, chest: more pitch, yaw of the spine; neck, head: pitch, yaw; tail: pitch, swing
  fl fr hl hr   hoof: ahead, out, up of where it stands at rest, pitch (+ heel up)
  own       1 = the hooves go with the body instead of the ground
  seat      pitch, yaw, roll of the rider from the hips up; look: pitch, yaw of his head
  hold, up, edge    grip of the sword from his chest at rest, where it points, where its edge looks (the fingers); er elbow
  left      left hand from his chest at rest; lp where its thumb points; le elbow
"""
import json, math, os, runpy, sys
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../pipeline/tools')]
import horse
from captured import curve

unit, src, out = sys.argv[sys.argv.index('--') + 1:][:3]; A = os.path.join(HERE, '..', unit); D = runpy.run_path(A + '/rig/unit.py'); U, D = D['U'], D['RIDE']; J = D['J']; O = runpy.run_path(A + '/animation/keys.py')
FPS, tau = 24, 2 * math.pi; sin, cos, rad = math.sin, math.cos, math.radians; SHIELD = bool(U.get('other')); V = lambda f, l, u: Vector((l, -f, u)); I = Matrix.Identity(3)
rx, ry, rz = (lambda a: Matrix.Rotation(rad(a), 3, 'X')), (lambda a: Matrix.Rotation(rad(a), 3, 'Y')), (lambda a: Matrix.Rotation(rad(a), 3, 'Z'))
LEGS = dict(fl=('l', horse.FRONT), fr=('r', horse.FRONT), hl=('l', horse.HIND), hr=('r', horse.HIND))
REST = dict(body=(0, 0, -.012), turn=(0, 0, 0), own=(0,), back=(0, 0), chest=(0, 0), neck=(0, 0), head=(0, 0), tail=(0, 0), fl=(0, 0, 0, 0), fr=(0, 0, 0, 0), hl=(0, 0, 0, 0), hr=(0, 0, 0, 0), seat=(0, 0, 0), look=(0, 0),
            hold=(.30, -.30, -.18), up=(.10, -.10, .98), edge=(1, .1, -.1), er=(-.5, -.8, -.3), left=(.36, .07, -.30) if not SHIELD else (.25, .28, -.30), lp=(.2, -.3, .9) if not SHIELD else (.22, -.1, 1), le=(-.4, .7, -.6))


def basis(a, b): a = Vector(a).normalized(); b = Vector(b); b = (b - a * b.dot(a)).normalized(); return Matrix((a, b, a.cross(b))).transposed()
def limb(a, target, la, lb, pole):
    v = target - a; far = v.length; n = min(max(far, abs(la - lb) + .01), (la + lb) * .9985); v.normalize(); q = (pole - v * pole.dot(v)).normalized(); c = (la * la + n * n - lb * lb) / (2 * la * n)
    k = a + v * la * c + q * la * math.sqrt(max(1 - c * c, 0)); return k, a + v * n, max(far - n, 0)


def gait(frames, speed, order, duty, lift, bob, pitch, sway, nod, drop, near, tail, sword):
    """A loop. order: when each hoof (fl fr hl hr) lands; duty: share of the loop it stands; near: how far the hooves of front and hind legs move from under shoulder and hip."""
    half = speed / 100 * frames / FPS * duty / 2; stance = 0
    def leg(u, front, r):
        u %= 1; at = r + (near[0] if front else near[1]); up = lift[0] if front else lift[1]
        if u < duty: t = u / duty; return at + half * (1 - 2 * t), 0, 0, 30 * max(0, (t - .72) / .28) ** 1.6
        s = (u - duty) / (1 - duty); m = -2 * half / duty * (1 - duty); p0, p1 = at - half, at + half; h = (2 * s ** 3 - 3 * s * s + 1) * p0 + (s ** 3 - 2 * s * s + s) * m * .55 + (-2 * s ** 3 + 3 * s * s) * p1 + (s ** 3 - s * s) * m * .55
        return h, 0, up * sin(math.pi * s ** .85) ** 1.25, (30 + (75 if front else 60) * sin(math.pi * min(s * 1.25, 1))) * (1 - horse.ramp(s, .35, .95)) - 6 * sin(math.pi * s) * s
    def beat(w):
        t = tau * w; k = {n: leg(w - o, n[0] == 'f', OFF[n]) for n, o in zip(LEGS, order)}
        return dict(REST, body=(0, sway * sin(t), -drop + bob[0] * cos(bob[1] * t - bob[2])), turn=(0, pitch[0] * sin(pitch[1] * t - pitch[2]), sway * 40 * sin(t)), back=(-.3 * pitch[0] * sin(pitch[1] * t - pitch[2] - .5), 0), chest=(-.3 * pitch[0] * sin(pitch[1] * t - pitch[2] - .7), 0),
                    neck=(nod[0] - nod[1] * sin(pitch[1] * t - pitch[2] - .6), 0), head=(nod[2] - .6 * nod[1] * sin(pitch[1] * t - pitch[2] - 1), 0), tail=(tail[0] + 6 * sin(pitch[1] * t - 1.5), tail[1] * sin(t - .8)),
                    seat=(sword['lean'] - .55 * pitch[0] * sin(pitch[1] * t - pitch[2] - .3), sway * 60 * sin(t - .5), -sway * 30 * sin(t)), look=(-.6 * sword['lean'], 0),
                    hold=tuple(a + b for a, b in zip(sword['hold'], (0, 0, -.35 * bob[0] * cos(bob[1] * t - bob[2] - .8)))), up=sword['up'], edge=sword['edge'], **k, **sword.get('more', {}))
    return dict(frames=frames, beat=beat, speed=speed, order=order, duty=duty)


OFF = {}                                                                         # the hooves of a gait start from under the joints, not from where the drawing has them
for n, (s, leg) in LEGS.items(): q = horse.own(J, s); OFF[n] = q[leg[-1]][1] - (.5 * (J['upperarm'][1] + q['hand'][1]) * 0 + J['upperarm'][1] - .02 if n[0] == 'f' else J['thigh'][1] + .10)       # forward is -y
S_ = O.get('SPEED', {}); RIDING = dict(lean=9, hold=(.33, -.31, -.20), up=(.42, -.12, .90), edge=(.90, .1, -.42)); EASY = dict(lean=1, hold=REST['hold'], up=REST['up'], edge=REST['edge'])
GAITS = {'Walk': gait(28, S_.get('Walk', 115), (.75, .25, .5, 0), .62, (.14, .10), (.012, 2, .6), (1.2, 2, 1.0), .034, (4, 3, 2), .035, (-.06, 0), (6, 5), EASY),
         'Run': gait(15, S_.get('Run', 600), (.52, .38, .12, 0), .20, (.30, .24), (.055, 1, 2.6), (6, 1, .3), .006, (14, 7, -4), .075, (-.02, .08), (58, 4), RIDING)}
back = dict(hold=(.02, -.42, .24), up=(-.45, -.35, .82), edge=(.75, -.3, .55), er=(-.5, -1, .1))
SWEEP = dict(hold=(.30, -.42, -.34), up=(.90, -.30, -.32), edge=(-.30, .05, -.95), er=(-.6, -.8, .1))
CLIPS = {
    'Idle': dict(source='stand', loop=True, keys={1: {}, 25: dict(body=(0, .008, -.017), neck=(4, -4), head=(2, -3), tail=(3, 8), seat=(1, 0, 0), hold=(.302, -.30, -.186), look=(0, 3)), 49: dict(body=(0, -.006, -.014), neck=(-1, 3), head=(-2, 4), tail=(2, -9), look=(1, -4)), 60: dict(neck=(2, 1), tail=(1, 5)), 73: {}}),
    # Sheet f: the sword back over the shoulder, then low and forward beside the horse; the horse plants its legs and throws its head up.
    'Attack': dict(source='f', loop=False, hit=15, keys={
        1: {}, 5: dict(body=(-.03, 0, -.03), turn=(0, -2, 0), neck=(-4, 0), head=(4, 0), seat=(-3, -10, 0), hold=(.18, -.38, .06), up=(-.05, -.22, .97), edge=(1, 0, 0), look=(2, 4)),
        10: dict(body=(-.05, .01, -.05), turn=(0, -4, 1), chest=(-2, 0), neck=(-10, 4), head=(8, 0), tail=(10, 8), fr=(.10, 0, .16, 40), seat=(-7, -26, 2), look=(4, 14), **back),
        13: dict(body=(.0, .01, -.05), turn=(0, -1, 2), neck=(-4, 5), head=(6, 0), tail=(12, 4), fr=(.20, 0, .06, 10), seat=(8, -6, -5), hold=(.30, -.46, -.02), up=(.60, -.55, .58), edge=(.70, .1, -.70), er=(-.5, -1, 0), look=(8, 4)),
        15: dict(body=(.06, .01, -.06), turn=(0, 2, 2), neck=(2, 6), head=(4, 0), tail=(8, 0), fr=(.20, 0, 0, 0), seat=(20, 12, -12), look=(4, -4), **SWEEP),
        18: dict(body=(.06, .01, -.055), turn=(0, 2, 1), neck=(4, 4), head=(2, 0), fr=(.20, 0, 0, 0), seat=(20, 18, -12), hold=(.06, -.44, -.42), up=(.62, -.62, -.48), edge=(-.70, -.2, -.68), er=(-.7, -.7, .1), look=(2, -8)),
        25: dict(body=(.02, 0, -.03), turn=(0, 0, 0), neck=(2, 2), head=(0, 0), fr=(.12, 0, .07, 12), seat=(8, 2, -5), hold=(.30, -.38, -.28), up=(.85, -.30, .42), edge=(.42, .1, -.9), look=(2, 0)),
        36: {}}),
    # Sheet a: now and then the horse rears; he leans to its neck and lifts the sword.
    'IdleRear': dict(source='a', loop=False, keys={
        1: {}, 7: dict(body=(-.06, 0, -.10), turn=(0, 3, 0), neck=(12, 0), head=(6, 0), tail=(6, 0), seat=(4, 0, 0)),
        15: dict(body=(-.20, 0, -.04), turn=(0, -24, 0), back=(-4, 0), chest=(-4, 0), neck=(4, 0), head=(20, 0), tail=(24, 6), fl=(.22, 0, .84, 62), fr=(.14, 0, .72, 78), seat=(22, 0, 0), look=(4, 0), hold=(.20, -.36, .16), up=(-.05, -.12, .99), edge=(1, 0, 0)),
        20: dict(body=(-.24, 0, -.02), turn=(0, -32, 0), back=(-5, 0), chest=(-5, 0), neck=(2, 5), head=(22, 4), tail=(30, -6), fl=(.30, 0, 1.16, 50), fr=(.12, 0, .92, 96), seat=(28, 0, 0), look=(4, 0), hold=(.18, -.34, .30), up=(.02, -.06, 1), edge=(1, 0, 0)),
        27: dict(body=(-.23, 0, -.02), turn=(0, -30, 0), back=(-5, 0), chest=(-5, 0), neck=(6, -5), head=(18, -4), tail=(28, 6), fl=(.12, 0, .88, 94), fr=(.30, 0, 1.12, 50), seat=(27, 0, 0), look=(4, 0), hold=(.18, -.34, .30), up=(.04, -.08, 1), edge=(1, 0, 0)),
        36: dict(body=(-.10, 0, -.06), turn=(0, -8, 0), neck=(-4, 0), head=(8, 0), tail=(16, 0), fl=(.16, 0, .30, 30), fr=(.18, 0, .36, 34), seat=(10, 0, 0), hold=(.28, -.32, 0), up=(.10, -.12, .98)),
        41: dict(body=(0, 0, -.09), turn=(0, 3, 0), neck=(10, 0), head=(4, 0), tail=(6, 0), fl=(.02, 0, 0, 0), fr=(.02, 0, 0, 0), seat=(8, 0, 0), hold=(.30, -.30, -.22)), 52: {}}),
    # Sheet d: struck, the horse throws up its head, its legs give way and it falls on its right side with him; the sword falls ahead of him.
    'Death': dict(source='d', loop=False, land=26, settle=26, loose=17, keys={
        1: {}, 5: dict(body=(-.06, 0, .0), turn=(0, -9, 0), neck=(-16, 6), head=(-12, 6), tail=(14, 8), fl=(.10, 0, .20, 34), fr=(.02, 0, .13, 24), seat=(-16, -8, 0), look=(-10, 0), hold=(.16, -.46, .02), up=(-.10, -.55, .82), left=(.30, .34, -.06)),
        11: dict(body=(.02, -.03, -.16), turn=(3, 6, -6), neck=(8, 8), head=(-4, 8), tail=(18, 6), fl=(.06, 0, .10, 60), fr=(-.12, 0, .06, 60), hl=(.08, 0, 0, 10), hr=(.12, 0, 0, 10), seat=(-6, -14, -12), look=(6, 6), hold=(.28, -.46, -.02), up=(.35, -.75, .55), left=(.34, .36, .02)),
        18: dict(body=(.06, -.22, -.46), turn=(6, 9, -34), neck=(18, 4), head=(6, 6), tail=(26, 0), own=(.6,), fl=(.0, 0, .34, 84), fr=(-.14, 0, .36, 92), hl=(.16, 0, .22, 34), hr=(.10, 0, .24, 40), seat=(10, -10, -16), look=(12, 0), hold=(.36, -.42, .0), up=(.65, -.50, .50), left=(.34, .34, .04)),
        26: dict(body=(.08, -.52, -.80), turn=(8, 2, -82), neck=(20, -6), head=(4, 0), tail=(30, -10), own=(1,), fl=(.12, 0, .26, 50), fr=(-.04, 0, .34, 74), hl=(.14, 0, .20, 30), hr=(-.04, 0, .26, 40), seat=(14, 0, -10), look=(10, 0), hold=(.44, -.44, .16), up=(.85, -.40, .20), left=(.36, .20, -.10)),
        31: dict(body=(.08, -.52, -.80), turn=(8, 2, -84), neck=(12, -2), head=(2, 0), tail=(30, -4), own=(1,), fl=(.18, 0, .16, 40), fr=(.02, 0, .24, 60), hl=(.18, 0, .12, 24), hr=(.0, 0, .18, 34), seat=(8, 0, -4), look=(14, 0), hold=(.40, -.40, .20), up=(.85, -.40, .20), left=(.34, .12, -.18)),
        38: dict(body=(.08, -.52, -.80), turn=(8, 2, -84), neck=(16, -2), head=(4, 0), tail=(34, -2), own=(1,), fl=(.16, 0, .18, 44), fr=(.0, 0, .26, 62), hl=(.16, 0, .14, 26), hr=(.0, 0, .20, 36), seat=(8, 0, -4), look=(16, 0), hold=(.40, -.40, .20), up=(.85, -.40, .20), left=(.33, .10, -.20)),
        58: dict(body=(.08, -.52, -.80), turn=(8, 2, -84), neck=(16, -2), head=(4, 0), tail=(34, -2), own=(1,), fl=(.16, 0, .18, 44), fr=(.0, 0, .26, 62), hl=(.16, 0, .14, 26), hr=(.0, 0, .20, 36), seat=(8, 0, -4), look=(16, 0), hold=(.40, -.40, .20), up=(.85, -.40, .20), left=(.33, .10, -.20))}),
}
for k, v in O.get('CLIPS', {}).items(): CLIPS[k] = {**CLIPS.get(k, {}), **v}


def main():
    os.makedirs(out, exist_ok=True); grip = json.load(open(os.path.join(src, 'grip.json'))); bpy.ops.wm.open_mainfile(filepath=os.path.join(src, unit + '.blend')); rig, mesh, sc = bpy.data.objects['Armature'], bpy.data.objects[D['name']], bpy.context.scene; sc.render.fps = FPS; rig.animation_data_create()
    H = {b.name: b.head_local.copy() for b in rig.data.bones}; AX = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}; par = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}; order = [b.name for b in rig.data.bones]
    for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'
    g, l = grip['staff'], grip['l']; sword0, left0 = basis(g['up'], g['front']).inverted(), basis(l['along'], (0, 0, 1)).inverted(); at_r, at_l = Vector(g['at']), Vector(l['at']); cq = Vector((0, H['r_chest'].y, H['r_upperarm_l'].z)); info = {}
    part = np.array([d.value for d in mesh.data.attributes['part'].data]); names = {x.index: x.name for x in mesh.vertex_groups}; main_ = np.array([names[max(v.groups, key=lambda q: q.weight).group] for v in mesh.data.vertices]); co0 = np.array([v.co for v in mesh.data.vertices])
    toe = {}                                                                     # the front edge of each hoof on the ground
    for n, (s, leg) in LEGS.items(): k = np.isin(main_, [f'{b}_{s}' for b in leg]) & (co0[:, 2] < .045); c = co0[k]; toe[n] = Vector((c[:, 0].mean(), c[:, 1].min() + .02, 0))
    under = np.isin(main_, ['r_pelvis', 'r_hand_r', 'r_lowerarm_r', 'r_upperarm_r', 'weapon_r']) | (part == 0) & np.isin(main_, ['r_spine'])      # when he lies these are under him, in the grass

    def solve(k, lift):
        R, P = {'root': I.copy()}, {}; put = lambda b: P.__setitem__(b, P[par[b]] + R[par[b]] @ (H[b] - H[par[b]])); y, p, r = k['turn']; P['root'] = Vector()
        R['pelvis'] = rz(y) @ ry(r) @ rx(p); P['pelvis'] = H['pelvis'] + V(*k['body']) + Vector((0, 0, lift)); miss = {}
        for b, q in (('spine_01', (k['back'][0] * .5, k['back'][1] * .5)), ('spine_02', (k['back'][0] * .5 + k['chest'][0], k['back'][1] * .5 + k['chest'][1])), ('neck_01', k['neck']), ('head', k['head'])): put(b); R[b] = R[par[b]] @ rz(q[1]) @ rx(q[0])
        for i, b in enumerate(('tail_01', 'tail_02', 'tail_03')): put(b); R[b] = R[par[b]] @ rx(k['tail'][0] * (.6, .1, .05)[i] * (1 if i == 0 else 1)) @ rz(k['tail'][1] * (1, .8, .6)[i])
        for n, (s, leg) in LEGS.items():
            q = 1 if s == 'l' else -1; f, o, u, pi = k[n]; a, b, c = (f'{x}_{s}' for x in leg[:3]); put(a); own_ = min(max(k['own'][0], 0), 1); W_ = I.to_quaternion().slerp(R['pelvis'].to_quaternion(), own_).to_matrix(); foot = W_ @ rx(pi); hoof = f'{leg[-1]}_{s}'
            T = (toe[n] + V(f, o * q, u)).lerp(P['pelvis'] + R['pelvis'] @ (toe[n] + V(f, o * q, u) - H['pelvis']), own_); F = T + foot @ (H[hoof] - toe[n]); up_ = R['pelvis']
            if n[0] == 'f':
                kn, e, d = limb(P[a], F, (H[b] - H[a]).length, (H[c] - H[b]).length, up_ @ V(1, 0, 0)); P[b], P[c] = kn, e; R[a] = (H[b] - H[a]).rotation_difference(kn - P[a]).to_matrix(); R[b] = (H[c] - H[b]).rotation_difference(e - kn).to_matrix(); R[c] = foot
            else:
                canon = H[c] - H[hoof]; near, far = (H[b] - H[a]).length, (H[c] - H[b]).length; rest = (H[c] - H[a]).length; v_ = W_.transposed() @ (F - P[a]); lean = math.degrees(math.atan2(v_.y - (H[hoof] - H[a]).y, H[a].z - H[hoof].z)); bend = min(max((H[hoof] - H[a]).length - (F - P[a]).length, 0), .5)
                goal = lean * .75 + bend * 70; ways = [(((P[a] - (F + up2 @ canon)).length - (rest - bend * .45)) ** 2 * 60 + (rad(t - goal)) ** 2 * 4 + (1e3 * max((P[a] - (F + up2 @ canon)).length - near - far + .004, 0) ** 2), t) for t in np.arange(-80, 100, .5) for up2 in [W_ @ rx(t)]]
                t = min(ways)[1]; cost = {w[1]: w[0] for w in ways}; a0, a1, a2 = cost.get(t - .5, 9), cost[t], cost.get(t + .5, 9); t += .25 * (a0 - a2) / max(a0 - 2 * a1 + a2, 1e-9)      # between the steps of the search
                Rc = W_ @ rx(t); hock = F + Rc @ canon; st, e, d = limb(P[a], hock, near, far, up_ @ V(1, 0, 0)); P[b], P[c] = st, e; R[a] = (H[b] - H[a]).rotation_difference(st - P[a]).to_matrix(); R[b] = (H[c] - H[b]).rotation_difference(e - st).to_matrix(); R[c] = Rc; R[hoof] = foot
            miss[n] = d
        # the rider: the saddle carries him, his back stays upright
        se = k['seat']; put('r_pelvis'); R['r_pelvis'] = R['spine_01'] @ rx(se[0] * .1); ride = R['r_pelvis']; put('r_spine'); R['r_spine'] = ride @ rz(se[1] * .4) @ ry(se[2] * .5) @ rx(se[0] * .5); put('r_chest'); R['r_chest'] = ride @ rz(se[1]) @ ry(se[2]) @ rx(se[0]); put('r_head'); R['r_head'] = R['r_chest'] @ rx(-se[0] * .7 + k['look'][0]) @ rz(-se[1] * .6 + k['look'][1])
        C, Q = R['r_chest'], P['r_chest'] + R['r_chest'] @ (cq - H['r_chest'])
        def arm(s, hand, point, goal, pole):
            u, f, h = f'r_upperarm_{s}', f'r_lowerarm_{s}', f'r_hand_{s}'; put(u); a, b = H[f] - H[u], H[h] - H[f]; to = goal - hand @ (point - H[h]); kn, e, d = limb(P[u], to, a.length, b.length, C @ pole); du, df = kn - P[u], e - kn; hinge = du.cross(df).normalized(); s0 = Vector((0, 0, 1 if s == 'r' else -1))
            fore = basis(df, hinge) @ basis(b, s0).inverted(); q = (hand @ fore.inverted()).to_quaternion(); x = df.normalized(); tw = 2 * math.atan2(Vector((q.x, q.y, q.z)).dot(x), q.w); tw = (tw + math.pi) % (2 * math.pi) - math.pi
            share = 1.0 if s == 'l' and SHIELD else .6; R[u] = Matrix.Rotation(tw * .15, 3, du.normalized()) @ basis(du, hinge) @ basis(a, s0).inverted(); R[f] = Matrix.Rotation(tw * share, 3, x) @ fore; P[f], P[h] = kn, e; R[h] = hand; miss[s] = d; miss['w' + s] = math.degrees((hand @ b).angle(df))
        arm('r', C @ basis(V(*k['up']), V(*k['edge'])) @ sword0, at_r, Q + C @ V(*k['hold']), V(*k['er']))
        fore = V(*k['left']) - (H['r_upperarm_l'] - cq) - V(-.12, .06, -.22); thumb = V(*k['lp']); arm('l', C @ basis(thumb, fore) @ basis(l['along'], (1, 0, 0)).inverted(), at_l, Q + C @ V(*k['left']), V(*k['le']))
        put('weapon_r'); R['weapon_r'] = R['r_hand_r']; return R, P, miss

    def key(f, R, P, prev, wp=None):
        for b in order:
            pa = par[b]; p = rig.pose.bones[b]; q = (AX[b].inverted() @ (R[pa].inverted() if pa else I) @ R[b] @ AX[b]).to_quaternion()
            if b in prev and q.dot(prev[b]) < 0: q.negate()
            prev[b] = q; p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=f)
        p = rig.pose.bones['pelvis']; p.location = P['pelvis'] - H['pelvis']; p.keyframe_insert('location', frame=f); w = rig.pose.bones['weapon_r']; base = P['r_hand_r'] + R['r_hand_r'] @ (H['weapon_r'] - H['r_hand_r']); w.location = AX['weapon_r'].inverted() @ R['r_hand_r'].inverted() @ ((wp if wp is not None else base) - base); w.keyframe_insert('location', frame=f)

    def body(f): sc.frame_set(f); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); return co.reshape(-1, 3)
    blade = [v.co - H['weapon_r'] for v, m in zip(mesh.data.vertices, main_) if m == 'weapon_r']
    for name in [*GAITS, *(c for c in CLIPS if CLIPS[c]['source'] in U['sheets'] or CLIPS[c]['source'] == 'stand')]:
        act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data.action = act; worst = {}; prev = {}; clip = GAITS.get(name) or CLIPS[name]; loop = name in GAITS or clip['loop']
        if name in GAITS: last = clip['frames'] + 1; states = {f: clip['beat']((f - 1) / clip['frames']) for f in range(1, last + 1)}
        else:
            ks = {f: {**REST, **k} for f, k in clip['keys'].items()}; xs = sorted(ks); last = xs[-1]; states = {f: {c: tuple(curve(xs, [ks[x][c][i] for x in xs], f) for i in range(len(REST[c]))) for c in REST} for f in range(1, last + 1)}
        lifts, loose = {}, clip.get('loose', 1e9); flying = None
        for turn_ in range(4 if 'settle' in clip else 1):
            prev = {}; flying = None
            for f, k in states.items():
                R, P, miss = solve(k, lifts.get(f, 0)); wp = None
                if f >= loose:                                                   # the sword leaves the hand, falls and lies flat
                    base = P['r_hand_r'] + R['r_hand_r'] @ (H['weapon_r'] - H['r_hand_r'])
                    if flying is None: flying = (base.copy(), R['r_hand_r'].to_quaternion(), f)
                    t = min((f - flying[2]) / 11, 1); flat = basis(V(.80, -.60, 0), V(.6, .8, 0)) @ sword0; Rw = flying[1].slerp(flat.to_quaternion(), horse.ramp(t, 0, 1)).to_matrix(); wp = flying[0].lerp(flying[0] + V(.55, -.30, 0), t); wp.z = flying[0].z * (1 - t * t); low = min((Rw @ b).z for b in blade); wp.z = max(wp.z, .004 - low); R['weapon_r'] = Rw
                for a, v in miss.items(): worst[a] = max(worst.get(a, (0, 0)), (round(v, 3), f)) if not (f >= loose and a in ('r', 'wr')) else worst.get(a, (0, 0))
                key(f, R, P, prev, wp)
            if 'settle' in clip and turn_ < 3:
                for f in states: low = body(f)[~under, 2].min(); w = min(max((f - clip['settle'] + 9) / 9, 0), 1); lifts[f] = lifts.get(f, 0) - low * (w if low > 0 else 1)
        n = {'stand': 1, **U['sheets']}[clip.get('source', 'w')] if name != 'Run' else 0
        info[name] = dict(frames=[1, last], fps=FPS, loop=loop, wbc2=clip.get('source', 'w' if name == 'Walk' else 'own'), wbc2Frames=[1 + round(i * (last - 1) / (n if loop else n - 1)) for i in range(n)], **({'strideMetres': round(clip['speed'] / 100 * clip['frames'] / FPS, 3), 'walkSpeed': clip['speed']} if name in GAITS else {}), **({'events': {e: clip[e] for e in ('hit', 'land') if e in clip}} if {'hit', 'land'} & set(clip) else {}))
        if name in GAITS: info[name]['hooves'] = dict(order=clip['order'], duty=clip['duty'])
        print('CLIP', name, last, {k: v for k, v in worst.items() if v[0] > .004})
    rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_start, sc.frame_end = 1, info['Idle']['frames'][1] - 1; sc.frame_set(1); json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, unit + '-clips.blend'), compress=True)


main()
