"""Check the light pieces against the unit standard: blender -b -P verify.py -- <dir with *-light.glb> [piece ...]"""
import json, os, sys
import bpy

args = sys.argv[sys.argv.index('--') + 1:]; src, pieces = args[0], args[1:] or ('body', 'hat', 'axe', 'shield')
root = os.path.dirname(os.path.abspath(__file__))
while not os.path.exists(os.path.join(root, 'content/art/unit-standard.json')): root = os.path.dirname(root)
limit = json.load(open(os.path.join(root, 'content/art/unit-standard.json')))['limits']['triangles']
bad, total = [], 0
def check(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok: bad.append(text)
for piece in pieces:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(src, piece + '-light.glb'))
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']; me = meshes[0].data
    tris = sum(len(p.vertices) - 2 for p in me.polygons); total += tris
    check(len(meshes) == 1 and len(me.materials) == 1, f'{piece}: one mesh, one material')
    check(len(me.uv_layers) == 1 and all(-.001 <= c <= 1.001 for l in me.uv_layers[0].data for c in l.uv), f'{piece}: one UV set inside the picture')
    check(sum(p.area < 1e-9 for p in me.polygons) == 0, f'{piece}: no empty faces')
    bsdf = next(n for n in me.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    check(all(bsdf.inputs[k].links for k in ('Base Color', 'Roughness', 'Normal')), f'{piece}: colour, roughness and normal pictures')
    print('     ', piece, tris, 'triangles')
check(total <= limit, f'{total} triangles together, limit {limit}')
print('RESULT', 'FAILED' if bad else 'passed'); sys.exit(bool(bad))
