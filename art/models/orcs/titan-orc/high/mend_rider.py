"""Take the third horn off the brow of the rider: Tripo read the two horn tips of the side views as one more in the middle (T676).

    blender -b --factory-startup --python-exit-code 1 -P mend_rider.py -- <Tripo, decoded .glb> <out .glb>        (front +X, up +Z, arms 1 wide)
"""
import sys
import bpy, bmesh
from mathutils import Vector
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); o = next(x for x in bpy.data.objects if x.type == 'MESH'); o.data.transform(o.matrix_world); o.parent = None; o.matrix_world.identity(); o.name = 'rider'
bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
gone = [v for v in bm.verts if abs(v.co.y) < .016 and (v.co.x > .064 and v.co.z > .4035 or v.co.x > .092 and v.co.z > .3985)]; print('horn', len(gone)); bmesh.ops.delete(bm, geom=gone, context='VERTS')
rim = [e for e in bm.edges if e.is_boundary and all(v.co.z > .39 and abs(v.co.y) < .03 and v.co.x > .05 for v in e.verts)]; print('rim', len(rim))
new = bmesh.ops.holes_fill(bm, edges=rim, sides=0)['faces']; new = bmesh.ops.triangulate(bm, faces=new)['faces']; bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
uv = bm.loops.layers.uv.active; near = [f for f in bm.faces if f not in set(new) and .02 < abs(f.calc_center_median().y) < .028 and f.calc_center_median().z > .398 and f.calc_center_median().x > .085]
ref = near[0].loops[0][uv].uv.copy(); print('paint from', near[0].calc_center_median())                       # one spot of the dark leather that wraps the yoke
for f in new:
    f.smooth = True
    for l in f.loops: l[uv].uv = ref
soft = [v for v in bm.verts if v.co.x > .066 and v.co.z > .394 and abs(v.co.y) < .024]
for _ in range(14): bmesh.ops.smooth_vert(bm, verts=soft, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.to_mesh(o.data); bm.free(); o.data.customdata_custom_splitnormals_clear() if hasattr(o.data, 'customdata_custom_splitnormals_clear') else None
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth()
for x in list(bpy.data.objects):
    if x != o: bpy.data.objects.remove(x)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True)
