"""Key the clips of what has no limbs, a machine or a spirit (T703): every frame from a function in ../<unit>/animation/clips.py.

blender -b --factory-startup --python-exit-code 1 -P stiff_clips.py -- <unit> <dir with <unit>.blend> <out dir>
CLIPS there: name -> dict(at=function, frames, loop, events, speed cm/s). at(frame) gives bone -> (turns about X, Y, Z in degrees, move in metres, size), the last two may be left out.
A bone in `ground` is lifted until what it carries is not under the floor; in a clip with `low` it is put on the floor then (at(f)['low'] True).
"""
import json, math, os, runpy, sys
import bpy
import numpy as np
from mathutils import Euler, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); unit, src, out = sys.argv[sys.argv.index('--') + 1:][:3]; U = os.path.join(HERE, '..', unit); sys.path[:0] = [U + '/rig', HERE, os.path.join(HERE, '../../../pipeline/tools')]
M = runpy.run_path(U + '/animation/clips.py'); CLIPS = M['CLIPS']; os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=os.path.join(src, unit + '.blend')); sc = bpy.context.scene; rig = bpy.data.objects['Armature']; mesh = next(x for x in bpy.data.objects if x.type == 'MESH'); rig.animation_data_create(); info = {}
names = {g.index: g.name for g in mesh.vertex_groups}; main_ = np.array([names[max(v.groups, key=lambda g: g.weight).group] for v in mesh.data.vertices])


def lowest(skip):
    m = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', co); return co[2::3][~np.isin(main_, skip)].min()


for name, c in CLIPS.items():
    act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data.action = act; prev = {}
    for f in range(1, c['frames'] + 1):
        k = c['at'](f); lift = k.pop('floor', None)
        for b in rig.pose.bones:
            t, at, size = (*k.get(b.name, ()), (0, 0, 0), (0, 0, 0), 1)[:3] if len(k.get(b.name, ())) == 0 else (*k[b.name], *((0, 0, 0), 1)[len(k[b.name]) - 1:]); b.rotation_mode = 'QUATERNION'; q = Euler([math.radians(a) for a in t]).to_quaternion()
            if b.name in prev and q.dot(prev[b.name]) < 0: q.negate()
            prev[b.name] = q; b.rotation_quaternion, b.location, b.scale = q, Vector(at), (size,) * 3
        if lift: bpy.context.view_layer.update(); bone, skip = lift; rig.pose.bones[bone].location.z += max(0, .002 - lowest(skip))
        for b in rig.pose.bones:
            for ch in ('rotation_quaternion', 'location', 'scale'): b.keyframe_insert(ch, frame=f)
    info[name] = dict(frames=[1, c['frames']], fps=24, loop=c['loop'], wbc2='own', wbc2Frames=[], **({'events': c['events']} if 'events' in c else {}), **({M['SPEED']: c['speed']} if 'speed' in c else {}))
rig.animation_data.action = bpy.data.actions['Idle']; sc.render.fps = 24; sc.frame_start, sc.frame_end = 1, info['Idle']['frames'][1] - 1; sc.frame_set(1); json.dump(info, open(os.path.join(out, 'clips.json'), 'w'), indent=1); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, unit + '-clips.blend'), compress=True); print('CLIPS', {k: v['frames'][1] for k, v in info.items()})
