"""Longer, thicker and rounder lash for the rigged Daemon (T332).

blender -b --python-exit-code 1 -P longer_lash.py -- <dir of rig/body v001: daemon.blend, grip.json> <out dir>
Same 35 bones and the same triangle budget: four sides and 19 rings instead of six and 13, and every ring is
shared softly by the bones around it, so the lash bends as a curve and not in six straight pieces.
"""
import json, math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector

LONG, THICK, SEGMENTS, SIDES = 1.35, 1.35, 18, 4                                  # length from the first joint; radius; pieces along and round
src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); grip = json.load(open(os.path.join(src, 'grip.json')))
bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'daemon.blend')); rig, o = bpy.data.objects['Armature'], bpy.data.objects['Daemon']; me = o.data
start, end = Vector(grip['whip']['start']), Vector(grip['whip']['end']); way = (end - start).normalized(); size = (end - start).length
LASH = [f'whip_{i:02d}' for i in range(1, 7)]; first = rig.data.bones['whip_01'].head_local.copy(); t0 = (first - start).dot(way); last = t0 + (size - t0) * LONG
part = [d.value for d in me.attributes['part'].data]; along = [(v.co - start).dot(way) for v in me.vertices]
gone = {i for i in range(len(part)) if part[i] == 2 and along[i] > t0 - .05}; rings = {}
for i in gone: rings.setdefault(round((along[i] - t0) / (size - t0) * 12), []).append(i)
radius = [np.mean([(me.vertices[i].co - start - way * along[i]).length for i in rings[k]]) for k in range(13)]
side_ = way.cross(Vector((0, 0, 1))).normalized(); top_ = side_.cross(way); angle = lambda i: math.atan2((me.vertices[i].co - start).dot(top_), (me.vertices[i].co - start).dot(side_)) % math.tau
rings = {k: sorted(v, key=angle) for k, v in rings.items()}; assert sorted(rings) == list(range(13)) and all(len(v) == 6 for v in rings.values())
uv = me.uv_layers[0].data; leather = {}                                           # the picture on each of the 12 x 6 old sides: (piece, side) -> corner -> uv
for q in me.polygons:
    if not set(q.vertices) <= gone: continue
    for k in range(12):
        for m in range(6):
            corner = {rings[k][m]: (0, 0), rings[k][(m + 1) % 6]: (1, 0), rings[k + 1][m]: (0, 1), rings[k + 1][(m + 1) % 6]: (1, 1)}
            if set(q.vertices) <= set(corner): leather.setdefault((k, m), {}).update({corner[me.loops[l].vertex_index]: np.array(uv[l].uv) for l in q.loop_indices})
assert len(leather) == 72 and all(len(c) == 4 for c in leather.values()), len(leather)
def picture(k, m, across, down): c = leather[k, m]; return tuple((c[0, 0] * (1 - across) + c[1, 0] * across) * (1 - down) + (c[0, 1] * (1 - across) + c[1, 1] * across) * down)

bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); lay = bm.loops.layers.uv.active; kind = bm.verts.layers.int['part']; dv = bm.verts.layers.deform.active; index = {g.name: g.index for g in o.vertex_groups}
bmesh.ops.delete(bm, geom=[bm.verts[i] for i in gone], context='VERTS')
x = way.cross(Vector((0, 0, 1))).normalized(); z = x.cross(way); ring = []
def weights(b):
    """b: place along the lash in bones, 0 to 6. A quadratic B-spline over the bones; the first ring still belongs half to the hand."""
    w = {}
    for i, k in enumerate(['hand_r'] + LASH):
        d = abs(b - (i - .5)); v = .75 - d * d if d < .5 else .5 * (1.5 - d) ** 2 if d < 1.5 else 0
        if v > 0: w[k] = v
    n = sum(w.values()); return {k: v / n for k, v in w.items()}
for j in range(-1, SEGMENTS + 1):                                                 # ring -1 sits in the collar of the handle
    t = max(j, 0) / SEGMENTS; r = float(np.interp(t * 12, range(13), radius)) * THICK; c = start + way * (t0 + (last - t0) * t if j >= 0 else -.01); row = []
    for k in range(SIDES):
        a = math.tau * (k + .5) / SIDES; v = bm.verts.new(c + x * r * math.cos(a) + z * r * math.sin(a)); v[kind] = 2
        for b, w in ({'hand_r': 1.} if j < 0 else weights(t * 6)).items(): v[dv][index[b]] = w
        row.append(v)
    ring.append(row)
for i in range(SEGMENTS + 1):
    j = max(i - 1, 0); k_ = min(int((j + .5) / SEGMENTS * 12), 11); a, b = (min(max(q / SEGMENTS * 12 - k_, .02), .98) for q in (j, j + 1))
    for k in range(SIDES):
        m = (k + 1) % SIDES; f = bm.faces.new((ring[i][k], ring[i][m], ring[i + 1][m], ring[i + 1][k])); f.smooth = True
        for l, (u, v) in zip(f.loops, ((.04, a), (.96, a), (.96, b), (.04, b))): l[lay].uv = picture(k_, k, u, v)
f = bm.faces.new(ring[-1]); f.smooth = True
for l in f.loops: l[lay].uv = picture(11, 0, .5, .97)
new = [f for f in bm.faces if any(v in set(sum(ring, [])) for v in f.verts)]; bmesh.ops.recalc_face_normals(bm, faces=new); bmesh.ops.triangulate(bm, faces=new); bm.to_mesh(me); bm.free()

bpy.context.view_layer.objects.active = rig; rig.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
for i, b in enumerate(LASH):
    e = rig.data.edit_bones[b]; d = first + way * (last - t0) * i / 6 - e.head; e.tail += d; e.head += d
bpy.ops.object.mode_set(mode='OBJECT'); grip['whip']['end'] = list(start + way * last); json.dump(grip, open(os.path.join(out, 'grip.json'), 'w'), indent=1)
print('LASH', f'{size - t0:.2f} m -> {last - t0:.2f} m from the first joint; triangles', sum(len(p.vertices) - 2 for p in me.polygons), 'bones', len(rig.data.bones))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'daemon.blend'), compress=True); bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'daemon.glb'), export_format='GLB', export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_Daemon.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
