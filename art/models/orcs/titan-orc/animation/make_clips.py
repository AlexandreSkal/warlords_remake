"""Key the clips of the Titan of the Orcs: the stone lizard of the Basilisk with his rider (T676). Why it moves like this: README.md.

    agents/with-ram.py 3 -- blender -b --factory-startup --python-exit-code 1 -P make_clips.py -- <dir of rig.py> <seated.npz> <out dir> [--draft]
Writes titan-orc-clips.blend and clips.json, and one FBX and GLB for each clip. In place, 24 fps. The words of a pose are in ../rig/titan.py.
The gaits, the look and the stare are those of the Basilisk, slower for the weight; rider, standard and cloth follow the back, each a little later than what carries it.
"""
import importlib.util, json, math, os, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../rig'), os.path.join(HERE, '../../../../pipeline/tools')]
import titan, lizard
_ = importlib.util.spec_from_file_location('basilisk_clips', os.path.join(HERE, '../../../minotaurs/basilisk/animation/make_clips.py')); basilisk = importlib.util.module_from_spec(_); _.loader.exec_module(basilisk)      # its gaits and keys
from captured import curve
from lizard import ramp
from titan import REST

FPS, tau = 24, 2 * math.pi; sin, cos = math.sin, math.cos
LATE = {**basilisk.LATE, 'sit': 1.2, 'spine': 1.8, 'look': 2.4, 'pole': 2.6, 'cloth': 4.2}; TAIL = basilisk.TAIL


def ridden(clip, bob, sway):
    """A gait of the lizard with its rider: he sinks into every step and gives way to the bend of the back; the poles whip after him, the cloth streams behind."""
    own = clip['beat']
    def beat(w):
        t = tau * w; k = own(w); return {**REST, **k, 'lift': (.010 * bob * cos(2 * t - 3.3),), 'sit': (2 + 1.6 * bob * cos(2 * t - 2.6), 2.0 * sway * sin(t - .5), 1.5 * sway * cos(t - .4)), 'spine': (2.5 + 2.2 * bob * cos(2 * t - 3.3), 2.4 * sway * sin(t - 1.0), -3.0 * sway * cos(t - .5)),
                                         'look': (-3 - 1.8 * bob * cos(2 * t - 3.8), -2.6 * sway * sin(t - 1.2), 2.4 * sway * cos(t - .7)), 'pole': (-1.5 + 2.2 * bob * cos(2 * t - 3.9), 2.2 * sway * sin(t - 1.4), 0), 'cloth': (9 * bob + 5 * bob * cos(2 * t - 5.0), 4.5 * sway * sin(t - 2.2), 0),
                                         'bar': (.006 * bob * cos(2 * t - 3.0), .012 * sway * sin(t - .8), .010 * bob * cos(2 * t - 3.9), 3 * bob * cos(2 * t - 3.4), 2.5 * sway * sin(t - .9), 2 * sway * cos(t - .6))}
    return {**clip, 'beat': beat}


def rest(w):
    t = tau * w; b = 1 - cos(2 * t); d = 1 - cos(2 * t - .6) - (1 - cos(.6)); return {**REST, **basilisk.rest(w), 'spine': (-1.3 * b, .8 * sin(t), 0), 'look': (1.2 * d, 0, 5 * sin(t - .5) + 5 * sin(.5)), 'pole': (-.5 * b, .8 * (sin(t - .5) + sin(.5)), 0), 'cloth': (2.4 * (sin(2 * t - .6) + sin(.6)), 1.8 * (sin(t - .9) + sin(.9)), 0), 'bar': (0, 0, .006 * b, 0, 0, 0)}


LOOPS = {'Idle': dict(frames=96, beat=rest),
         'Walk': ridden(basilisk.gait(28, 72, .62, (.070, .060), (9, 9), .008, (-.05, .05), .012, (4, 7, 9, 11), .8), .7, 1),
         'Run': ridden(basilisk.gait(12, 256, .42, (.100, .085), (11, 11), .014, (-.05, .06), .018, (6, 9, 12, 14), 1.6), 1, 1.1)}
T = lambda *v: v
B = basilisk.KEYS
KEYS = {
    # The lizard looks round as the Basilisk does; the rider looks the other way, over his army.
    'IdleLook': dict(last=96, keys={**{c: {round(1 + (f - 1) * 95 / 83): v for f, v in k.items()} for c, k in B['IdleLook']['keys'].items()},
        'sit': {20: (0, 1, -3), 50: (0, -1, 4), 74: (0, 0, 2)}, 'spine': {20: (-2, 1, -8), 36: (-2, 1, -9), 54: (-2, -1, 9), 70: (-1, 0, 8)}, 'look': {18: (-2, 0, -20), 34: (-4, 0, -24), 54: (-2, 0, 22), 70: (3, 0, 20)},
        'pole': {22: (0, 2, 0), 54: (0, -2, 0), 76: (0, -1, 0)}, 'cloth': {24: (3, 5, 0), 40: (-2, 1, 0), 58: (4, -5, 0), 76: (-1, -2, 0)}, 'bar': {22: (0, 0, .01, 0, 2, -4), 54: (0, 0, .01, 0, -2, 5), 72: (0, 0, .005, 0, 0, 3)}}),
    # The rider hauls the bone up to his chest and leans back while the beast rears its head; he drives it down and forward, and on that word the beast throws its stare.
    'Attack': dict(last=52, events={'charge': 9, 'hit': 26, 'gazeEnd': 36}, keys={**{c: {round(1 + (f - 1) * 51 / 45): v for f, v in k.items()} for c, k in B['Attack']['keys'].items()},
        'sit': {9: (3, 0, 0), 18: (-7, 0, 0), 22: (-8, 0, 0), 26: (7, 0, 0), 36: (6, 0, 0), 45: (1, 0, 0)}, 'spine': {9: (5, 0, 0), 18: (-9, 0, 0), 22: (-11, 0, 0), 26: (13, 0, 0), 29: (10, 0, 0), 36: (10, 0, 0), 46: (-1, 0, 0)},
        'look': {9: (3, 0, 0), 18: (4, 0, 0), 22: (6, 0, 0), 26: (-9, 0, 0), 36: (-8, 0, 0), 46: (0, 0, 0)}, 'bar': {9: (.00, 0, -.02, 6, 0, 0), 17: (-.01, 0, .22, -14, 0, 0), 22: (.00, 0, .27, -20, 0, 0), 26: (.05, 0, .03, 14, 0, 0), 29: (.045, 0, .045, 10, 0, 0), 36: (.045, 0, .04, 10, 0, 0), 46: (0, 0, 0, 0, 0, 0)},
        'pole': {10: (2, 0, 0), 20: (-7, 0, 0), 24: (-6, 0, 0), 28: (7, 0, 0), 33: (1, 0, 0), 38: (3, 0, 0), 47: (0, 0, 0)}, 'cloth': {12: (-5, 0, 0), 22: (14, 0, 0), 27: (24, 0, 0), 31: (-12, 0, 0), 36: (8, 0, 0), 41: (-4, 0, 0), 47: (1, 0, 0)}}),
    # Struck, the beast throws up its head; its legs slide out from under it, forelegs first, and it comes down flat on belly, throat and tail. The rider is thrown forward over the grip
    # and sinks to one side, the standard falls over the flank last.
    'Death': dict(last=84, land=27, events={'land': 27}, keys={
        'at': {5: (-.04, 0, -.02), 10: (-.02, .01, .00), 17: (.04, .01, -.12), 23: (.06, .01, -.24), 27: (.06, .01, -.27), 84: (.06, .01, -.27)},
        'body': {5: (-4, 0, 2), 10: (-3, 2, 2), 17: (5, 3, 1), 23: (2, 2, 0), 28: (0, 1, 0), 84: (0, 1, 0)}, 'waist': {5: (-3, 0, 3), 14: (2, 0, 1), 24: (0, 0, -2), 84: (0, 0, -2)}, 'chest': {5: (-4, 0, 4), 15: (4, 0, -2), 24: (0, 0, -4), 84: (0, 0, -4)},
        'neck': {5: (-18, -3, 6), 11: (-16, 2, -5), 19: (-6, 3, -8), 26: (10, 3, -10), 31: (7, 3, -10), 36: (10, 3, -10), 84: (10, 3, -10)}, 'head': {5: (-13, -5, 8), 11: (-8, 5, -8), 19: (-10, 5, -10), 27: (3, 6, -12), 32: (-3, 6, -12), 37: (3, 6, -12), 84: (3, 6, -12)},
        'tail': {5: T(6, 6, 8, 10, 8, 12, 6, 12), 13: T(9, -6, 11, -10, 11, -12, 9, -12), 23: T(6, -6, 8, -8, 8, -8, 8, -8), 31: T(-7, 2, -5, 5, -3, 8, 0, 10), 38: T(-9, 5, -5, 8, -1, 9, 3, 10), 84: T(-9, 5, -5, 8, -1, 9, 3, 10)},
        'fl': {5: (.02, .01, .05, 14, 4), 11: (.03, .03, 0, 0, 8), 18: (.06, .10, .02, 6, 16), 27: (.08, .20, .0, 0, 28), 84: (.08, .20, 0, 0, 28)}, 'fr': {8: (0, 0, 0, 0, 0), 14: (.02, .04, .03, 14, 8), 21: (.02, .13, .02, 8, 20), 28: (-.02, .21, 0, 0, 30), 84: (-.02, .21, 0, 0, 30)},
        'hl': {10: (0, 0, 0, 0, 0), 18: (-.02, .06, .02, 10, 8), 27: (-.04, .16, 0, 0, 18), 84: (-.04, .16, 0, 0, 18)}, 'hr': {12: (0, 0, 0, 0, 0), 20: (.02, .07, .02, 10, 8), 28: (.05, .17, 0, 0, 18), 84: (.05, .17, 0, 0, 18)},
        'sit': {6: (-8, 0, -4), 13: (-4, 2, -2), 21: (6, 0, 0), 28: (10, -4, 0), 40: (9, -10, 4), 50: (9, -11, 4), 84: (9, -11, 4)}, 'spine': {6: (-12, 0, -8), 13: (-8, 4, -4), 22: (14, 0, 0), 29: (36, -4, 4), 35: (31, -8, 6), 45: (39, -12, 8), 84: (39, -12, 8)},
        'look': {6: (-16, 0, -10), 14: (-6, 0, 6), 22: (6, 0, 0), 30: (24, -6, 4), 37: (16, -8, 8), 46: (24, -10, 10), 84: (24, -10, 10)}, 'bar': {7: (0, 0, .10, -10, 6, 0), 15: (.02, 0, .04, 0, 4, 0), 23: (.05, 0, -.02, 10, 0, 0), 30: (.07, -.02, -.12, 24, -6, 4), 45: (.06, -.04, -.14, 26, -10, 8), 84: (.06, -.04, -.14, 26, -10, 8)},
        'pole': {7: (-8, 0, 0), 15: (-2, 3, 0), 24: (-4, 2, 0), 32: (-9, 14, 0), 39: (-14, 48, 0), 45: (-16, 112, 0), 49: (-16, 105, 0), 53: (-16, 111, 0), 84: (-16, 111, 0)}, 'cloth': {8: (12, 0, 0), 18: (-8, 0, 0), 30: (8, -8, 0), 42: (8, -20, 0), 50: (3, -6, 0), 58: (3, -10, 0), 84: (3, -10, 0)}}),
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
    src, npz, out = sys.argv[sys.argv.index('--') + 1:][:3]; titan.joints(np.load(npz)); os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'titan-orc.blend')); rig, mesh, sc = bpy.data.objects['Armature'], bpy.data.objects['TitanOrc'], bpy.context.scene
    sc.render.fps = FPS; rig.animation_data_create(); info = {}; n = len(mesh.data.vertices)
    def lowest(f): sc.frame_set(f); m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(n * 3); m.vertices.foreach_get('co', co); return float(co[2::3].min())
    for name in ('Idle', 'IdleLook', 'Walk', 'Run', 'Attack', 'Death'):
        act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data.action = act; loop = name in LOOPS; clip = LOOPS[name] if loop else KEYS[name]; last = clip['frames'] + 1 if loop else clip['last']
        states = {f: clip['beat']((f - 1) / (last - 1) % 1) for f in range(1, last + 1)} if loop else table(clip); worst = (0,)
        def key():
            nonlocal worst; prev = {}
            for f, k in states.items(): short = titan.pose(rig, k, prev, f); worst = max(worst, max((round(abs(v), 3), leg, f) for leg, v in short.items()))
        key(); print('LEGS', name, 'farthest from a paw', worst)
        if 'land' in clip:                                                                                        # it rests on the ground once it has fallen, and never goes under it
            land = clip['land']
            for turn_ in range(3):                                                                                # some paws still stand on the ground, so more than once
                off = {f: -.004 - lowest(f) for f in states}
                for f, k in states.items(): part = float(ramp(f, land - 8, land)); k['at'] = (*k['at'][:2], k['at'][2] + max(off[f] * part, off[f] if off[f] > 0 else 0))
                key()
            print('FALL', {f: round(off[f] * 100, 1) for f in range(land - 8, last, 4)})
        info[name] = dict(frames=[1, last], fps=FPS, loop=loop, **({'walkSpeed': clip['speed']} if clip.get('speed') else {}), **({'events': clip['events']} if 'events' in clip else {}))
    rig.animation_data.action = bpy.data.actions['Idle']; sc.frame_start, sc.frame_end = 1, info['Idle']['frames'][1] - 1; sc.frame_set(1); json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1); blend = os.path.join(out, 'titan-orc-clips.blend'); bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    for name, c in info.items() if '--draft' not in sys.argv else ():
        bpy.ops.wm.open_mainfile(filepath=blend); rig, sc = bpy.data.objects['Armature'], bpy.context.scene
        for a in list(bpy.data.actions):
            if a.name != name: bpy.data.actions.remove(a)
        rig.animation_data.action = bpy.data.actions[name]; rig.animation_data.action_slot = rig.animation_data.action.slots[0]; sc.frame_start, sc.frame_end = c['frames']
        bpy.ops.export_scene.gltf(filepath=os.path.join(out, f'{name}.glb'), export_format='GLB', export_animation_mode='ACTIVE_ACTIONS', export_image_format='JPEG'); bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig
        bpy.ops.export_scene.fbx(filepath=os.path.join(out, f'A_TitanOrc_{name}.fbx'), use_selection=True, object_types={'ARMATURE'}, add_leaf_bones=False, use_armature_deform_only=False, bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0)
    print('CLIPS', json.dumps(info))


if __name__ == '__main__': main()
