"""Key the clips of a rider and his horse (T607).

blender -b --factory-startup --python-exit-code 1 -P ride_clips.py -- <unit> <rig dir of ride.py> <out dir>
`MOUNT` in unit.py instead of `RIDE`: no rider (mount.py, T703); what is said of him has no effect.
The horse: hooves are placed on the ground and the legs follow them (front: shoulder, knee, fetlock; hind: hip, stifle, hock, fetlock). Its gaits are written as the
order of the four hooves; the ground they push back in a stance gives the speed. The rider: his seat gives with the back of the horse, the arms follow what they hold.
`lie` of Death: where the fallen weapon points and where its edge looks, for a head that is not flat as a sword is (T651). Every unit has the same movements (CLIPS); ../<unit>/animation/keys.py may change values: SPEED of the gaits in cm/s, CLIPS by name, KEYS single values of the keys of a clip: {clip: {frame: {...}}}.

Space of a key: (forward, left, up) in metres, degrees; yaw + turns left, pitch + front down, roll + leans to its left.
  body      pelvis of the horse: forward, left, up from rest; turn: yaw, pitch, roll of all; back, chest: more pitch, yaw of the spine; neck, head: pitch, yaw; tail: pitch, swing; jaw: + opens it, from the model (T677)
  fl fr hl hr   hoof: ahead, out, up of where it stands at rest, pitch (+ heel up)
  own       1 = the hooves go with the body instead of the ground
  seat      pitch, yaw, roll of the rider from the hips up; look: pitch, yaw of his head
  hold, up, edge    grip of the sword from his chest at rest, where it points, where its edge looks (the fingers); er elbow
  free      0 = the saddle carries him, 1 = he flies (T649): rp ahead, left, up of his hips from the saddle of a standing horse; rt yaw, pitch (+ on his face), twist round his
            own length (+ to his left), in the world
  ll lr     his legs from how he sits: swing back, out
  cape      his long cloak swung to his back, degrees, while he is free
  wing      a winged horse: lift of shoulder, elbow and wrist of both wings (+ up), sweep back; STAND in keys.py: values of REST of its own; BEAT: more keys of a gait by its phase
  left      left hand from his chest at rest; lp where its thumb points; le elbow
"""
import json, math, os, runpy, sys
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../pipeline/tools')]
import horse
from captured import curve

unit, src, out = sys.argv[sys.argv.index('--') + 1:][:3]; A = os.path.join(os.environ.get('KIT_UNITS', os.path.join(HERE, '..')), unit); D = runpy.run_path(A + '/rig/unit.py'); U, D = D['U'], D.get('RIDE') or D['MOUNT']; J = D['J']; O = runpy.run_path(A + '/animation/keys.py')
FPS, tau = 24, 2 * math.pi; sin, cos, rad = math.sin, math.cos, math.radians; SHIELD = bool(U.get('other')); V = lambda f, l, u: Vector((l, -f, u)); I = Matrix.Identity(3)
rx, ry, rz = (lambda a: Matrix.Rotation(rad(a), 3, 'X')), (lambda a: Matrix.Rotation(rad(a), 3, 'Y')), (lambda a: Matrix.Rotation(rad(a), 3, 'Z'))
LEGS = dict(fl=('l', horse.FRONT), fr=('r', horse.FRONT), hl=('l', horse.HIND), hr=('r', horse.HIND))
REST = dict(body=(0, 0, -.012), turn=(0, 0, 0), own=(0,), back=(0, 0), chest=(0, 0), neck=(0, 0), head=(0, 0), tail=(0, 0), jaw=(0,), fl=(0, 0, 0, 0), fr=(0, 0, 0, 0), hl=(0, 0, 0, 0), hr=(0, 0, 0, 0), seat=(0, 0, 0), look=(0, 0), free=(0,), rp=(0, 0, 0), rt=(0, 0, 0), ll=(0, 0), lr=(0, 0), cape=(0,),
            wing=(0, 0, 0, 0), hold=(.30, -.30, -.18), up=(.10, -.10, .98), edge=(1, .1, -.1), er=(-.5, -.8, -.3), left=(.36, .07, -.30) if not SHIELD else (.25, .28, -.30), lp=(.2, -.3, .9) if not SHIELD else (.22, -.1, 1), le=(-.4, .7, -.6))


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
        return h, 0, up * sin(math.pi * s ** .85) ** 1.25, (30 + FOLD[not front] * sin(math.pi * min(s * 1.25, 1))) * (1 - horse.ramp(s, .35, .95)) - 6 * sin(math.pi * s) * s
    def beat(w):
        t = tau * w; k = {n: leg(w - o, n[0] == 'f', OFF[n]) for n, o in zip(LEGS, order)}
        return dict(REST, body=(0, sway * sin(t), -drop + bob[0] * cos(bob[1] * t - bob[2])), turn=(0, pitch[0] * sin(pitch[1] * t - pitch[2]), sway * 40 * sin(t)), back=(-.3 * pitch[0] * sin(pitch[1] * t - pitch[2] - .5), 0), chest=(-.3 * pitch[0] * sin(pitch[1] * t - pitch[2] - .7), 0),
                    neck=(nod[0] - nod[1] * sin(pitch[1] * t - pitch[2] - .6), 0), head=(nod[2] - .6 * nod[1] * sin(pitch[1] * t - pitch[2] - 1), 0), tail=(tail[0] + 6 * sin(pitch[1] * t - 1.5), tail[1] * sin(t - .8)),
                    seat=(sword['lean'] - .55 * pitch[0] * sin(pitch[1] * t - pitch[2] - .3), sway * 60 * sin(t - .5), -sway * 30 * sin(t)), look=(-.6 * sword['lean'], 0),
                    hold=tuple(a + b for a, b in zip(sword['hold'], (0, 0, -.35 * bob[0] * cos(bob[1] * t - bob[2] - .8)))), up=sword['up'], edge=sword['edge'], **k, **sword.get('more', {}))
    return dict(frames=frames, beat=beat, speed=speed, order=order, duty=duty)


HOCK, FOLD = O.get('HOCK', (.75, 70)), O.get('FOLD', (75, 60))      # keys.py: how far the hind foot leans with the leg and lifts its heel as the leg bends; degrees a lifted foot folds back, front and hind (T703)
OFF = {}                                                                         # the hooves of a gait start from under the joints, not from where the drawing has them
for n, (s, leg) in LEGS.items(): q = horse.own(J, s); OFF[n] = q[leg[-1]][1] - (.5 * (J['upperarm'][1] + q['hand'][1]) * 0 + J['upperarm'][1] - .02 if n[0] == 'f' else J['thigh'][1] + .10)       # forward is -y
S_ = O.get('SPEED', {}); RIDING = dict(lean=9, hold=(.33, -.31, -.20), up=(.42, -.12, .90), edge=(.90, .1, -.42)); EASY = dict(lean=1, hold=REST['hold'], up=REST['up'], edge=REST['edge'])
SHAPE = ('order', 'duty', 'lift', 'bob', 'pitch', 'sway', 'nod', 'drop', 'near', 'tail', 'sword')      # GAIT in keys.py: values of a gait by name, for an animal that is no horse (T677)
def shaped(name, frames, speed, *v): g = {**dict(zip(SHAPE, v)), **O.get('GAIT', {}).get(name, {})}; return gait(g.pop('frames', frames), S_.get(name, speed), **g)
GAITS = {'Walk': shaped('Walk', 28, 115, (.75, .25, .5, 0), .62, (.14, .10), (.012, 2, .6), (1.2, 2, 1.0), .034, (4, 3, 2), .035, (-.06, 0), (6, 5), EASY),
         'Run': shaped('Run', 15, 600, (.52, .38, .12, 0), .20, (.30, .24), (.055, 1, 2.6), (6, 1, .3), .006, (14, 7, -4), .075, (-.02, .08), (58, 4), RIDING)}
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
    # Not after WBC2 (owner, 2026-12-29, T649): struck at speed, the forelegs give way and the chest strikes the ground; he is thrown over the right shoulder of his horse, lands on
    # his own right shoulder and rolls on his back. The horse rolls on its left side, away from him, kicks once more, lifts its head and lies still.
    'Death': dict(source='own', loop=False, land=27, settle=31, touch=27, loose=15, toss=(-.40, -1.15), keys={
        1: {}, 4: dict(body=(-.05, 0, .0), turn=(0, -6, 0), neck=(-14, 5), head=(-12, 4), tail=(12, 6), fl=(.08, 0, .16, 34), fr=(.02, 0, .10, 24), seat=(-14, 8, 3), look=(-12, 0), hold=(.18, -.46, .02), up=(-.10, -.55, .82), left=(.30, .34, -.10)),
        9: dict(body=(.04, 0, -.06), turn=(0, 9, 0), neck=(2, 2), head=(-10, 2), tail=(24, 4), fl=(-.12, 0, .12, 60), fr=(-.20, 0, .16, 70), seat=(4, 4, -4), look=(-6, 0), hold=(.30, -.46, .06), up=(.35, -.65, .65), left=(.36, .36, .0)),
        14: dict(body=(.14, 0, -.10), turn=(1, 23, 3), neck=(2, 0), head=(-12, 0), tail=(36, -4), fl=(-.40, 0, .06, 96), fr=(-.34, 0, .08, 98), hl=(.10, 0, 0, 14), hr=(.16, 0, 0, 14), seat=(26, 0, -8), look=(-10, 0), free=(0,), rp=(.22, 0, -.20), rt=(-2, 40, 0), er=(-.3, -1, -.1), hold=(.42, -.40, .16), up=(.70, -.50, .50), left=(.40, .34, .08)),
        18: dict(body=(.24, .02, -.18), turn=(0, 32, 9), neck=(-6, 0), head=(-14, 0), tail=(40, -8), own=(0,), fl=(-.42, 0, .05, 100), fr=(-.34, 0, .06, 100), hl=(.18, 0, .0, 24), hr=(.24, 0, .0, 24), free=(1,), rp=(.62, -.20, -.10), rt=(-4, 62, 14), seat=(6, 0, 0), look=(-16, 0), ll=(14, 0), lr=(20, 0), er=(-.3, -1, -.1), hold=(.40, -.42, .22), left=(.34, .36, .02), cape=(6,)),
        22: dict(body=(.30, .12, -.32), turn=(-3, 25, 26), neck=(4, 0), head=(-6, 0), tail=(30, -8), own=(.4,), fl=(-.36, 0, .12, 96), fr=(-.22, 0, .18, 90), hl=(.16, 0, .08, 34), hr=(.14, 0, .10, 40), free=(1,), rp=(1.02, -.56, -.42), rt=(-9, 84, 46), seat=(10, 0, 0), look=(0, 0), ll=(30, 0), lr=(34, 0), er=(-.3, -1, -.1), hold=(.38, -.36, .24), left=(.30, .30, -.10), cape=(12,)),
        27: dict(body=(.32, .42, -.62), turn=(-6, 11, 62), neck=(10, 2), head=(0, 0), tail=(26, 6), own=(.85,), fl=(-.12, 0, .24, 72), fr=(.02, 0, .28, 60), hl=(.14, 0, .16, 34), hr=(.10, 0, .14, 34), free=(1,), rp=(1.40, -.96, -1.36), rt=(-14, 92, 88), seat=(12, 0, -8), look=(16, 0), ll=(14, -6), lr=(26, 0), er=(.6, -1, .1), hold=(.30, -.40, .16), left=(.26, .28, -.22), cape=(16,)),
        32: dict(body=(.33, .56, -.82), turn=(-8, 3, 86), neck=(12, 6), head=(2, 2), tail=(28, 10), own=(1,), fl=(.10, 0, .20, 46), fr=(.16, 0, .20, 40), hl=(.18, 0, .10, 24), hr=(.12, 0, .10, 24), free=(1,), rp=(1.56, -1.20, -1.45), rt=(-17, 90, 128), seat=(4, 0, -4), look=(8, 0), ll=(12, -10), lr=(22, 2), er=(.6, -1, .1), hold=(.12, -.48, .10), left=(.24, .24, -.26), cape=(16,)),
        36: dict(body=(.33, .56, -.80), turn=(-8, 2, 81), neck=(14, 0), head=(4, 0), tail=(28, 6), own=(1,), fl=(.04, 0, .24, 54), fr=(.20, 0, .16, 34), hl=(.12, 0, .14, 30), hr=(.20, 0, .10, 20), free=(1,), rp=(1.62, -1.33, -1.45), rt=(-19, 90, 160), seat=(-2, 0, 0), look=(-4, 10), ll=(18, -12), lr=(12, 4), er=(.6, -1, .1), hold=(.02, -.52, .04), left=(.23, .20, -.28), cape=(16,)),
        41: dict(body=(.33, .56, -.80), turn=(-8, 2, 85), neck=(12, -10), head=(0, -8), tail=(30, -4), own=(1,), fl=(.10, 0, .20, 46), fr=(.04, 0, .26, 60), hl=(.16, 0, .12, 26), hr=(.0, 0, .20, 44), free=(1,), rp=(1.63, -1.37, -1.45), rt=(-20, 90, 170), seat=(-4, 0, 0), look=(-6, 22), ll=(22, -12), lr=(10, 6), er=(.6, -1, .1), hold=(-.04, -.54, .02), left=(.22, .18, -.28), cape=(16,)),
        47: dict(body=(.33, .56, -.80), turn=(-8, 2, 85), neck=(8, -16), head=(-4, -10), tail=(32, 4), own=(1,), fl=(.06, 0, .22, 50), fr=(.14, 0, .20, 44), hl=(.14, 0, .13, 28), hr=(.18, 0, .12, 24), free=(1,), rp=(1.63, -1.37, -1.45), rt=(-20, 90, 168), seat=(-4, 0, 0), look=(-6, 26), ll=(23, -12), lr=(10, 6), er=(.6, -1, .1), hold=(-.04, -.54, .02), left=(.22, .17, -.29), cape=(16,)),
        57: dict(body=(.33, .56, -.80), turn=(-8, 2, 85), neck=(16, 2), head=(4, 2), tail=(34, 0), own=(1,), fl=(.10, 0, .20, 46), fr=(.08, 0, .24, 54), hl=(.15, 0, .13, 27), hr=(.12, 0, .15, 32), free=(1,), rp=(1.63, -1.37, -1.45), rt=(-20, 90, 168), seat=(-4, 0, 0), look=(-6, 28), ll=(24, -12), lr=(10, 6), er=(.6, -1, .1), hold=(-.04, -.54, .02), left=(.22, .16, -.30), cape=(16,)),
        72: dict(body=(.33, .56, -.80), turn=(-8, 2, 85), neck=(16, 2), head=(4, 2), tail=(34, 0), own=(1,), fl=(.10, 0, .20, 46), fr=(.08, 0, .24, 54), hl=(.15, 0, .13, 27), hr=(.12, 0, .15, 32), free=(1,), rp=(1.63, -1.37, -1.45), rt=(-20, 90, 168), seat=(-4, 0, 0), look=(-6, 28), ll=(24, -12), lr=(10, 6), er=(.6, -1, .1), hold=(-.04, -.54, .02), left=(.22, .16, -.30), cape=(16,))}),
}
REST.update(O.get('STAND', {}))                                                  # how this unit stands, where it is not as the others (T651)
for n_, more_ in O.get('BEAT', {}).items(): GAITS[n_]['beat'] = (lambda b0, m: lambda w: {**b0(w), **m(w)})(GAITS[n_]['beat'], more_)      # more of a gait, by its phase 0..1: a wing beat
for k, v in O.get('CLIPS', {}).items(): CLIPS[k] = {**CLIPS.get(k, {}), **v}
for k, v in O.get('KEYS', {}).items(): CLIPS[k]['keys'] = {f: {**CLIPS[k]['keys'].get(f, {}), **v.get(f, {})} for f in sorted({*CLIPS[k]['keys'], *v})}


def main():
    os.makedirs(out, exist_ok=True); grip = json.load(open(os.path.join(src, 'grip.json'))); bpy.ops.wm.open_mainfile(filepath=os.path.join(src, unit + '.blend')); rig, mesh, sc = bpy.data.objects['Armature'], bpy.data.objects[D['name']], bpy.context.scene; sc.render.fps = FPS; rig.animation_data_create()
    H = {b.name: b.head_local.copy() for b in rig.data.bones}; AX = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}; par = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}; order = [b.name for b in rig.data.bones]
    for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'
    RIDER = grip.get('rider', True)
    if not RIDER: CLIPS['Death'].pop('loose', None)
    if not RIDER:                                                                # somebody who is not there: his bones have a place, no skin and no keys
        for k, at, up_ in (('r_pelvis', (0, 0, .3), 'spine_01'), ('r_spine', (0, 0, .4), 'r_pelvis'), ('r_chest', (0, 0, .6), 'r_spine'), ('r_head', (0, 0, .9), 'r_chest'), *((f'r_{b}_{s}', (q * x, 0, z), u + (f'_{s}' if u.endswith('arm') else '')) for s, q in (('l', 1), ('r', -1)) for b, x, z, u in (('leg', .15, .2, 'r_pelvis'), ('upperarm', .2, .8, 'r_chest'), ('lowerarm', .5, .8, 'r_upperarm'), ('hand', .75, .8, 'r_lowerarm'))), ('weapon_r', (-.8, 0, .8), 'r_hand_r')): H[k] = H['spine_01'] + Vector(at); AX[k] = I.copy(); par[k] = up_
        grip = dict(staff=dict(up=(0, -1, 0), front=(-1, 0, 0), at=H['weapon_r']), l=dict(along=(0, -1, 0), at=H['r_hand_l']))
    H.update({k: Vector(v) for k, v in grip.get('drop', {}).items()})            # joints without a bone
    par.update({k: v for k, v in dict(r_leg_l='r_pelvis', r_leg_r='r_pelvis', r_spine='r_pelvis', r_head='r_chest', weapon_r='r_hand_r').items() if k not in par})      # a unit without these bones (T651)
    g, l = grip['staff'], grip['l']; sword0, left0 = basis(g['up'], g['front']).inverted(), basis(l['along'], (0, 0, 1)).inverted(); at_r, at_l = Vector(g['at']), Vector(l['at']); cq = Vector((0, H['r_chest'].y, H['r_upperarm_l'].z)); info = {}
    part = np.array([d.value for d in mesh.data.attributes['part'].data]); names = {x.index: x.name for x in mesh.vertex_groups}; main_ = np.array([names[max(v.groups, key=lambda q: q.weight).group] for v in mesh.data.vertices]); co0 = np.array([v.co for v in mesh.data.vertices])
    toe = {}                                                                     # the front edge of each hoof on the ground
    for n, (s, leg) in LEGS.items(): k = np.isin(main_, [f'{b}_{s}' for b in leg]) & (co0[:, 2] < .045); c = co0[k]; toe[n] = Vector((c[:, 0].mean(), c[:, 1].min() + .02, 0))
    for n, (s, leg) in LEGS.items(): toe[n].y = max(toe[n].y, H[f'{leg[-1]}_{s}'].y - float(np.broadcast_to(D.get('toe', 9), 2)[int(n[0] == 'h')]))      # `toe` in RIDE: at most so far ahead of the fetlock, or (front, hind): hooves under long hair, long hooves (T651)
    mount, core = part == 1, (part == 0) & np.isin(main_, ['r_pelvis', 'r_spine', 'r_chest', 'r_head', 'r_leg_l', 'r_leg_r', 'r_upperarm_l', 'r_upperarm_r', 'r_lowerarm_l', 'r_lowerarm_r'])      # each of them comes to rest on the ground by itself

    trunk = mount & np.isin(main_, ['pelvis', 'spine_01', 'spine_02', 'upperarm_l', 'upperarm_r', 'thigh_l', 'thigh_r'])  # `trunk` of Death: the beast comes to rest on it, not on whatever hangs lowest, the edge of a strap neither; its legs are keyed to lie (T677)

    def solve(k, lift, rise=0):
        R, P = {'root': I.copy()}, {}; put = lambda b: P.__setitem__(b, P[par[b]] + R[par[b]] @ (H[b] - H[par[b]])); y, p, r = k['turn']; P['root'] = Vector()
        R['pelvis'] = rz(y) @ ry(r) @ rx(p); P['pelvis'] = H['pelvis'] + V(*k['body']) + Vector((0, 0, lift)); miss = {}
        for b, q in (('spine_01', (k['back'][0] * .5, k['back'][1] * .5)), ('spine_02', (k['back'][0] * .5 + k['chest'][0], k['back'][1] * .5 + k['chest'][1])), ('neck_01', k['neck']), ('head', k['head'])): put(b); R[b] = R[par[b]] @ rz(q[1]) @ rx(q[0])
        if 'jaw' in H: put('jaw'); R['jaw'] = R['head'] @ rx(k['jaw'][0])
        for i, b in enumerate(b_ for b_ in ('tail_01', 'tail_02', 'tail_03') if b_ in H): put(b); R[b] = R[par[b]] @ rx(k['tail'][0] * (.6, .1, .1)[i]) @ rz(k['tail'][1] * (1, .8, .8)[i])
        for s, q in (('l', 1), ('r', -1)) if 'wing_l_01' in H else ():                     # wings: lift of shoulder, elbow, wrist (+ up) and sweep back, both sides alike
            for i, t in enumerate(k['wing'][:3]): b = f'wing_{s}_0{i + 1}'; put(b); R[b] = R[par[b]] @ (rz(q * k['wing'][3]) if not i else I) @ ry(-q * t)
        for n, (s, leg) in LEGS.items():
            q = 1 if s == 'l' else -1; f, o, u, pi = k[n]; a, b, c = (f'{x}_{s}' for x in leg[:3]); put(a); own_ = min(max(k['own'][0], 0), 1); W_ = I.to_quaternion().slerp(R['pelvis'].to_quaternion(), own_).to_matrix(); foot = W_ @ rx(pi); hoof = f'{leg[-1]}_{s}'
            T = (toe[n] + V(f, o * q, u)).lerp(P['pelvis'] + R['pelvis'] @ (toe[n] + V(f, o * q, u) - H['pelvis']), own_); F = T + foot @ (H[hoof] - toe[n]); up_ = R['pelvis']
            if n[0] == 'f':
                kn, e, d = limb(P[a], F, (H[b] - H[a]).length, (H[c] - H[b]).length, (up_ @ Vector((1, 0, 0))).cross(F - P[a]) if D.get('elbow') else up_ @ V(1, 0, 0)); P[b], P[c] = kn, e; R[a] = (H[b] - H[a]).rotation_difference(kn - P[a]).to_matrix(); R[b] = (H[c] - H[b]).rotation_difference(e - kn).to_matrix(); R[c] = foot
            else:
                canon = H[c] - H[hoof]; near, far = (H[b] - H[a]).length, (H[c] - H[b]).length; rest = (H[c] - H[a]).length; v_ = W_.transposed() @ (F - P[a]); lean = math.degrees(math.atan2(v_.y - (H[hoof] - H[a]).y, H[a].z - H[hoof].z)); bend = min(max((H[hoof] - H[a]).length - (F - P[a]).length, 0), .5)
                goal = lean * HOCK[0] + bend * HOCK[1]; ways = [(((P[a] - (F + up2 @ canon)).length - (rest - bend * .45)) ** 2 * 60 + (rad(t - goal)) ** 2 * 4 + (1e3 * max((P[a] - (F + up2 @ canon)).length - near - far + .004, 0) ** 2), t) for t in np.arange(-80, 100, .5) for up2 in [W_ @ rx(t)]]
                t = min(ways)[1]; cost = {w[1]: w[0] for w in ways}; a0, a1, a2 = cost.get(t - .5, 9), cost[t], cost.get(t + .5, 9); t += .25 * (a0 - a2) / max(a0 - 2 * a1 + a2, 1e-9)      # between the steps of the search
                Rc = W_ @ rx(t); hock = F + Rc @ canon; st, e, d = limb(P[a], hock, near, far, up_ @ V(1, 0, 0)); P[b], P[c] = st, e; R[a] = (H[b] - H[a]).rotation_difference(st - P[a]).to_matrix(); R[b] = (H[c] - H[b]).rotation_difference(e - st).to_matrix(); R[c] = Rc; R[hoof] = foot
            miss[n] = d
        # the rider: the saddle carries him, his back stays upright, until he is thrown
        se = k['seat']; put('r_pelvis'); R['r_pelvis'] = R['spine_01'] @ rx(se[0] * .1); fly = min(max(k['free'][0], 0), 1)
        if fly: y, p, t = k['rt']; R['r_pelvis'] = R['r_pelvis'].to_quaternion().slerp((rz(y) @ rx(p) @ rz(t)).to_quaternion(), fly).to_matrix(); P['r_pelvis'] = P['r_pelvis'].lerp(H['r_pelvis'] + V(*k['rp']) + Vector((0, 0, rise)), fly)
        for s, q in (('l', 1), ('r', -1)): put(f'r_leg_{s}'); R[f'r_leg_{s}'] = R['r_pelvis'] @ ry(-q * k['l' + s][1]) @ rx(k['l' + s][0])
        ride = R['r_pelvis']; put('r_spine'); R['r_spine'] = ride @ rz(se[1] * .4) @ ry(se[2] * .5) @ rx(se[0] * .5); put('r_chest'); R['r_chest'] = ride @ rz(se[1]) @ ry(se[2]) @ rx(se[0]); put('r_head'); R['r_head'] = R['r_chest'] @ rx(-se[0] * .7 + k['look'][0]) @ rz(-se[1] * .6 + k['look'][1])
        C, Q = R['r_chest'], P['r_chest'] + R['r_chest'] @ (cq - H['r_chest'])
        def arm(s, hand, point, goal, pole):
            if fly: goal = Vector((goal.x, goal.y, max(goal.z, .095)))            # a hand lies on the ground, not in it
            u, f, h = f'r_upperarm_{s}', f'r_lowerarm_{s}', f'r_hand_{s}'; put(u); a, b = H[f] - H[u], H[h] - H[f]; to = goal - hand @ (point - H[h]); kn, e, d = limb(P[u], to, a.length, b.length, C @ pole); du, df = kn - P[u], e - kn; hinge = du.cross(df).normalized(); s0 = Vector((0, 0, 1 if s == 'r' else -1))
            fore = basis(df, hinge) @ basis(b, s0).inverted(); q = (hand @ fore.inverted()).to_quaternion(); x = df.normalized(); tw = 2 * math.atan2(Vector((q.x, q.y, q.z)).dot(x), q.w); tw = (tw + math.pi) % (2 * math.pi) - math.pi
            share = 1.0 if s == 'l' and SHIELD else .6; R[u] = Matrix.Rotation(tw * .15, 3, du.normalized()) @ basis(du, hinge) @ basis(a, s0).inverted(); R[f] = Matrix.Rotation(tw * share, 3, x) @ fore; P[f], P[h] = kn, e; R[h] = hand; miss[s] = d; miss['w' + s] = math.degrees((hand @ b).angle(df))
        arm('r', C @ basis(V(*k['up']), V(*k['edge'])) @ sword0, at_r, Q + C @ V(*k['hold']), V(*k['er']))
        fore = V(*k['left']) - (H['r_upperarm_l'] - cq) - V(-.12, .06, -.22); thumb = V(*k['lp']); arm('l', C @ basis(thumb, fore) @ basis(l['along'], (1, 0, 0)).inverted(), at_l, Q + C @ V(*k['left']), V(*k['le']))
        put('weapon_r'); R['weapon_r'] = R['r_hand_r']
        if 'r_cape' in H:                                                        # his cloak lies on the croup; behind him when he is thrown
            put('r_cape'); end = Vector((0, H['pelvis'].y, H['r_cape'].z - .40)); to = P['pelvis'] + R['pelvis'] @ (end - H['pelvis']) - P['r_cape']; on = (end - H['r_cape']).rotation_difference(to)
            R['r_cape'] = on.slerp((R['r_chest'] @ rx(-k['cape'][0])).to_quaternion(), fly).to_matrix()
        return R, P, miss

    def key(f, R, P, prev, wp=None):
        for b in order:
            pa = par[b]; p = rig.pose.bones[b]; q = (AX[b].inverted() @ (R[pa].inverted() if pa else I) @ R[b] @ AX[b]).to_quaternion()
            if b in prev and q.dot(prev[b]) < 0: q.negate()
            prev[b] = q; p.rotation_quaternion = q; p.keyframe_insert('rotation_quaternion', frame=f)
        p = rig.pose.bones['pelvis']; p.location = P['pelvis'] - H['pelvis']; p.keyframe_insert('location', frame=f)
        if not RIDER: return
        p = rig.pose.bones['r_pelvis']; p.location = AX['r_pelvis'].inverted() @ R['spine_01'].inverted() @ (P['r_pelvis'] - (P['spine_01'] + R['spine_01'] @ (H['r_pelvis'] - H['spine_01']))); p.keyframe_insert('location', frame=f)
        if 'weapon_r' not in AX: return
        w = rig.pose.bones['weapon_r']; base = P['r_hand_r'] + R['r_hand_r'] @ (H['weapon_r'] - H['r_hand_r']); w.location = AX['weapon_r'].inverted() @ R['r_hand_r'].inverted() @ ((wp if wp is not None else base) - base); w.keyframe_insert('location', frame=f)

    def body(f): sc.frame_set(f); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); return co.reshape(-1, 3)
    blade = [v.co - H['weapon_r'] for v, m in zip(mesh.data.vertices, main_) if m == 'weapon_r']
    for name in [*GAITS, *(c for c in CLIPS if CLIPS[c]['source'] in U.get('sheets', {}) or CLIPS[c]['source'] in ('stand', 'own'))]:
        act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data.action = act; worst = {}; prev = {}; clip = GAITS.get(name) or CLIPS[name]; loop = name in GAITS or clip['loop']
        if name in GAITS: last = clip['frames'] + 1; states = {f: clip['beat']((f - 1) / clip['frames']) for f in range(1, last + 1)}
        else:
            ks = {f: {**REST, **k} for f, k in clip['keys'].items()}; xs = sorted(ks); last = xs[-1]; states = {f: {c: tuple(curve(xs, [ks[x][c][i] for x in xs], f) for i in range(len(REST[c]))) for c in REST} for f in range(1, last + 1)}
        lifts, rises, first, loose = {}, {}, {}, clip.get('loose', 1e9); flying = None
        for turn_ in range(6 if 'settle' in clip else 1):
            prev = {}; flying = None
            for f, k in states.items():
                R, P, miss = solve(k, lifts.get(f, 0), rises.get(f, 0)); wp = None
                if f >= loose:                                                   # the sword leaves the hand, falls and lies flat
                    base = P['r_hand_r'] + R['r_hand_r'] @ (H['weapon_r'] - H['r_hand_r'])
                    if flying is None: flying = (base.copy(), R['r_hand_r'].to_quaternion(), f)
                    t = min((f - flying[2]) / 11, 1); flat = basis(*(V(*q) for q in clip.get('lie', ((.80, -.60, 0), (.6, .8, 0))))) @ sword0; Rw = flying[1].slerp(flat.to_quaternion(), horse.ramp(t, 0, 1)).to_matrix(); wp = flying[0].lerp(flying[0] + V(*clip['toss'], 0), t); wp.z = flying[0].z * (1 - t * t); low = min((Rw @ b).z for b in blade); wp.z = max(wp.z, .004 - low); R['weapon_r'] = Rw
                for a, v in miss.items(): worst[a] = max(worst.get(a, (0, 0)), (round(v, 3), f)) if not (f >= loose and a in ('r', 'wr')) else worst.get(a, (0, 0))
                key(f, R, P, prev, wp)
            if 'settle' in clip and turn_ < 5:
                for f, k in states.items():
                    c = body(f)[:, 2]
                    for who, up, rest in ((mount, lifts, clip['settle']), (core, rises, clip['touch'])):
                        if not who.any(): continue
                        if who is core and k['free'][0] < .999: continue
                        low = c[who].min(); w = min(max((f - rest + 5) / 5, 0), 1); low = low * (1 - w) + np.partition(c[trunk], 2)[2] * w if who is mount and clip.get('trunk') else low; air = first.setdefault((who is core, f), max(low, 0)); up[f] = up.get(f, 0) - (low - air * (1 - w) if w or low < 0 else 0)      # w: how much of his height over the ground is gone
        n = {'stand': 1, 'own': 0, **U.get('sheets', {})}.get(clip.get('source', 'w'), 0) if name != 'Run' else 0      # a unit without sheets is not made after the sprites (T651)
        info[name] = dict(frames=[1, last], fps=FPS, loop=loop, wbc2=clip.get('source', 'w' if name == 'Walk' else 'own'), wbc2Frames=[1 + round(i * (last - 1) / (n if loop else n - 1)) for i in range(n)], **({'strideMetres': round(clip['speed'] / 100 * clip['frames'] / FPS, 3), 'walkSpeed': clip['speed']} if name in GAITS else {}), **({'events': {e: clip[e] for e in ('hit', 'loose', 'land', 'burst') if e in clip}} if {'hit', 'loose', 'land', 'burst'} & set(clip) else {}))
        if name in GAITS: info[name]['hooves'] = dict(order=clip['order'], duty=clip['duty'])
        print('CLIP', name, last, {k: v for k, v in worst.items() if v[0] > .004})
    rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_start, sc.frame_end = 1, info['Idle']['frames'][1] - 1; sc.frame_set(1); json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, unit + '-clips.blend'), compress=True)


main()
