"""Key the clips of the Dwarf Ballista after the WBC2 unit ADNX (T316).

blender -b --factory-startup --python-exit-code 1 -P make_clips.py -- <dir of rig/body: ballista.blend> <out dir>
Each clip is a function of the frame that returns the state of the machine; every frame is keyed.
Bones and axes are in ../rig/machine.py. A state:
  body    nose down, left side down, turn (degrees), then left, back, up (metres)
  stock   nose down, turn      winch  degrees      limbs  bend of the three bones of a limb, + draws the tips back
  broken  degrees the left limb hangs down
  cock    1 = string in the lock, 0 = straight between the tips; buzz: metres it swings past that line
  bolt    size, metres forward along the stock      wheels  one roll for all, degrees, + forward
  back    metres the whole machine has rolled back (the wheels turn with it)
  loose   Death only: wheel -> (x, y, heading, tilt outward, roll); its height comes from the mesh, on the ground
"""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../../../../pipeline/tools'), os.path.join(HERE, '../rig')]
from captured import curve
from machine import BONES, HUBS, PARTS
FPS, RADIUS, TIP = 24, .375, V((.8728, -.6541, 1.4504))                                         # TIP: where the string holds the left limb
rad, wave = math.radians, lambda a: math.sin(2 * math.pi * a)
fall = lambda f, a, b: min(max((f - a) / (b - a), 0), 1) ** 2                                     # drops faster and faster, stops dead
glide = lambda f, a, b: 1 - (1 - min(max((f - a) / (b - a), 0), 1)) ** 2                          # starts fast, comes to rest
hop = lambda f, a, b, high: high * 4 * (f - a) * (b - f) / (b - a) ** 2 if a < f < b else 0
ring = lambda f, a, high, every, fade: high * math.cos(2 * math.pi * (f - a) / every) * math.exp(-(f - a) / fade) if f >= a else 0
keys = lambda f, *k: curve([a for a, _ in k], [b for _, b in k], f)
REST = dict(body=(0, 0, 0, 0, 0, 0), stock=(0, 0), winch=0, limbs=(0, 0, 0), broken=0, cock=1, buzz=0, bolt=(1, 0), wheels=0, back=0, loose=None)


def idle(f):
    """WBC2: it stands dead still. Ours only creaks under the pull of the bow."""
    w = (f - 1) / 72; s = (1 - math.cos(2 * math.pi * w)) / 2; t = math.sin(math.pi * w) ** 2 * wave(3 * w)
    return dict(limbs=(.7 * s, 1.1 * s, 1.3 * s), winch=-5 * s, body=(-.18 * s, .12 * t, 0, 0, 0, 0), stock=(.25 * s, 0))


def roll(n, pitch, lean, bump, shake):
    """One turn of the wheels. In WBC2 only they move; the carriage rattles a little, more when it is fast."""
    def at(f):
        w = (f - 1) / n
        return dict(wheels=360 * w, body=(pitch * (.6 * wave(w) + .4 * wave(3 * w + .2)), lean * (.7 * wave(w + .3) + .3 * wave(2 * w + .1)), 0, 0, 0, bump * (.5 + .5 * wave(2 * w + .4))),
                    stock=(pitch * .5 * wave(3 * w + .45), 0), limbs=[shake * k * wave(3 * w + .1 - .06 * i) for i, k in enumerate((.5, 1, 1.4))], winch=shake * 2 * wave(2 * w))
    return at


SHOT = 32                                                                                         # the first frame without the bolt
def attack(f):
    """Sheet f: the winch turns and the bow closes, the bolt leaves on frame 11 of 16, the bow springs wide open. The reload is ours."""
    if f < SHOT:
        pull = sum(glide(f, a, a + 5) for a in (3, 9, 15, 21)) / 4; hold = .5 * wave(f / 3) * fall(f, 24, 31)
        return dict(limbs=(8 * pull, 12 * pull + hold, 11 * pull + hold), winch=-190 * pull, body=(-.7 * pull, .25 * wave(f / 6) * pull * (1 - pull), 0, 0, 0, 0), stock=(.5 * pull, 0))
    a = [k + ring(f, SHOT, r, 5, 3) for k, r in ((-9, -2), (-14, -3.5), (-12, -5))]; load = sum(glide(f, b, b + 4) for b in (39, 43, 47)) / 3
    kick = keys(f, (SHOT - 1, 0), (SHOT + 3, .055), (SHOT + 6, .055), (46, 0), (51, 0))
    return dict(limbs=[x * (1 - load) for x in a], cock=load, buzz=ring(f, SHOT, -.10, 4, 3) * (1 - load), winch=-190 - 170 * load, back=kick, bolt=(keys(f, (46, 0), (50, 1), (51, 1)) if f >= 46 else 0, 0),
                body=(ring(f, SHOT + 1, -2.4, 9, 5) * (1 - load), 0, 0, 0, 0, 0), stock=(ring(f, SHOT + 1, -1.6, 7, 4) * (1 - load), 0))


def death(f):
    """WBC2 shows a cloud of dust and splinters (sheet d) and nothing left. Ours breaks its front axle, then the rear one, and lies there."""
    front, rear = fall(f, 4, 11), fall(f, 15, 21); fr, rl = glide(f, 9, 32), glide(f, 18, 38); wob = lambda a: ring(f, a, 5, 5, 4) if f >= a else 0
    out = lambda a, b: glide(f, a, b)
    loose = {'wheel_fl': (.7875 + .46 * out(4, 12), -.84 - .10 * out(4, 12), 10 * out(4, 14), 84 * fall(f, 4, 13) - abs(wob(13)), 20 * out(1, 9)),
             'wheel_fr': (-.7875 - .40 * out(8, 18), -.84 - .34 * fr, 24 * fr, 0, 55 * fr),
             'wheel_rl': (.7875 + .40 * out(14, 24), .8475 + .36 * rl, -18 * rl, 0, -55 * rl),
             'wheel_rr': (-.7875 - .48 * out(14, 22), .8475 + .12 * out(14, 22), -12 * out(14, 24), 85 * fall(f, 14, 23) - abs(wob(23)), 0)}
    jolt = hop(f, 1, 5, 1)
    return dict(body=(-2.5 * jolt + 8.5 * front - 9.7 * rear, 5.5 * front - 2.5 * rear + hop(f, 21, 26, 1.2), 2.5 * rear, 0, .03 * front, .02 * jolt - .13 * front - .4 * rear + hop(f, 11, 15, .03) + hop(f, 21, 26, .045)),
                stock=(9 * fall(f, 5, 12) + ring(f, 12, 3, 6, 3) + ring(f, 21, 3, 6, 3), 5 * out(6, 14)), winch=-60 * out(5, 20), limbs=[k * out(4, 6) + ring(f, 6, r, 5, 3) for k, r in ((-9, -2), (-14, -3), (-12, -4))],
                broken=44 * fall(f, 9, 14) + ring(f, 14, 5, 5, 4), cock=1 - out(4, 6), bolt=(1, 0), loose=loose, spill=(5, 17))


CLIPS = {'Idle': dict(at=idle, frames=73, loop=True, wbc2='stand', wbc2Frames=[1]),
         'Walk': dict(at=roll(38, .55, .5, .008, .7), frames=39, loop=True, wbc2='w', turns=1),
         'Run': dict(at=roll(19, 1.1, 1.0, .018, 1.5), frames=20, loop=True, wbc2='w', turns=1),
         'Attack': dict(at=attack, frames=51, loop=False, wbc2='f', events={'release': SHOT}, wbc2Frames=[1, 4, 7, 10, 13, 16, 19, 22, 25, 27, 29, 32, 35, 39, 44, 48]),
         'Death': dict(at=death, frames=60, loop=False, wbc2='d')}


def main():
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'ballista.blend')); sc = bpy.context.scene
    rig, mesh = bpy.data.objects['Armature'], bpy.data.objects['Ballista']; bones = rig.pose.bones; home = {b.name: rig.data.bones[b.name].matrix_local.copy() for b in bones}
    co = np.array([v.co for v in mesh.data.vertices]); part = np.array([d.value for d in mesh.data.attributes['part'].data]); of = lambda *k: co[np.isin(part, [PARTS.index(x) for x in k])]
    wheel = {w: of(w) - np.array(HUBS[w]) for w in HUBS}; hull = {k: of(k) for k in ('body', 'winch')}; nose = V((0, -1.30, 1.70)); point = V(of('bolt')[of('bolt')[:, 1].argmin()])
    low = lambda m, p: (p @ np.array(m.to_3x3()).T + np.array(m.translation))[:, 2].min()
    moved = lambda n: bones[n].matrix @ home[n].inverted()                                       # what the bone does to the mesh

    def pose(clip, f):
        k = {**REST, **CLIPS[clip]['at'](f)}
        for b in bones: b.rotation_mode = 'QUATERNION'; b.matrix_basis = Matrix()
        def turn(n, x=0, y=0, z=0): bones[n].rotation_quaternion = Euler([rad(a) for a in (x, y, z)]).to_quaternion()
        x, y, z, *at = k['body']; turn('body', x, y, z); bones['body'].location = V(at) + V((0, k['back'], 0)); turn('stock', k['stock'][0], 0, k['stock'][1]); turn('winch', k['winch'])
        for s, m in (('l', 1), ('r', -1)):
            for i, a in enumerate(k['limbs']): turn(f'bow_{s}_0{i + 1}', 0, k['broken'] if s == 'l' and i == 1 else 0, a * m)
        for w in HUBS:
            if not k['loose']: turn(w, k['wheels'] - math.degrees(k['back'] / RADIUS)); bones[w].location = (0, k['back'], 0); continue
            px, py, head, tilt, spin = k['loose'][w]; q = Euler((0, 0, rad(head))).to_quaternion() @ Euler((0, rad(tilt if w[-1] == 'l' else -tilt), 0)).to_quaternion() @ Euler((rad(spin), 0, 0)).to_quaternion()
            bones[w].rotation_quaternion = q; bones[w].location = V((px, py, .001 - low(q.to_matrix().to_4x4(), wheel[w]))) - HUBS[w]
        bpy.context.view_layer.update()
        if k['loose']:                                                                            # the carriage cannot sink into the ground; a hop stays a hop
            up = hop(f, 11, 15, .03) + hop(f, 21, 26, .045); under = min(low(moved(n), hull[n]) for n in hull) - up
            if under < 0: bones['body'].location.z -= under; bpy.context.view_layer.update()
        d = moved('stock').inverted(); tips = [d @ (moved(f'bow_{s}_03') @ V((TIP.x * m, TIP.y, TIP.z))) for s, m in (('l', 1), ('r', -1))]
        line = home['string'].inverted() @ ((tips[0] + tips[1]) / 2); bones['string'].location = (0, line.y * (1 - k['cock']) + k['buzz'], 0)
        bones['bolt'].location = (0, -k['bolt'][1], 0); bones['bolt'].scale = (k['bolt'][0],) * 3; bpy.context.view_layer.update(); return k

    def stuck():
        """Where the bolt ends in Death: slid over the nose of the stock, its head in the ground."""
        n = moved('stock') @ nose; tip = V((n.x + .28, n.y - 1.45, .02)); way = (tip - n).normalized(); q = (V(point) - V(of('bolt').mean(0))); axis = V((0, -.886, .463)).normalized()
        r = axis.rotation_difference(way).to_matrix().to_4x4(); return Matrix.Translation(tip) @ r @ Matrix.Translation(-V(point))

    rig.animation_data_create(); info = {}
    for name, c in CLIPS.items():
        n = c['frames']; act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data.action = act; last = {}; spill = None
        if name == 'Death': pose(name, n); end = stuck()
        for f in range(1, n + 1):
            k = pose(name, f)
            if 'spill' in k:
                a, b = k['spill']; t = min(max((f - a) / (b - a), 0), 1); held = moved('stock')
                if t: 
                    r = held.to_quaternion().slerp(end.to_quaternion(), t); mid = V(of('bolt').mean(0)); p = (held @ mid).lerp(end @ mid, t); p.z += 1.1 * t * (1 - t)
                    bones['bolt'].matrix = Matrix.Translation(p) @ r.to_matrix().to_4x4() @ Matrix.Translation(-mid) @ home['bolt']; bpy.context.view_layer.update()
            for b in bones:
                if b.name in last and last[b.name].dot(b.rotation_quaternion) < 0: b.rotation_quaternion = -b.rotation_quaternion
                last[b.name] = b.rotation_quaternion.copy()
                for ch in ('location', 'rotation_quaternion', 'scale'): b.keyframe_insert(ch, frame=f, group=b.name)
        info[name] = {'frames': [1, n], 'fps': FPS, 'loop': c['loop'], 'wbc2': c['wbc2'], 'wbc2Frames': c.get('wbc2Frames') or [1 + round(i * (n - 1) / (12 if c['wbc2'] == 'd' else 16)) for i in range(12 if c['wbc2'] == 'd' else 16)]}
        if 'events' in c: info[name]['events'] = c['events']
        if 'turns' in c: info[name]['rollSpeed'] = round(c['turns'] * 2 * math.pi * RADIUS * 100 * FPS / (n - 1))
        print('KEYED', name, n)
    for a in bpy.data.actions:
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for p in fc.keyframe_points: p.interpolation = 'LINEAR'
    rig.animation_data.action = bpy.data.actions['Idle']; sc.render.fps = FPS; sc.frame_start, sc.frame_end = info['Idle']['frames']
    for to in (out, HERE): json.dump(info, open(os.path.join(to, 'clips.json'), 'w'), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'ballista-clips.blend'), compress=True)


main()
