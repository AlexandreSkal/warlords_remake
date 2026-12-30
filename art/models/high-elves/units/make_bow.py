"""Give a light bow of the High Elves a loose string and one arrow, so that it can be drawn (T703).

blender -b --factory-startup --python-exit-code 1 -P make_bow.py -- <unit> <bow-light.glb> <out bow-light.glb> [picture.png]

Tripo makes the string as one piece with the wood. That string goes away and a new one with a middle point comes, and an arrow on it.
The result has the axes of the kit of the Humans (as humans/squire/light/make_bow.py): metres, origin where the hand holds it, one end
up (+Z), its back to the enemy (+X), the string behind (-X). String and arrow get flat colours beside the picture of the bow.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../pipeline/tools'))
import join_unit as ju

# turn: degrees that bring its back to +X; tall: metres; grip: middle of the wood in the hand; cord, tie: x of the string at the hand and at its ends; cut: faces behind this x are string; ends: height where it is tied
BOWS = {'longbow': dict(turn=0, tall=1.72, grip=.062, cord=-.047, tie=-.045, cut=-.036, ends=.435),
        'moonguard': dict(turn=-46, tall=1.50, grip=.010, cord=-.062, tie=-.035, cut=-.0385, ends=.430)}
SHELF, ARROW = .070, .66                                                           # how far above the hand the arrow lies; its length
SWATCH = {'string': ((.80, .76, .64), .7, 0), 'shaft': ((.62, .47, .30), .6, 0), 'head': ((.78, .64, .34), .35, 1), 'feather': ((.88, .87, .82), .8, 0)}      # sRGB, roughness, metal

unit, src, out, *pic = sys.argv[sys.argv.index('--') + 1:]; B = BOWS[unit]; k = B['tall']
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
o = next(x for x in bpy.data.objects if x.type == 'MESH'); m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); ju.weld(o)
o.data.transform(ju.rot(B['turn'], 'Z')); before = ju.count(o)
bm = bmesh.new(); bm.from_mesh(o.data)
old = [f for f in bm.faces if f.calc_center_median().x < B['cut'] and abs(f.calc_center_median().z - .5) < B['ends']]
bmesh.ops.delete(bm, geom=old, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
edge = [e for e in bm.edges if len(e.link_faces) == 1]; bmesh.ops.holes_fill(bm, edges=edge, sides=12)
bmesh.ops.transform(bm, matrix=Matrix.Scale(k, 4) @ Matrix.Translation((-B['grip'], 0, -.5)), verts=bm.verts)
uv = bm.loops.layers.uv.active
for f in bm.faces:
    for l in f.loops: l[uv].uv.x *= .5                                              # the pictures become twice as wide
BRACE = (B['grip'] - B['cord']) * k; TIE = B['ends'] * k; names = list(SWATCH)


def face(vs, look):
    f = bm.faces.new(vs); f.smooth = True; i = names.index(look)
    for j, l in enumerate(f.loops): l[uv].uv = (.75 + .06 * math.cos(j * 2), (i + .5) / 4 + .06 * math.sin(j * 2))
    return f


def tube(rows, look):
    """rows: (centre, first half axis, second half axis), sides 3 or 4 from the look."""
    n = 3 if look == 'string' else 4; r = [[bm.verts.new(c + a * math.cos(t) + b * math.sin(t)) for t in (2 * math.pi * (i + .5) / n for i in range(n))] for c, a, b in rows]
    fs = [face((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]), look) for p, q in zip(r, r[1:]) for i in range(n)] + [face(r[0], look), face(r[-1], look)]
    bmesh.ops.recalc_face_normals(bm, faces=fs)


X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)); x0 = -BRACE; x1 = (B['tie'] - B['grip']) * k
tube([(X * x1 - Z * TIE, X * .0036, Y * .0036), (X * x0 + Z * SHELF, X * .0036, Y * .0036), (X * x1 + Z * TIE, X * .0036, Y * .0036)], 'string')
at = lambda x: Vector((x0 + x, 0, SHELF))
tube([(at(x), Y * .0045, Z * .0045) for x in (0, ARROW - .05)], 'shaft')
tube([(at(x), Y * a, Z * b) for x, a, b in ((ARROW - .055, .006, .006), (ARROW - .035, .014, .005), (ARROW, .0008, .0008))], 'head')
for s in (Y, -Y, Z, -Z): face([bm.verts.new(at(x) + s * r) for x, r in ((.02, .004), (.005, .018), (.10, .018), (.14, .004))], 'feather')
bm.to_mesh(o.data); bm.free()

for im in [i for i in bpy.data.images if i.size[0]]:
    w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4); b = np.ones((h, w, 4), np.float32); mark = [n for n in o.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and n.image == im]
    to = {l.to_socket.name for n in mark for l in n.outputs[0].links} | {l.to_node.type for n in mark for l in n.outputs[0].links}
    for i, (rgb, rough, metal) in enumerate(SWATCH.values()): b[i * h // 4:(i + 1) * h // 4, :, :3] = rgb if 'Base Color' in to else (.5, .5, 1) if 'NORMAL_MAP' in to else (1, rough, metal)
    new = bpy.data.images.new(im.name + '_wide', w * 2, h, alpha=False); new.colorspace_settings.name = im.colorspace_settings.name; new.pixels.foreach_set(np.concatenate([a, b], 1).ravel()); new.update(); new.pack()
    for n in mark: n.image = new
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_tangents=True)
print('BOW', unit, 'old string', len(old), 'faces;', before, '->', ju.count(o), 'triangles; brace', round(BRACE, 3), 'shelf', SHELF)
if pic:
    s = bpy.context.scene; s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x, s.render.resolution_y = 700, 1000; s.view_settings.view_transform = 'Standard'
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; n = next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND'); n.inputs[0].default_value = (.5, .5, .5, 1); n.inputs[1].default_value = 1.6
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.type = 'ORTHO'; c.data.ortho_scale = k * 1.05; c.location = (.1, -5, 0); c.rotation_euler = (math.pi / 2, 0, 0); s.render.filepath = os.path.abspath(pic[0]); bpy.ops.render.render(write_still=True)
