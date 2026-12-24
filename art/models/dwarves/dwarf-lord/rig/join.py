"""Join the light body, helm and poleaxe of the Dwarf Lord in one mesh with one texture set (T212).

blender -b -P join.py -- <light-set.glb of model/light> <out dir>
Metres, 1.40 m tall without the helm, facing -Y, T-pose. There are no finger bones: both hands
are closed, the right one round the haft. Writes lord-joined.blend and .glb; the vertex attribute
`part` marks the pieces: 0 body, 1 helm with its mane, 2 poleaxe. grip.json has the line of the
haft in both hands.
"""
import json, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
import join_unit as ju

HEIGHT, AXE = 1.40, 1.06                                         # AXE: length over the height, as in model/light
HOLD = .02                                                      # right hand on the haft, in the piece's own length of 1 from its middle
R = .0265                                                        # radius of the haft; 0.035 in model/light, too thick for his hands
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
O = {}
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); O[o.name.split('_')[0]] = o
body, helm, axe = (O[k] for k in ('body', 'helmet', 'poleaxe'))
p = ju.points(body); lo, H = p[:, 2].min(), np.ptp(p[:, 2])
p = ju.points(axe); mid = (p.min(0) + p.max(0)) / 2; axe.data.transform(Matrix.Scale(1 / np.ptp(p[:, 2]), 4) @ Matrix.Translation(-Vector(mid)))
for o in (body, helm): o.data.transform(Matrix.Scale(HEIGHT / H, 4) @ ju.rot(-90, 'Z') @ Matrix.Translation((0, 0, -lo)))
for o in (body, helm, axe): ju.weld(o)
print('triangles', {o.name: ju.count(o) for o in (body, helm, axe)})

# --- hands, measured on the left one -------------------------------------------------------------------------------------
thumb = lambda c: c.y < (-.012 if c.x < .665 else -.024) and c.x < .712 and c.z < 1.052
HAND = dict(is_thumb=thumb, wrist=.612, knuckle=.647, mid=.036, r=R, slant=12, most=200, thumb=(66, 16), thumb_root=(.640, -.020), start=(.634, .660))
GRIP = {s: ju.bend_hand(body, s, cuts=c, **HAND) for s, c in (('r', (.004, .032, .062)), ('l', (.004, .032, .062)))}

# --- poleaxe: haft slimmed from end cap to socket, blades in the plane of the forearm -------------------------------------
S = AXE * HEIGHT
for v in axe.data.vertices:
    c = v.co; r = np.hypot(c.x, c.y)
    if c.z < .31 and r < .03: k = R / S / .0225; c.x *= k; c.y *= k
g = GRIP['r']; along, away = Vector(g['along']), Vector(g['away'])
m = Matrix((away.cross(along), away, along)).transposed().to_4x4()   # own axes: +Z head, blades on +Y and -Y
axe.data.transform(Matrix.Translation(g['at']) @ m @ Matrix.Scale(S, 4) @ Matrix.Translation((0, 0, -HOLD)))
GRIP['axe'] = {'front': list(along), 'edge': list(away), 'at': g['at'], 'head': (.5 - HOLD) * S, 'butt': (-.5 - HOLD) * S}

# --- nose guard: its upper end leans on the dome instead of standing off it ---------------------------------------------------
bm = bmesh.new(); bm.from_mesh(helm.data); left = set(bm.verts); parts = []
while left:
    todo = [left.pop()]; parts.append(list(todo))
    while todo:
        for v in {v for e in todo.pop().link_edges for v in e.verts} & left: left.remove(v); todo.append(v); parts[-1].append(v)
guard = [q for q in parts if max(abs(v.co.x) for v in q) < .03 and max(v.co.y for v in q) < 0]; assert len(guard) == 1, 'nose guard'
guard = set(guard[0]); dome = BVHTree.FromPolygons([v.co for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces if f.verts[0] not in guard])
high = max(v.co.z for v in guard)
top = [v for v in guard if v.co.z > high - .02]; gap = min(dome.ray_cast(Vector((v.co.x, -1, v.co.z)), Vector((0, 1, 0)))[0].y for v in top) - .004 - min(v.co.y for v in top)
for v in top: v.co.y += gap
bm.to_mesh(helm.data); bm.free(); print('nose guard moved back', round(gap, 3))

# --- one mesh, without what the helm hides of the head ---------------------------------------------------------------------
ju.drop_hidden((body, helm), lambda c: c.z > 1.20 and abs(c.x) < .2)
o = ju.join([body, helm, axe], 'DwarfLord')
ju.one_texture(o, 'lord', 2048, 1024, lambda c, part: part == 0 and c.z > 1.10 and abs(c.x) < .11 and c.y < -.02)
json.dump(GRIP, open(os.path.join(out, 'grip.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'lord-joined.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'lord-joined.glb'), export_format='GLB', export_tangents=True)
c = ju.points(o); print('SAVED', ju.count(o), 'triangles', c.min(0).round(3), c.max(0).round(3))
