"""Clips of the Battering Ram after WBC2 unit ASBA (T433, from the Ballista, T316).

blender -b --factory-startup --python-exit-code 1 -P make_clips.py -- <dir of rig/body: asba.blend> <out dir>
Writes asba-clips.blend and clips.json (there and beside this script). In place, 24 fps, keyed on every frame.

Each clip is a function of the frame that returns what is not at rest (REST):
  body    pitch (+ nose down), roll (+ sinks to its left), heading, then x, y, z in metres
  swing   degrees of both slings, + to the rear; the log stays level (../rig/poses.py)
  lean    degrees of the three frames, + forward; the pole stays level
  head    degrees about X, Y, Z: how the beast head shakes on the log
  wheels  one roll for all, degrees, + forward      back  metres the machine has rolled back, wheels turning with it
  loose   Death only: wheel -> (x, y, heading, tilt outward, roll); its height comes from the mesh, on the ground
  off     Death only: 0 = head on the log, 1 = on the ground in front of it
"""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../../../../pipeline/tools'), os.path.join(HERE, '../rig')]
import poses
from captured import curve
from machine import HUBS
FPS, RADIUS = 24, .34
rad, wave = math.radians, lambda a: math.sin(2 * math.pi * a)
fall = lambda f, a, b: min(max((f - a) / (b - a), 0), 1) ** 2                                     # drops faster and faster, stops dead
glide = lambda f, a, b: 1 - (1 - min(max((f - a) / (b - a), 0), 1)) ** 2                          # starts fast, comes to rest
hop = lambda f, a, b, high: high * 4 * (f - a) * (b - f) / (b - a) ** 2 if a < f < b else 0
ring = lambda f, a, high, every, fade: high * math.cos(2 * math.pi * (f - a) / every) * math.exp(-(f - a) / fade) if f >= a else 0
keys = lambda f, *k: curve([a for a, _ in k], [b for _, b in k], f)
REST = dict(body=(0, 0, 0, 0, 0, 0), swing=0, lean=0, head=(0, 0, 0), wheels=0, back=0, loose=None, off=0)


def idle(f):
    """WBC2: it stands dead still. In ours the log hardly sways in its slings, at the pace of a pendulum that long."""
    w = (f - 1) / 72
    return dict(swing=1.6 * wave(2 * w), lean=-.12 * wave(2 * w), body=(.10 * wave(2 * w), 0, 0, 0, 0, 0))


def roll(n, pitch, side, bump, trail, sway):
    """One turn of the wheels. In WBC2 only they move; ours rattles a little and the log hangs back and sways."""
    def at(f):
        w = (f - 1) / n
        return dict(wheels=360 * w, swing=trail + sway * wave(w), body=(pitch * (.6 * wave(w + .1) + .4 * wave(3 * w + .2)), side * (.7 * wave(w + .3) + .3 * wave(2 * w + .1)), 0, 0, 0, bump * (.5 + .5 * wave(2 * w + .4))),
                    lean=pitch * .3 * wave(2 * w + .2), head=(pitch * .8 * wave(3 * w + .4), 0, 0))
    return at


HIT = 30                                                                                          # the frame the head lands
def attack(f):
    """Sheet f: only the log swings, back and then past its rest to the front. The rebound after the blow is ours."""
    if f <= 23: s = keys(f, (1, 0), (6, -8), (20, poses.BACK), (23, poses.BACK))
    elif f <= HIT: s = poses.BACK + (poses.HIT - poses.BACK) * fall(f, 23, HIT)
    else: s = keys(f, (HIT, poses.HIT), (40, 13), (47, -4), (51, 0))
    end = 1 - glide(f, 44, 51)
    return dict(swing=s, back=keys(f, (1, 0), (20, -.02), (27, -.02), (HIT, -.005), (34, .06), (38, .06), (51, 0)), body=(-.4 * glide(f, 6, 20) * (1 - fall(f, 23, HIT)) + ring(f, HIT, 1.3, 7, 5) * end, 0, 0, 0, 0, 0),
                lean=ring(f, HIT, 1.6, 6, 5) * end, head=(ring(f, HIT, -4, 4, 4) * end, ring(f, HIT, 2, 5, 4) * end, 0))


def sling_for(lean):
    """How far the slings fold back so the log comes to lie on the cross beams while the pole comes down over it."""
    return math.degrees(math.acos(1 - .904 / .558 * (1 - math.cos(rad(lean)))))


def death(f):
    """WBC2 shows a cloud of dust and splinters (sheet d) and nothing left. Ours loses a front wheel, then the others, the frames fold and the head comes off."""
    out = lambda a, b: glide(f, a, b); wob = lambda a: abs(ring(f, a, 5, 5, 4)) if f >= a else 0; side = .79
    front, rear, fold = fall(f, 5, 12), fall(f, 13, 20), fall(f, 12, 27)
    loose = {'wheel_fl': (.714 + .55 * out(4, 14), -1.217 - .25 * out(4, 14), 10 * out(4, 14), 88 * fall(f, 4, 14) - wob(14), 0),
             'wheel_ml': (.714 + (side - .714) * out(5, 12), -.462, 3 * out(6, 14), -11 * out(6, 14), 0),
             'wheel_fr': (-.714 - .58 * out(8, 20), -1.217 - .32 * out(8, 20), 16 * out(8, 20), 88 * fall(f, 8, 19) - wob(19), 0),
             'wheel_mr': (-.714 - (side - .714) * out(7, 13), -.462 + .06 * out(7, 16), -4 * out(8, 16), -9 * out(8, 16), -10 * out(7, 16)),
             'wheel_rl': (.714 + .42 * out(12, 36), 1.027 + .75 * out(13, 36), -24 * out(13, 34), 88 * fall(f, 26, 39) - wob(39), -126 * out(13, 36)),
             'wheel_rr': (-.714 - .52 * out(12, 22), 1.027 + .10 * out(12, 22), -14 * out(12, 24), 88 * fall(f, 12, 22) - wob(22), 0)}
    jolt = hop(f, 1, 6, 1); lean = 58 * fold + hop(f, 27, 32, -4) + hop(f, 32, 36, -1.5) - 5 * jolt
    return dict(body=(-1.6 * jolt + 6 * front - 5 * rear, 5 * front - 3 * rear + hop(f, 20, 25, 1.2), 2 * rear, 0, 0, .02 * jolt - .16 * front - .30 * rear + hop(f, 12, 15, .02) + hop(f, 20, 24, .035)), lean=lean,
                swing=sling_for(max(lean, 0)) - 9 * hop(f, 2, 14, 1), head=(4 * jolt, 0, 0), loose=loose, off=min(max((f - 22) / 11, 0), 1))


CLIPS = {'Idle': dict(at=idle, frames=73, loop=True, wbc2='stand', wbc2Frames=[1]),
         'Walk': dict(at=roll(36, .5, .45, .007, 1.5, 2.5), frames=37, loop=True, wbc2='w', turns=1),
         'Run': dict(at=roll(18, .9, .8, .014, 3.5, 3), frames=19, loop=True, wbc2='w', turns=1),
         'Attack': dict(at=attack, frames=51, loop=False, wbc2='f', events={'hit': HIT}, wbc2Frames=[1, 11, 15, 19, 28, 30, 33, 36]),
         'Death': dict(at=death, frames=60, loop=False, wbc2='d')}


def main():
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'asba.blend')); sc = bpy.context.scene
    rig, mesh = bpy.data.objects['Armature'], bpy.data.objects['BatteringRam']; bones = rig.pose.bones; home = {b.name: rig.data.bones[b.name].matrix_local.copy() for b in bones}
    co = np.array([v.co for v in mesh.data.vertices]); names = {g.index: g.name for g in mesh.vertex_groups}; bone = np.array([names[v.groups[0].group] for v in mesh.data.vertices])
    low = lambda m, p: (p @ np.array(m.to_3x3()).T + np.array(m.translation))[:, 2].min(); held = lambda n: bones[n].matrix @ home[n].inverted()      # what the bone does to the mesh
    skull = co[bone == 'head']; middle = V((skull.min(0) + skull.max(0)) / 2)

    def pose(clip, f):
        k = {**REST, **CLIPS[clip]['at'](f)}; x, y, z, *move = k['body']; wheel = k['wheels'] - math.degrees(k['back'] / RADIUS)
        poses.put(rig, {**poses.swing(k['swing']), **poses.lean(k['lean']), 'body': ((x, y, z), V(move) + V((0, k['back'], 0))), 'head': (k['head'],), **{w: ((wheel, 0, 0), (0, k['back'], 0)) for w in HUBS}})
        if k['loose']:
            for w, (px, py, turn, tilt, spin) in k['loose'].items():
                q = Euler((0, 0, rad(turn))).to_quaternion() @ Euler((0, rad(tilt if w[-1] == 'l' else -tilt), 0)).to_quaternion() @ Euler((rad(spin), 0, 0)).to_quaternion()
                bones[w].rotation_quaternion = q; bones[w].location = V((px, py, .001 - low(q.to_matrix().to_4x4(), co[bone == w] - np.array(HUBS[w])))) - HUBS[w]
            bpy.context.view_layer.update(); up = hop(f, 12, 15, .02) + hop(f, 20, 24, .035); under = low(held('body'), co[bone == 'body']) - up      # the carriage cannot sink into the ground
            if under < 0: bones['body'].location.z -= under
            bpy.context.view_layer.update()
        if k['off']:                                                                              # the head drops off the log, tips over and lies still
            t = k['off']; m = held('head'); q = m.to_quaternion().slerp(Euler((rad(-14), rad(52), rad(24))).to_quaternion(), glide(t, 0, 1)); p = (m @ middle).lerp(V((.26, -3.02, 0)), glide(t, 0, 1)); start = (m @ middle).z
            lies = .001 - low(q.to_matrix().to_4x4(), skull - np.array(middle)); p.z = max(lies, start + .10 * t - (start + .10 - lies) * fall(t, 0, .8)) + hop(t, .8, 1, .03)
            bones['head'].matrix = Matrix.Translation(p) @ q.to_matrix().to_4x4() @ Matrix.Translation(-middle) @ home['head']; bpy.context.view_layer.update()

    rig.animation_data_create(); info = {}
    for name, c in CLIPS.items():
        n = c['frames']; act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data.action = act; last = {}
        for f in range(1, n + 1):
            pose(name, f)
            for b in bones:
                if b.name in last and last[b.name].dot(b.rotation_quaternion) < 0: b.rotation_quaternion = -b.rotation_quaternion
                last[b.name] = b.rotation_quaternion.copy()
                for ch in ('location', 'rotation_quaternion', 'scale'): b.keyframe_insert(ch, frame=f, group=b.name)
        many = 12 if c['wbc2'] == 'd' else 8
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
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'asba-clips.blend'), compress=True)


main()
