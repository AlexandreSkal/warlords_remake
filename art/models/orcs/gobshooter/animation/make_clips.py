"""Key the clips of the Gobshooter after the WBC2 unit ASGS (T675).

blender -b --factory-startup --python-exit-code 1 -P make_clips.py -- <dir of rig/body: gobshooter.blend> <out dir>
Each clip is a function of the frame that returns a state (../rig/state.py); every frame is keyed.
"""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../../../../pipeline/tools'), os.path.join(HERE, '../rig')]
from captured import curve
from gob import BRACED, LIMP, REACH, SIT, TUMBLE, WAVE, both, mix, through
from machine import R, RUN, SEAT_Y, SEAT_Z
from state import Machine
FPS, SHOT = 24, 22                                                                                # SHOT: the first frame without the goblin
wave = lambda a: math.sin(2 * math.pi * a)
ease = lambda f, a, b: (lambda t: t * t * (3 - 2 * t))(min(max((f - a) / (b - a), 0), 1))
fall = lambda f, a, b: min(max((f - a) / (b - a), 0), 1) ** 2
glide = lambda f, a, b: 1 - (1 - min(max((f - a) / (b - a), 0), 1)) ** 2
hop = lambda f, a, b, high: high * 4 * (f - a) * (b - f) / (b - a) ** 2 if a < f < b else 0
ring = lambda f, a, high, every, fade: high * math.cos(2 * math.pi * (f - a) / every) * math.exp(-(f - a) / fade) if f >= a else 0
keys = lambda f, *k: curve([a for a, _ in k], [b for _, b in k], f)
seat = Matrix.Translation((0, -SEAT_Y, -SEAT_Z)); place = lambda x, y, z, turn=0, nod=0: Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Rotation(math.radians(nod), 4, 'X') @ seat


def add(pose, **more):
    """A pose with a little added: lean (all of the back), nod, look, up (pelvis)."""
    p = dict(pose); p['lean'] = tuple(x + more.get('lean', 0) * k for x, k in zip(p['lean'], (.2, .5, .8, 1, .6))); p['head'] = (p['head'][0] + more.get('nod', 0), p['head'][1] + more.get('look', 0)); p['turn'] = more.get('turn', 0)
    p['p'] = (p['p'][0] + more.get('side', 0), p['p'][1], p['p'][2] + more.get('up', 0)); return p


def idle(f):
    """WBC2: machine and goblin stand still. Ours creaks under the pull of the bow; he breathes and looks to both sides."""
    w = (f - 1) / 96; s = (1 - math.cos(2 * math.pi * w)) / 2; breath = math.sin(2 * math.pi * 3 * w); look = keys(f, (1, 0), (14, 0), (24, 34), (40, 30), (54, -32), (72, -28), (84, 0), (97, 0))
    return dict(limbs=(.5 * s, .8 * s, .9 * s), gob=add(SIT, lean=1.6 * breath, nod=-1.2 * breath + 3 * abs(look) / 34, look=look, turn=look * .22))


def roll(n, pitch, bump, lean, crouch):
    """One turn of the wheels. In WBC2 only they move. The foot at the tail hangs clear of the ground; he holds on and is shaken."""
    def at(f):
        w = (f - 1) / n; late = lambda k, p: wave(k * w + p)
        return dict(wheels=360 * w, tip=(pitch + bump * (.6 * late(2, 0) + .4 * late(3, .2)), lean * (.7 * late(1, .3) + .3 * late(2, .1)), 0), limbs=[bump * k * late(3, .1 - .06 * i) for i, k in enumerate((.3, .7, 1))],
                    gob=add(SIT, lean=crouch + 2.2 * bump * late(2, -.12), nod=-crouch * .8 - 2.6 * bump * late(2, -.2), side=.004 * bump * late(1, .15), up=.006 * bump * (1 + late(2, -.1)), look=5 * late(1, 0)))
    return at


def attack(f):
    """Sheet f of WBC2: he waves over his head, the bow closes, the seat runs down the groove to the bow and he is gone, the machine tips
    over its wheels, falls back, the empty seat is wound back and a goblin sits there again."""
    pull = ease(f, 2, 12); go = fall(f, 16, SHOT); back = ease(f, 32, 45); open_ = (go if f < SHOT else 1) * (1 - back); jar = ring(f, SHOT, 1, 5, 3) * (1 - back)
    state = dict(seat=(RUN + .10) * open_ - .10 * pull * (1 - back), winch=50 * pull * (1 - back) - 400 * ease(f, 15, 25) * (1 - back), limbs=[(d * pull * (1 - open_) * (1 - back) + o * open_ + j * jar) for d, o, j in ((3.5, -9, -1.5), (6, -15, -3), (6, -13, -4))])
    tip = keys(f, (1, 0), (17, 0), (19, -.4), (SHOT, 9), (25, 27), (28, 35), (30, 33), (36, 0), (51, 0)) if f < 36 else hop(f, 36, 41, 2.6) + hop(f, 41, 44, .7)
    state['tip'] = (max(tip, -.0) if f < 17 or f > 21 else max(tip, 0), 0, 0)
    if f < SHOT:
        up = ease(f, 3, 7) * (1 - ease(f, 10, 13)); shake = wave((f - 5) / 4.5) * up; g = through(SIT, REACH, WAVE, ease(f, 1, 7)); x, y, z = g['hand_r']; g['hand_r'] = (x, y - .10 * shake, z - .02 * abs(shake)); a, b, c = g['finger_r']; g['finger_r'] = (a + .8 * shake, b, c)
        g = through(g, REACH, BRACED, ease(f, 10, 18)) if f > 10 else g
        state['gob'] = add(g, lean=2 * shake, nod=-6 * up, look=8 * shake); return state
    if f < 35: state['gob'], state['away'] = None, f < 34; return state
    land = ease(f, 45, 51); jump = {**SIT, 'lean': (20, 34, 44, 50, 20), 'p': (0, .125, .135)}                                                                     # the next one runs up behind the tail and leaps over winch and back into the seat
    for s in 'lr': jump['hand_' + s] = (.30, -.32, .42); jump['foot_' + s] = (.13, -.10, -.02)
    y, z = keys(f, (35, 2.75), (37, 2.62), (40, 1.95), (43, 1.14), (46, .68), (49, SEAT_Y), (51, SEAT_Y)), keys(f, (35, .10), (37, .16), (40, 1.38), (43, 1.90), (46, 1.62), (49, SEAT_Z), (51, SEAT_Z))
    air = {**jump, 'lean': WAVE['lean'], 'shrug': (15, 15), **both(hand=(.42, -.12, .80), elbow=(1, 1.2, .3), finger=(-.1, -.15, 1), palm=(0, -1, -.1), foot=(.15, -.30, .16), toe=(.2, -.9, -.2)), 'hand_l': (.42, -.05, .42), 'elbow_l': (.5, .9, -.3), 'finger_l': (.8, -.3, .3), 'palm_l': (0, .2, -1), 'shrug': (0, 15)}      # one arm thrown up, legs drawn in
    state['gob'] = add(mix(mix(jump, air, ease(f, 38, 41)), SIT, land), lean=5 * hop(f, 48, 51, 1)); state['size'] = ease(f, 33, 37)
    if f < 49: state['hop'] = place(0, y, z, 0, 14 * (1 - ease(f, 40, 49)))
    return state


def torn(f):
    """The string tears at the knobs: both halves whip back to the seat and hang down there, swinging, until their ends lie on the ground."""
    k = [(3, (.90, -1.78, .06)), (5, (.95, -.70, .42)), (7, (.98, .20, .30)), (10, (.86, .50, -.40)), (13, (.42, .16, -1.1)), (16, (.04, .02, -1.1)), (19, (.16, .16, -1.1)), (22, (.10, .10, -1.1)), (60, (.10, .10, -1.1))]; x, y, z = (keys(f, *[(a, p[i]) for a, p in k]) for i in range(3)); return {'l': (x, y, z), 'r': (-x, y, z)}


def death(f):
    """WBC2 shows a cloud of dust and nothing left. Ours: an axle breaks, the wheels come off, the beam falls on its nose, the left limb snaps and he is thrown out."""
    drop = fall(f, 4, 11); go = glide(f, 5, 24); limp = ease(f, 6, 22)
    loose = {'wheel_fl': (.635 + 1.0 * glide(f, 4, 17), -1.30 + .82 * glide(f, 4, 17), 10 * glide(f, 4, 16), 88 * fall(f, 5, 16) - abs(ring(f, 16, 6, 5, 4)) * (f >= 16), 24 * glide(f, 1, 10)),       # behind the horns, not through them
             'wheel_fr': (-.635 - .86 * go, -1.30 + .74 * go, 48 * go, 88 * fall(f, 13, 26) - abs(ring(f, 26, 6, 5, 4)) * (f >= 26), -70 * go)}
    if f < 5: loose = {'wheel_fl': (.635, -1.30, 0, 0, 0), 'wheel_fr': (-.635, -1.30, 0, 0, 0)}; loose = loose if f > 1 else None
    jolt = hop(f, 1, 5, 1); t = min(max((f - 4) / 16, 0), 1); state = dict(loose=loose, ground=f > 4, tip=(1.6 * jolt + 6.4 * drop - hop(f, 11, 16, 1.0) - hop(f, 16, 19, .3), 4.5 * fall(f, 5, 13), .03 * jolt),
        winch=-120 * glide(f, 6, 26), seat=.42 * glide(f, 10, 19), cord=torn(f) if f > 3 else None, broken=46 * fall(f, 9, 15) + ring(f, 15, 6, 5, 4) * (f >= 15), limbs=[k * glide(f, 5, 8) + ring(f, 8, r, 5, 3) * (f >= 8) for k, r in ((-9, -2), (-15, -3), (-13, -4))])
    if f <= 4: state['gob'] = add(SIT, lean=-6 * jolt, nod=-10 * jolt); return state
    state['gob'] = through(SIT, TUMBLE, LIMP, ease(f, 3, 20)); bounce = hop(f, 20, 26, .10)
    state['hop'] = place(-1.42 * t - .10 * glide(f, 20, 29), SEAT_Y + .10 * t, SEAT_Z + 3.71 * t - (3.71 + SEAT_Z - .08) * t * t + bounce, -34 * t, 0); state['lies'] = f > 20; return state      # one throw: up over the back of the seat and down beside the beam


def pushed(f):
    """The end of Death: nothing moves any more."""
    return death(min(f, 52))


CLIPS = {'Idle': dict(at=idle, frames=97, loop=True, wbc2='stand', wbc2Frames=[1]),
         'Walk': dict(at=roll(48, 2.1, .55, .5, 2), frames=49, loop=True, wbc2='w', turns=1),
         'Run': dict(at=roll(24, 2.9, 1.1, .9, 9), frames=25, loop=True, wbc2='w', turns=1),
         'Attack': dict(at=attack, frames=51, loop=False, wbc2='f', events={'release': SHOT}, wbc2Frames=[1, 3, 5, 7, 9, 11, 14, 17, 20, 22, 25, 28, 32, 36, 41, 48]),
         'Death': dict(at=pushed, frames=60, loop=False, wbc2='d')}


def main():
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'gobshooter.blend')); sc = bpy.context.scene
    rig, mesh = bpy.data.objects['Armature'], bpy.data.objects['Gobshooter']; it = Machine(rig, mesh); rig.animation_data_create(); info = {}
    for name, c in CLIPS.items():
        n = c['frames']; act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data.action = act; last = {}
        for f in range(1, n + 1):
            it.set(c['at'](f))
            for b in rig.pose.bones:
                if b.name in last and last[b.name].dot(b.rotation_quaternion) < 0: b.rotation_quaternion = -b.rotation_quaternion
                last[b.name] = b.rotation_quaternion.copy()
                for ch in ('location', 'rotation_quaternion', 'scale'): b.keyframe_insert(ch, frame=f, group=b.name)
        frames = c.get('wbc2Frames') or [1 + round(i * (n - 1) / (12 if c['wbc2'] == 'd' else 8)) for i in range(12 if c['wbc2'] == 'd' else 8)]; info[name] = {'frames': [1, n], 'fps': FPS, 'loop': c['loop'], 'wbc2': c['wbc2'], 'wbc2Frames': frames}
        if 'events' in c: info[name]['events'] = c['events']
        if 'turns' in c: info[name]['rollSpeed'] = round(c['turns'] * 2 * math.pi * R * 100 * FPS / (n - 1))
        print('KEYED', name, n)
    for a in bpy.data.actions:
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for p in fc.keyframe_points: p.interpolation = 'LINEAR'
    rig.animation_data.action = bpy.data.actions['Idle']; sc.render.fps = FPS; sc.frame_start, sc.frame_end = info['Idle']['frames']
    for to in (out, HERE): json.dump(info, open(os.path.join(to, 'clips.json'), 'w'), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'gobshooter-clips.blend'), compress=True)


main()
