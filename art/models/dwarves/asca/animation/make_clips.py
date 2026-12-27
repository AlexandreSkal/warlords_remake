"""Clips of the Catapult after WBC2 unit ASCA (T508, method from the Battering Ram, T433).

blender -b --factory-startup --python-exit-code 1 -P make_clips.py -- <dir of rig/body: asca.blend> <out dir>
Writes asca-clips.blend and clips.json (there and beside this script). In place, 24 fps, keyed on every frame.

Each clip is a function of the frame that returns what is not at rest (REST):
  body    pitch (+ nose down), roll (+ sinks to its left), heading, then x, y, z in metres
  throw   arm, weight, cord, pouch in degrees against the world (../rig/poses.py); + throws, or swings to the rear
  winch, levers   degrees      ball  its size, 0 = in the air, the game flies its own
  wheels  one roll for all, degrees, + forward      back  metres the machine has rolled back, wheels turning with it
  wreck   Death only: how far each loose part has gone, see death()
"""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../../../../pipeline/tools'), os.path.join(HERE, '../rig')]
import poses
from captured import curve
from machine import BONES, HUBS
FPS, RADIUS, JOINT = 24, .35, {n: at for n, _, at in BONES}
rad, wave = math.radians, lambda a: math.sin(2 * math.pi * a)
part = lambda f, a, b: min(max((f - a) / (b - a), 0), 1)
fall = lambda f, a, b: part(f, a, b) ** 2                                                         # drops faster and faster, stops dead
glide = lambda f, a, b: 1 - (1 - part(f, a, b)) ** 2                                              # starts fast, comes to rest
ease = lambda f, a, b: part(f, a, b) ** 2 * (3 - 2 * part(f, a, b))
hop = lambda f, a, b, high: high * 4 * (f - a) * (b - f) / (b - a) ** 2 if a < f < b else 0
ring = lambda f, a, high, every, fade: high * math.cos(2 * math.pi * (f - a) / every) * math.exp(-(f - a) / fade) if f >= a else 0
keys = lambda f, *k: curve([a for a, _ in k], [b for _, b in k], f)
REST = dict(body=(0, 0, 0, 0, 0, 0), throw=(0, 0, 0, 0), winch=0, levers=(0, 0), ball=1, wheels=0, back=0, wreck=None)


def idle(f):
    """WBC2: it stands dead still. In ours the loaded sling hardly sways, at the pace of a pendulum that long (2 s)."""
    w = (f - 1) / 96; s = 2.2 * wave(2 * w)
    return dict(throw=(.12 * wave(2 * w + .1), .9 * wave(2 * w + .3), s, s + .9 * wave(2 * w - .08)))


def roll(n, turns, pitch, side, bump, trail, sway):
    """Sheet w: the wheels turn, counterweight and sling sway once in the loop and the rest stands still. The rattle is ours."""
    def at(f):
        w = (f - 1) / n; t = turns * w
        return dict(wheels=360 * t, body=(pitch * (.6 * wave(t + .1) + .4 * wave(3 * t + .2)), side * (.7 * wave(t + .3) + .3 * wave(2 * t + .1)), 0, 0, 0, bump * (.5 + .5 * wave(2 * t + .4))),
                    throw=(pitch * .5 * wave(2 * t + .3), -4 + sway * .5 * wave(w), trail + sway * wave(w + .2), trail + sway * 1.4 * wave(w + .13)))
    return at


SHOT = 21                                                                                         # the first frame without the ball
def attack(f):
    """Sheet f, 16 pictures: the arm dips (2-4), the counterweight falls and throws (5-7), the ball is gone (8), the sling goes on to
    the front (9-10), all swings back (11-13), the counterweight flies out in front (14) and settles (16). Winch, levers and recoil are ours."""
    arm = keys(f, (1, 0), (6, -3.5), (10, -5), (12, 0), (14, 14), (16, 39), (18, 73), (20, 107), (22, 135), (25, 150), (29, 148), (32, 128), (35, 92), (38, 50), (41, 14), (44, -5), (47, -2.5), (51, 0))
    if f <= 24: _, weight, cord = poses.shot(arm); pouch = cord + keys(f, (1, 0), (12, 0), (16, 12), (20, 4), (24, 14))
    else:
        weight = keys(f, (24, 99), (26, 106), (29, 106), (32, 88), (35, 54), (38, 14), (41, -30), (44, -62), (46, -44), (49, -8), (51, 0))
        cord = keys(f, (24, 235), (26, 237), (29, 232), (32, 212), (35, 176), (38, 134), (41, 90), (44, 40), (47, 4), (49, -4), (51, 0))
        pouch = cord + keys(f, (24, 14), (29, 46), (32, 48), (35, 30), (38, 12), (41, 4), (44, 12), (47, 6), (49, -3), (51, 0))
    end = 1 - glide(f, 42, 51); pull = 20 * glide(f, 8, 11) * (1 - ease(f, 36, 46))
    return dict(throw=(arm, weight, cord, pouch), winch=-360 * ease(f, 28, 46), levers=(-1.6 * pull, -1.6 * pull), ball=1 if f < SHOT else keys(f, (46, 0), (50, 1), (51, 1)) if f > 46 else 0,
                body=(keys(f, (1, 0), (10, .2), (17, -.7), (21, 1.0), (25, .5), (32, -.3), (43, .7), (47, -.3), (51, 0)) + ring(f, SHOT + 1, .5, 6, 5) * end, .3 * wave(f / 5) * part(f, 28, 32) * end, 0, 0, 0, 0),
                back=keys(f, (1, 0), (12, 0), (17, -.03), (24, .055), (30, .045), (51, 0)))


END = 66
def death(f):
    """WBC2 shows a cloud of dust and splinters (sheet d) and nothing left. Ours loses a front wheel, the counterweight tears off to the
    front, the towers give way, the arm drops between them and the ball rolls out of the sling."""
    out = lambda a, b: glide(f, a, b); wob = lambda a: abs(ring(f, a, 5, 5, 4)) if f >= a else 0; jolt = hop(f, 1, 5, 1); front, rear = fall(f, 4, 11), fall(f, 14, 20)
    wheels = {'wheel_fl': (1.105 + .42 * out(4, 14), -.966 - .66 * out(4, 14), 12 * out(4, 14), 88 * fall(f, 4, 14) - wob(14), 30 * out(1, 9)),
              'wheel_fr': (-1.105 - .16 * out(6, 14), -.966 - .12 * out(6, 18), 14 * out(6, 18), 10 * out(6, 14), 20 * out(6, 18)),
              'wheel_rl': (1.105 + .14 * out(14, 22), .966 + .16 * out(14, 30), -12 * out(14, 28), 8 * out(14, 22), -26 * out(14, 30)),
              'wheel_rr': (-1.105 - .46 * out(13, 23), .966 + .22 * out(13, 23), -16 * out(13, 24), 88 * fall(f, 13, 23) - wob(23), 0)}
    return dict(body=(-1.5 * jolt + 5 * front - 4.4 * rear, 5 * front - 4 * rear + hop(f, 20, 25, 1.0), 2 * rear, 0, 0, .02 * jolt - .13 * front - .12 * rear), winch=-70 * out(14, 34),
                levers=(-60 * out(10, 24), 38 * out(16, 28)), wreck=dict(wheels=wheels, bounce=hop(f, 11, 14, .02) + hop(f, 20, 24, .03)))


CLIPS = {'Idle': dict(at=idle, frames=97, loop=True, wbc2='stand', wbc2Frames=[1]),
         'Walk': dict(at=roll(36, 1, .45, .4, .006, 1, 5), frames=37, loop=True, wbc2='w', turns=1),
         'Run': dict(at=roll(36, 2, .8, .7, .012, 4, 7), frames=37, loop=True, wbc2='w', turns=2),
         'Attack': dict(at=attack, frames=51, loop=False, wbc2='f', events={'release': SHOT}, wbc2Frames=[1, 4, 7, 10, 14, 17, 19, 22, 25, 29, 34, 38, 41, 44, 47, 50]),
         'Death': dict(at=death, frames=END, loop=False, wbc2='d')}


def main():
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'asca.blend')); sc = bpy.context.scene
    rig, mesh = bpy.data.objects['Armature'], bpy.data.objects['Catapult']; bones = rig.pose.bones; home = {b.name: rig.data.bones[b.name].matrix_local.copy() for b in bones}
    co = np.array([v.co for v in mesh.data.vertices]); names = {g.index: g.name for g in mesh.vertex_groups}; bone = np.array([names[v.groups[0].group] for v in mesh.data.vertices])
    low = lambda m, p: (p @ np.array(m.to_3x3()).T + np.array(m.translation))[:, 2].min(); held = lambda n: bones[n].matrix @ home[n].inverted()      # what the bone does to the mesh
    fresh = bpy.context.view_layer.update; spot = lambda q, p, c: Matrix.Translation(p) @ q.to_matrix().to_4x4() @ Matrix.Translation(-V(c)); turned = lambda *a: Euler([rad(x) for x in a]).to_quaternion()
    middle = {n: V((co[bone == n].min(0) + co[bone == n].max(0)) / 2) for n in ('weight', 'ball')}
    def world(n, m): bones[n].matrix = m @ home[n]; fresh()

    def limit(height, free, sunk):
        """The angle between a free one and a sunk one at which the part just touches the ground."""
        for _ in range(14): half = (free + sunk) / 2; free, sunk = (half, sunk) if height(half) >= .001 else (free, half)
        return free

    def wreck(f, k):
        """Puts the loose parts of Death. Heights come from the mesh, so nothing sinks into the ground."""
        for w, (px, py, turn, tilt, spin) in k['wheels'].items():
            q = turned(0, 0, turn) @ turned(0, tilt if w[-1] == 'l' else -tilt, 0) @ turned(spin, 0, 0); bones[w].rotation_quaternion = q; bones[w].location = V((px, py, .001 - low(q.to_matrix().to_4x4(), co[bone == w] - np.array(HUBS[w])))) - HUBS[w]
        fresh(); under = low(held('body'), co[bone == 'body']) - k['bounce']
        if under < .001: bones['body'].location.z += .001 - under
        fresh(); chassis = held('body')
        t = part(f, 9, 29) ** 1.6; bones['tower_l'].location = V((.26, 0, .16)) * part(f, 9, 25)                              # falls out over the side beam until its cap lies on the ground
        def lean(a): bones['tower_l'].rotation_quaternion = turned(0, a, 8 * t); fresh(); return low(held('tower_l'), co[bone == 'tower_l'])
        a = 118 * t
        if lean(a) < .001: a = limit(lean, 60, a)
        lean(a - abs(ring(f, 29, 4, 7, 4)) * (f > 29))
        bones['tower_r'].rotation_quaternion = turned(5 * fall(f, 14, 24), -(30 * fall(f, 14, 25) + ring(f, 25, 3, 7, 4) - (3 if f >= 25 else 0)), 0); fresh()
        # the arm: the axle leaves the towers and drops on the chassis; its long end sinks when the counterweight is gone
        drop = fall(f, 13, 25); angle = keys(f, (1, 0), (5, 3), (9, 2), (16, -5), (22, 3), (26, 12), (30, 9), (34, 11), (END, 11)); at = chassis @ JOINT['arm']; at.z -= 1.14 * drop - hop(f, 25, 30, .07); at.x += .05 * drop
        world('arm', spot(turned(angle, 0, 3 * drop), at, JOINT['arm']))
        # the counterweight flies off over the front end and lands before it
        t = part(f, 8, 21); hang = held('arm') @ JOINT['weight']; swing = turned(keys(f, (1, 0), (5, -6), (9, 4)), 0, 0); m = spot(swing, hang, JOINT['weight'])
        if t:
            c = m @ middle['weight']; q = swing.slerp(turned(-24, 6, 14), ease(f, 8, 21)); p = c.lerp(V((.06, -2.42, 0)), t); lies = .001 - low(q.to_matrix().to_4x4(), co[bone == 'weight'] - np.array(middle['weight']))
            p.z = max(lies, c.z + .75 * t - (c.z + .75 - lies) * t * t) + hop(f, 21, 26, .06); m = spot(q, p, middle['weight'])
        world('weight', m)
        # the sling follows its ring and folds on the ground; the ball drops out and rolls to the rear
        ring_at = held('arm') @ JOINT['cord']; cord = keys(f, (1, 0), (6, -8), (12, 6), (20, -4), (28, 6), (34, 4), (END, 4)); fold = cord + 58 * ease(f, 9, 24) - 20 * ease(f, 25, 36)
        world('cord', spot(turned(cord, 0, 0), ring_at, JOINT['cord'])); neck = held('cord') @ JOINT['pouch']
        bag = lambda a: spot(turned(a, 0, 0), neck, JOINT['pouch']); above = lambda a: low(bag(a), co[bone == 'pouch'])
        if above(fold) < .001: fold = limit(above, 120, fold)
        m = bag(fold); world('pouch', m); c = m @ middle['ball']; t = part(f, 23, 52)
        if t:
            go = glide(t, 0, 1); p = c.lerp(V((-.34, 3.25, 0)), go); r = .185; p.z = max(r, c.z - (c.z - r) * fall(f, 23, 28)) + hop(f, 28, 33, .06); q = m.to_quaternion().slerp(turned(0, 0, 0), min(1, go * 2))
            q = turned(-math.degrees((p.y - c.y) / r), 0, 0) @ m.to_quaternion(); m = spot(q, p, middle['ball']); lift = low(m, co[bone == 'ball'])
            if lift < .001 or f >= 33: m = Matrix.Translation((0, 0, .001 - lift)) @ m
        world('ball', m)

    def pose(clip, f):
        k = {**REST, **CLIPS[clip]['at'](f)}; x, y, z, *move = k['body']; wheel = k['wheels'] - math.degrees(k['back'] / RADIUS)
        poses.put(rig, {**poses.throw(*k['throw']), 'body': ((x, y, z), V(move) + V((0, k['back'], 0))), 'winch': ((k['winch'], 0, 0),), 'lever_l': ((k['levers'][0], 0, 0),), 'lever_r': ((k['levers'][1], 0, 0),),
                        'ball': ((0, 0, 0), (0, 0, 0), k['ball']), **{w: ((wheel, 0, 0), (0, k['back'], 0)) for w in HUBS}})
        fresh()
        if k['wreck']: wreck(f, k['wreck'])

    rig.animation_data_create(); info = {}
    for name, c in CLIPS.items():
        n = c['frames']; act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data.action = act; last = {}
        for f in range(1, n + 1):
            pose(name, f)
            for b in bones:
                if b.name in last and last[b.name].dot(b.rotation_quaternion) < 0: b.rotation_quaternion = -b.rotation_quaternion
                last[b.name] = b.rotation_quaternion.copy()
                for ch in ('location', 'rotation_quaternion', 'scale'): b.keyframe_insert(ch, frame=f, group=b.name)
        many = 12 if c['wbc2'] == 'd' else 16
        info[name] = {'frames': [1, n], 'fps': FPS, 'loop': c['loop'], 'wbc2': c['wbc2'], 'wbc2Frames': c.get('wbc2Frames') or [1 + round(i * (n - 1) / many) for i in range(many)]}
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
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'asca-clips.blend'), compress=True)


main()
