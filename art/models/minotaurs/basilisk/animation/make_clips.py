"""Key the clips of the stone lizard (T670). Why it moves like this: README.md.

agents/with-ram.py 3 -- blender -b --factory-startup --python-exit-code 1 -P make_clips.py -- <dir of rig.py> <out dir>
Writes basilisk-clips.blend and clips.json, and one FBX and GLB for each clip. In place, 24 fps. The words of a pose are in ../rig/lizard.py.
Walk and Run are waves: the paws are placed on the ground and the legs follow them; the ground they push back gives the speed. The rest are a few keys
for each part on its own frames, the end of the tail later than its root.
"""
import json, math, os, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../rig'), os.path.join(HERE, '../../../../pipeline/tools')]
import lizard
from captured import curve
from lizard import REST, ramp

FPS, tau = 24, 2 * math.pi; sin, cos = math.sin, math.cos
LATE = {'waist': .4, 'chest': .8, 'neck': 1.2, 'head': 1.8}; TAIL = (.8, 1.8, 3.0, 4.4)                            # frames a part follows its keys


def gait(frames, speed, duty, lift, bend, bob, near, low, tail, nod):
    """A loop of a trot: the paws across from each other go together, and the spine bends from side to side to carry them on, as in every lizard.
    duty: share of the loop a paw stands; bend: degrees of pelvis and shoulders; near: how far front and hind paws work from where they rest; low: the body under its rest."""
    half = speed / 100 * frames / FPS * duty / 2
    def leg(u, front):
        u %= 1; at = near[0] if front else near[1]; p0, p1 = at - half, at + half
        if u < duty: t = u / duty; return p1 - 2 * half * t, 0, 0, (30 if front else 40) * max(0, (t - .68) / .32) ** 1.5, 0
        s = (u - duty) / (1 - duty); m = -2 * half / duty * (1 - duty); h = (2 * s ** 3 - 3 * s * s + 1) * p0 + (s ** 3 - 2 * s * s + s) * m * .6 + (3 * s * s - 2 * s ** 3) * p1 + (s ** 3 - s * s) * m * .6
        return h, .035 * sin(math.pi * s), lift[not front] * sin(math.pi * s ** .9) ** 1.2, (30 if front else 40) * (1 - ramp(s, .0, .8)) + 16 * sin(math.pi * min(s * 1.3, 1)), 0
    def beat(w):
        t = tau * w; c = lambda late: cos(t - late)                                                               # fl and hr land at 0, fr and hl at half
        p, q = bend; return {**REST, 'at': (.006 * cos(2 * t - 1.2), .012 * sin(t - .3), -low + bob * cos(2 * t - 2.4)), 'body': (nod * .5 * cos(2 * t - .6), 2.0 * sin(t - .2), p * c(.15)), 'waist': (0, 0, -.5 * (p + q) * c(.2)), 'chest': (-nod * .4 * cos(2 * t - .9), -3.0 * sin(t - .2), -.5 * (p + q) * c(.25)),
                            'neck': (-nod * cos(2 * t - 1.3), 0, .55 * q * c(.45)), 'head': (nod * .6 * cos(2 * t - 1.7), 0, .45 * q * c(.7)), 'tail': tuple(v for i in range(4) for v in ((3, 2, 1, 0)[i] + nod * .8 * cos(2 * t - 1.6 - .5 * i), tail[i] * c(.5 + .75 * i))),
                            'fl': leg(w, True), 'hr': leg(w, False), 'fr': leg(w - .5, True), 'hl': leg(w - .5, False)}
    return dict(frames=frames, beat=beat, speed=speed)


def rest(w):
    """Breathes twice, the tail sways once, the head follows a little: a heavy cold animal."""
    t = tau * w; b = 1 - cos(2 * t); return {**REST, 'at': (0, .006 * sin(t), .005 * b), 'body': (-.3 * b, 0, 0), 'chest': (-.5 * b, .5 * sin(t), .8 * sin(t)), 'neck': (-.6 * (1 - cos(2 * t - .5)) + .6 * (1 - cos(.5)), 0, 3.0 * sin(t - .4) + 3.0 * sin(.4)),
                                              'head': (.8 * (1 - cos(2 * t - .8)) - .8 * (1 - cos(.8)), 0, 4.0 * sin(t - .8) + 4.0 * sin(.8)), 'tail': tuple(v for i in range(4) for v in (.5 * b * (i < 2), (3, 5, 7, 9)[i] * sin(t - .6 * i)))}


LOOPS = {'Idle': dict(frames=96, beat=rest),
         'Walk': gait(22, 85, .62, (.075, .065), (9, 9), .006, (-.05, .05), .012, (5, 8, 10, 12), .8),
         'Run': gait(10, 285, .42, (.100, .085), (11, 11), .012, (-.05, .06), .018, (6, 10, 13, 15), 1.6)}
T = lambda *v: v                                                                                                  # tail: lift, swing for each of its four bones
KEYS = {
    # WBC2 sheet a: it looks to one side and to the other and sweeps its tail.
    'IdleLook': dict(last=84, keys={
        'at': {14: (0, .015, .004), 40: (0, -.015, .004), 60: (0, -.012, 0)}, 'waist': {16: (0, 0, 3), 42: (0, 0, -4), 58: (0, 0, -3)}, 'chest': {16: (-2, 0, 5), 30: (-1, 0, 4), 44: (-2, 0, -6), 60: (0, 0, -4)},
        'neck': {15: (-6, 3, 15), 27: (-7, 3, 17), 44: (-5, -3, -17), 58: (-1, -3, -16)}, 'head': {15: (-3, 5, 17), 27: (-5, 5, 20), 44: (-4, -6, -19), 58: (6, -7, -20)},
        'tail': {14: T(2, 9, 3, 13, 3, 15, 2, 15), 32: T(3, 4, 4, 4, 4, 2, 3, -2), 48: T(2, -9, 3, -14, 3, -17, 2, -18), 64: T(1, -5, 1, -6, 0, -4, 0, 2)}, 'fl': {44: (0, 0, 0, 0, 0)}}),
    # Sheet f: it stands and its head burns while it stares. Ours draws back, rises on its forelegs with the tail up, and throws head and stare at the enemy; the gaze holds, then it settles.
    'Attack': dict(last=46, events={'charge': 8, 'hit': 23, 'gazeEnd': 32}, keys={
        'at': {8: (-.050, 0, -.040), 15: (-.055, 0, -.050), 19: (-.03, 0, -.050), 23: (.045, 0, -.022), 27: (.050, 0, -.024), 32: (.044, 0, -.022), 39: (.010, 0, -.008)},
        'body': {8: (3, 0, 0), 15: (-4, 0, 0), 19: (-5, 0, 0), 23: (0, 0, 0), 32: (1, 0, 0), 39: (0, 0, 0)}, 'waist': {8: (2, 0, 0), 15: (-2, 0, 0), 19: (-2, 0, 0), 23: (0, 0, 0), 32: (0, 0, 0)}, 'chest': {8: (2, 0, 0), 15: (-4, 0, 0), 19: (-4, 0, 0), 23: (3, 0, 0), 32: (3, 0, 0), 40: (0, 0, 0)},
        'neck': {8: (7, 0, 0), 15: (-17, 0, 0), 19: (-22, 0, 0), 23: (3, 0, 0), 25: (1, 0, 1), 28: (2, 0, -1), 32: (1, 0, 0), 40: (0, 0, 0)}, 'head': {8: (7, 0, 0), 15: (12, 0, 0), 19: (16, 0, 0), 23: (-9, 0, 0), 25: (-6, 0, 1.5), 28: (-7, 0, -1.5), 32: (-6, 0, 0), 40: (1, 0, 0)},
        'tail': {8: T(-2, 4, -2, 6, 0, 8, 2, 8), 17: T(8, -5, 9, -9, 10, -12, 10, -14), 23: T(3, 3, 5, 6, 8, 10, 10, 14), 29: T(-2, 5, -1, 8, 2, 8, 4, 6), 38: T(0, 1, 0, 0, 0, -2, 0, -3)},
        'fl': {8: (0, 0, 0, 0, 0), 11: (.02, .015, .035, 14, 4), 15: (.035, .03, 0, 0, 8), 36: (.035, .03, 0, 0, 8), 40: (.02, .015, .03, 14, 4), 44: (0, 0, 0, 0, 0)}, 'fr': {10: (0, 0, 0, 0, 0), 13: (.02, .015, .035, 14, 4), 17: (.035, .03, 0, 0, 8), 34: (.035, .03, 0, 0, 8), 38: (.02, .015, .03, 14, 4), 42: (0, 0, 0, 0, 0)}}),
    # Sheet d is a cloud of pieces. Ours is a body: struck, it throws its head up, the legs of its left side give way, it falls on that side, the tail comes down last, one leg still kicks.
    'Death': dict(last=70, land=24, events={'land': 24}, keys={
        'at': {4: (-.03, -.01, -.02), 9: (-.02, -.02, -.01), 15: (.02, .06, -.06), 20: (.03, .16, -.16), 24: (.03, .24, -.26), 29: (.03, .26, -.27), 70: (.03, .26, -.27)},
        'body': {4: (-3, -3, -2), 9: (-2, 4, -3), 15: (3, 22, -3), 20: (3, 54, -1), 24: (0, 78, 1), 27: (0, 88, 2), 31: (0, 82, 2), 36: (0, 85, 2), 70: (0, 85, 2)}, 'waist': {5: (-3, -2, -4), 14: (2, 4, -3), 24: (0, 3, 2), 30: (0, 0, 2), 70: (0, 0, 2)}, 'chest': {5: (-4, -4, -6), 13: (3, 6, -4), 24: (-2, 4, 3), 31: (0, 0, 4), 70: (0, 0, 4)},
        'neck': {4: (-17, -4, -6), 10: (-13, 0, 6), 17: (-8, 6, 8), 25: (-10, 4, -8), 31: (2, -2, 11), 36: (0, -2, 8), 70: (0, -2, 8)}, 'head': {4: (-13, -6, -8), 10: (-4, 6, 12), 17: (-4, 8, 10), 25: (-8, 4, -8), 33: (3, -4, 8), 38: (1, -4, 6), 70: (1, -4, 6)},
        'tail': {4: T(6, -6, 8, -10, 8, -12, 6, -12), 12: T(10, 8, 12, 12, 12, 14, 10, 14), 22: T(4, 8, 6, 10, 8, 10, 8, 8), 29: T(0, 4, 0, 6, 0, 9, 0, 12), 36: T(-1, -7, -1, -8, -1, -7, 0, -5), 42: T(-1, -6, -1, -7, -1, -5, 0, -3), 70: T(-1, -6, -1, -7, -1, -5, 0, -3)},
        'on': {9: (0,), 17: (.35,), 23: (1,), 70: (1,)},
        'fr': {4: (.03, .01, .06, 16, 0), 9: (.02, .03, 0, 0, 0), 17: (-.04, .00, .05, 14, 0), 24: (.10, -.04, .10, 12, 0), 30: (.00, -.14, .07, 16, 0), 37: (.08, -.10, .06, 12, 0), 45: (.0, -.16, .08, 18, 0), 54: (.03, -.15, .07, 16, 0), 70: (.03, -.15, .07, 16, 0)},
        'fl': {6: (.0, 0, .03, 8, 0), 11: (-.03, -.03, 0, 14, 0), 18: (-.08, -.09, .05, 16, 0), 25: (.02, -.12, .04, 8, 0), 34: (.05, -.13, .03, 6, 0), 70: (.05, -.13, .03, 6, 0)},
        'hr': {5: (0, .01, 0, 0, 0), 14: (-.05, .02, .02, 14, 0), 22: (-.08, -.03, .08, 18, 0), 30: (.03, -.13, .08, 16, 0), 39: (-.06, -.10, .05, 14, 0), 47: (.02, -.15, .09, 18, 0), 56: (-.01, -.14, .08, 16, 0), 70: (-.01, -.14, .08, 16, 0)},
        'hl': {5: (0, 0, .02, 8, 0), 12: (.04, -.04, 0, 8, 0), 20: (-.02, -.10, .05, 14, 0), 27: (.03, -.13, .04, 8, 0), 70: (.03, -.13, .04, 8, 0)}}),
}


def table(clip):
    """Each part on every frame. In clips that come back to Idle every key is in its own time, and the follow-through dies out at both ends."""
    last = clip['last']; start = rest(0); back = 'land' not in clip; own = {}
    for c, k in clip['keys'].items(): own[c] = {1: tuple(start[c]), **k, **({last: tuple(start[c])} if back else {})}
    res = {}
    for f in range(1, last + 1):
        free = min((f - 1) / 6, (last - f) / 6 if back else 1, 1); s = dict(start)
        for c, t in own.items():
            late = lambda i: free * (TAIL[i // 2] if c == 'tail' else LATE.get(c, 0)); s[c] = tuple(curve(list(t), [v[i] for v in t.values()], min(max(f - late(i), 1), last)) for i in range(len(start[c])))
        res[f] = s
    return res


def main():
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'basilisk.blend')); rig, mesh, sc = bpy.data.objects['Armature'], bpy.data.objects['Basilisk'], bpy.context.scene
    sc.render.fps = FPS; rig.animation_data_create(); info = {}; n = len(mesh.data.vertices)
    def lowest(f): sc.frame_set(f); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(n * 3); m.vertices.foreach_get('co', co); return float(co[2::3].min())
    for name in ('Idle', 'IdleLook', 'Walk', 'Run', 'Attack', 'Death'):
        act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data.action = act; loop = name in LOOPS; clip = LOOPS[name] if loop else KEYS[name]; last = clip['frames'] + 1 if loop else clip['last']
        states = {f: clip['beat']((f - 1) / (last - 1) % 1) for f in range(1, last + 1)} if loop else table(clip); worst = (0,)
        def key():
            nonlocal worst; prev = {}
            for f, k in states.items(): short = lizard.pose(rig, k, prev, f); worst = max(worst, max((round(abs(v), 3), leg, f) for leg, v in short.items()))
        key(); print('LEGS', name, 'farthest from a paw', worst)
        if 'land' in clip:                                                                                        # it rests on the ground once it has fallen, and never goes under it
            land = clip['land']
            for turn_ in range(3):                                                                                # some paws still stand on the ground, so more than once
                off = {f: -.004 - lowest(f) for f in states}
                for f, k in states.items(): part = float(ramp(f, land - 8, land)); k['at'] = (*k['at'][:2], k['at'][2] + max(off[f] * part, off[f] if off[f] > 0 else 0))
                key()
            print('FALL', {f: round(off[f] * 100, 1) for f in range(land - 8, last, 4)})
        info[name] = dict(frames=[1, last], fps=FPS, loop=loop, **({'walkSpeed': clip['speed']} if clip.get('speed') else {}), **({'events': clip['events']} if 'events' in clip else {}))
    rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_start, sc.frame_end = 1, info['Idle']['frames'][1] - 1; sc.frame_set(1); json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1); blend = os.path.join(out, 'basilisk-clips.blend'); bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    for name, c in info.items() if '--draft' not in sys.argv else ():
        bpy.ops.wm.open_mainfile(filepath=blend); rig, sc = bpy.data.objects['Armature'], bpy.context.scene
        for a in list(bpy.data.actions):
            if a.name != name: bpy.data.actions.remove(a)
        rig.animation_data.action = bpy.data.actions[name]; rig.animation_data.action_slot = rig.animation_data.action.slots[0]; sc.frame_start, sc.frame_end = c['frames']
        bpy.ops.export_scene.gltf(filepath=os.path.join(out, f'{name}.glb'), export_format='GLB', export_animation_mode='ACTIVE_ACTIONS', export_image_format='JPEG'); bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig
        bpy.ops.export_scene.fbx(filepath=os.path.join(out, f'A_Basilisk_{name}.fbx'), use_selection=True, object_types={'ARMATURE'}, add_leaf_bones=False, use_armature_deform_only=False, bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0)
    print('CLIPS', json.dumps(info))


if __name__ == '__main__': main()
