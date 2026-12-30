"""Check the rig of a unit with a horse in it against the unit standard, and its FBX against the blend (T607).

blender -b --factory-startup --python-exit-code 1 -P check_rig.py -- <slug> <Name> <rig dir>
"""
import json, os, sys
import bpy
import numpy as np
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../..')); slug, name, src = sys.argv[sys.argv.index('--') + 1:][:3]
limit = json.load(open(ROOT + '/content/art/unit-standard.json'))['limits']; bad = []


def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)


def common(where):
    rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']; meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    check(len(rigs) == 1 and rigs[0].name == 'Armature', f'{where}: one armature named Armature'); bones = {b.name: b.parent.name if b.parent else None for b in rigs[0].data.bones}
    check([b for b, p in bones.items() if p is None] == ['root'] and len(bones) <= limit['bones'], f'{where}: root on top, {len(bones)} bones, limit {limit["bones"]}')
    check(len(meshes) <= limit['meshes'] and len(meshes[0].data.materials) <= limit['materials'], f'{where}: one mesh, one material')
    tris = sum(len(p.vertices) - 2 for p in meshes[0].data.polygons); check(tris <= limit['triangles'], f'{where}: {tris} triangles, limit {limit["triangles"]}'); return meshes[0], bones


bpy.ops.wm.open_mainfile(filepath=os.path.join(src, slug + '.blend')); o, bones = common('blend'); co = np.array([v.co for v in o.data.vertices]); names = {g.index: g.name for g in o.vertex_groups}
ws = [{names[g.group]: g.weight for g in v.groups if g.weight > 0} for v in o.data.vertices]; check(all(0 < len(w) <= 4 and abs(sum(w.values()) - 1) < 1e-3 and set(w) <= set(bones) for w in ws), 'every vertex weighted, at most 4 bones, sum 1')
check(abs(co[:, 2].min()) < .01, f'hooves on the floor ({co[:, 2].min() * 100:.1f} cm)')
size = sorted(i.size[0] for i in bpy.data.images if i.users and i.size[0]); check(size == sorted([limit['colorTexture'], limit['otherTexture'], limit['otherTexture']]), f'one texture set at the sizes of the standard {size}')
uv = np.array([l.uv for l in o.data.uv_layers[0].data]); check(len(o.data.uv_layers) == 1 and uv.min() >= -1e-4 and uv.max() <= 1.0001, 'one UV set inside the picture')
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(src, f'SK_{name}.fbx')); o, b = common('fbx'); check(b == bones, 'fbx: same bones')
got = np.array([o.matrix_world @ v.co for v in o.data.vertices]); check(max(np.abs(got.min(0) - co.min(0)).max(), np.abs(got.max(0) - co.max(0)).max()) < .005, 'fbx: same size and place as the blend')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
