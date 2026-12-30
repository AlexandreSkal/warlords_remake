"""The Goblin on the seat of the Gobshooter, from his own rigged light model (T675).

blender -b --factory-startup --python-exit-code 1 -P goblin.py -- <goblin.blend of orcs/goblin rig/body> <out dir> [triangles] [--draft]

His club is left out, he is drawn at .75 (1.35 m standing) and seated by his bones: bent forward, knees up, both hands on the front
corners of the seat. The pose becomes his rest; then he gets fewer triangles and his own picture baked again.
Writes goblin-light.glb and goblin-seated.blend (mesh with weights, armature with the bones of SIT).
"""
import json, math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector, Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../../concepts/orcs/gobshooter'), os.path.join(HERE, '../../../dwarves/dwarf-infantry/light')]
from gob import Goblin, SIT
from machine import GOBLIN
SIZE = .75


class Body:
    """The Goblin in the pose his file has at rest."""
    def __init__(self, rig):
        self.b = rig.pose.bones
        for b in self.b: b.rotation_mode = 'QUATERNION'; b.matrix_basis = Matrix()


def seated(body):
    """The pose SIT of gob.py, on the bones of the file; so the rest of the model and the clips cannot differ."""
    g = Goblin().pose(SIT)
    for k in GOBLIN: n = 'pelvis' if k == 'goblin' else k; m = g[k].copy(); m.translation = m.translation / SIZE; body.b[n].matrix = m; bpy.context.view_layer.update()


def peak(o):
    """The small bent point on top of his cap: the approved concept and WBC2 have it, the Goblin on foot does not. Leather of the cap."""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); head = o.vertex_groups['head'].index; w = bm.verts.layers.deform.verify(); uv = bm.loops.layers.uv.active; lay = bm.verts.layers.int['part']
    top = max((v for v in bm.verts if v[lay] == 0 and v[w].get(head, 0) > .5 and abs(v.co.x) < .05), key=lambda v: v.co.z); f0 = max(top.link_faces, key=lambda f: f.calc_area()); mat = f0.material_index; spot = sum((l[uv].uv for l in f0.loops), Vector((0, 0))) / len(f0.loops)
    rings = []
    for (y, z, r) in ((0, -.030, .052), (.004, .018, .030), (.012, .046, .015)): rings.append([bm.verts.new(top.co + V((r * math.cos(a), y + r * math.sin(a), z))) for a in [math.pi * k / 3 for k in range(6)]])
    tip = bm.verts.new(top.co + V((0, .030, .074))); faces = [bm.faces.new((a[k], a[(k + 1) % 6], b[(k + 1) % 6], b[k])) for a, b in zip(rings, rings[1:]) for k in range(6)] + [bm.faces.new((rings[-1][k], rings[-1][(k + 1) % 6], tip)) for k in range(6)]
    for f in faces:
        f.material_index = mat; f.smooth = True
        for l in f.loops: l[uv].uv = spot + Vector((l.vert.co.x - top.co.x, l.vert.co.z - top.co.z)) * .08; l.vert[w][head] = 1
    bm.to_mesh(me); bm.free()


def main():
    src, out, *rest = sys.argv[sys.argv.index('--') + 1:]; draft = '--draft' in rest; want = int(rest[0]) if rest and rest[0].isdigit() else 2600; os.makedirs(out, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=src); rig, o = bpy.data.objects['Armature'], bpy.data.objects['Goblin']; me = o.data
    if rig.animation_data: rig.animation_data_clear()
    part = np.array([d.value for d in me.attributes['part'].data]); size = {int(p): float(np.ptp(np.array([v.co for v in me.vertices])[part == p], axis=0).max()) for p in np.unique(part)}; print('parts', size)
    club = [p for p in size if p != 0]; bm = bmesh.new(); bm.from_mesh(me); lay = bm.verts.layers.int['part']; bmesh.ops.delete(bm, geom=[v for v in bm.verts if v[lay] in club], context='VERTS'); bm.to_mesh(me); bm.free()
    peak(o); body = Body(rig); seated(body); bpy.context.view_layer.update()
    # the pose becomes the rest
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers):
        if m.type == 'ARMATURE': bpy.ops.object.modifier_apply(modifier=m.name)
    o.select_set(False); rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.armature_apply(); bpy.ops.object.mode_set(mode='OBJECT')
    o.parent = None; scale = Matrix.Scale(SIZE, 4); o.data.transform(scale); rig.data.transform(scale)
    print('BOX', np.array([v.co for v in o.data.vertices]).min(0).round(3), np.array([v.co for v in o.data.vertices]).max(0).round(3), 'triangles', sum(len(p.vertices) - 2 for p in o.data.polygons))
    low = o.copy(); low.data = o.data.copy(); bpy.context.scene.collection.objects.link(low); low.name = low.data.name = 'goblin_light'
    bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active = low
    # the face, ears and hands keep more
    co = np.array([v.co for v in low.data.vertices]); g = low.vertex_groups.new(name='keep'); face = np.array(rig.data.bones['head'].head_local); names = {x.index: x.name for x in low.vertex_groups}
    for i, v in enumerate(low.data.vertices):
        w = {names[q.group]: q.weight for q in v.groups}; k = .85 if w.get('head', 0) > .5 and co[i][1] < face[1] - .02 else .6 if w.get('head', 0) > .5 else .45 if any(w.get('hand_' + s, 0) > .5 for s in 'lr') else 0
        g.add([i], k, 'REPLACE')
    m = low.modifiers.new('d', 'DECIMATE'); m.use_collapse_triangulate = True; m.vertex_group = 'keep'; m.invert_vertex_group = True; m.vertex_group_factor = 1.0; n = sum(len(p.vertices) - 2 for p in low.data.polygons)
    lo, hi = 0, 1
    for _ in range(12):
        m.ratio = (lo + hi) / 2; q = sum(len(p.vertices) - 2 for p in low.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().polygons)
        if q > want: hi = m.ratio
        else: lo = m.ratio
    m.ratio = lo; bpy.ops.object.modifier_apply(modifier='d'); low.vertex_groups.remove(low.vertex_groups['keep']); print('GOBLIN', sum(len(p.vertices) - 2 for p in low.data.polygons), 'triangles')
    from bake import bake_from_high
    if draft:
        bpy.data.objects.remove(o)
    else:
        for a in ('custom_normal', 'cloth', 'part'):
            if a in low.data.attributes: low.data.attributes.remove(low.data.attributes[a])
        while low.data.uv_layers: low.data.uv_layers.remove(low.data.uv_layers[0])
        bake_from_high(o, low, out, 2048, .012, .035, angle=60); bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active = low
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'goblin-light.glb'), use_selection=True, export_format='GLB', export_skins=False)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'goblin-seated.blend'), compress=True)


if __name__ == '__main__': main()
