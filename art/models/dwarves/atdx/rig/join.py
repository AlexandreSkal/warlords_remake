"""Join the light pieces of the Titan in one mesh with one texture set (T540; from the Firebat, T527).

blender -b --factory-startup --python-exit-code 1 -P join.py -- <light-set.glb of model/light> <body-multiview.glb> <bearer-multiview.glb> <out dir> [--draft]
The pieces stay where the accepted light set has them. Metres, facing -Y, soles on the floor. One bearer, one shield, one pole and one shoulder
pad are baked; their copies share the picture. The two Tripo models only tell where each point of a man lay in his T-pose: attribute `tpose`,
from which rig.py takes the weights, because in the pose of the game arms, lap and chest lie against each other.
Writes atdx-joined.blend and .glb. Vertex attributes: `part`, the index in PARTS of titan.py; `tpose`, in the units of Tripo (front +X).
"""
import os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../../../pipeline/tools')]
import join_unit as ju
from bake import _pixels
from titan import MIRROR, OWN, PARTS, TURN, pose

src, body, bearer, out = sys.argv[sys.argv.index('--') + 1:][:4]; SIZE, SMALL = (512, 512) if '--draft' in sys.argv else (2048, 1024)
# how much more picture than the wood of the throne; heads get more again
MORE = {'throne': .62, 'standard': .85, 'pole_l': .6, 'king': 1.5, 'pad_l': 1.3, 'helmet': 1.6, 'hammer': 1.5, 'bearer_fl': 1.15, 'shield_fl': 1.}


def t_pose(o, path, piece, at):
    """Give the points of a light man their place in the T-pose, from the nearest point of the high model that faces the same way. at: where he stands in the group."""
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); bpy.context.view_layer.update()
    new = [x for x in bpy.data.objects if x not in old]; h = next(x for x in new if x.type == 'MESH'); h.data.transform(h.matrix_world); h.parent = None; h.matrix_world = Matrix()
    n = len(h.data.vertices); p = np.empty(n * 3); h.data.vertices.foreach_get('co', p); h.data.attributes.new('tpose', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', p)
    q = pose.apply(h, piece); n = len(q); t = np.empty(n * 3); h.data.attributes['tpose'].data.foreach_get('vector', t); t = t.reshape(-1, 3); no = np.empty(n * 3); h.data.vertices.foreach_get('normal', no); no = no.reshape(-1, 3)
    pick = np.arange(0, n, 3); kd = KDTree(len(pick))
    for i in pick: kd.insert(q[i], int(i))
    kd.balance(); back = (Matrix.Translation(at) @ TURN.inverted()); turn = TURN.inverted().to_3x3(); far = 0; put = o.data.attributes.new('tpose', 'FLOAT_VECTOR', 'POINT').data
    for v in o.data.vertices:
        c, d = back @ v.co, np.array(turn @ v.normal); near = kd.find_n(c, 60); good = [k for k in near if no[k[1]] @ d > .3] or near; put[v.index].vector = t[good[0][1]]; far = max(far, good[0][2])
    print('T-POSE', piece, 'farthest point of the high model', round(far * 100, 1), 'cm')
    for x in new: bpy.data.objects.remove(x)


def part_limbs(o, scale, most=.20):
    """Cut the skin that grew between the king's arms and his lap or belly when the light model was closed: faces from an arm to
    something else whose corners lay far apart in the T-pose.
    Both wounds are closed again; each patch takes one colour from its edge."""
    bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.verts.layers.float_vector['tpose']; uv = bm.loops.layers.uv['src']; before = len(bm.faces)
    far = lambda e: (e.verts[0][lay] - e.verts[1][lay]).length * scale - e.calc_length()
    was = {e for e in bm.edges if len(e.link_faces) == 1}; limb = lambda v: abs(v[lay].y) > .19 and v[lay].z > .1
    web = [f for f in bm.faces if len({limb(v) for v in f.verts}) == 2 and max(far(e) for e in f.edges) > most]
    print('WEB', [(tuple(round(c, 2) for c in f.calc_center_median()), round(max(far(e) for e in f.edges), 2)) for f in web])
    bmesh.ops.delete(bm, geom=web, context='FACES'); hole = [e for e in bm.edges if len(e.link_faces) == 1 and e not in was]; new = bmesh.ops.holes_fill(bm, edges=hole, sides=0)['faces']
    new = bmesh.ops.triangulate(bm, faces=new)['faces']; bmesh.ops.recalc_face_normals(bm, faces=new)
    nt = o.data.materials[0].node_tree; im = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Base Color'].links[0].from_node.image; a = _pixels(im)[..., :3]; h, w = a.shape[:2]; left = set(new)
    while left:                                                              # each patch gets one colour, the one most like all those round it
        todo = [left.pop()]; patch = list(todo)
        while todo:
            for g in {g for e in todo.pop().edges for g in e.link_faces} & left: left.remove(g); todo.append(g); patch.append(g)
        near = [k[uv].uv.copy() for v in {v for f in patch for v in f.verts} for k in v.link_loops if k.face not in new]; c = np.array([a[int(q.y * h) % h, int(q.x * w) % w] for q in near]); spot = near[int(np.abs(c[:, None] - c[None]).sum((1, 2)).argmin())]
        for f in patch:
            for l, d in zip(f.loops, ((-1, -1), (1, -1), (0, 1))): l[uv].uv = spot + Vector(d) * .001
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    print('WEB cut', len(web), 'faces, closed with', len(new), 'still open', sum(len(e.link_faces) == 1 for e in bm.edges) - len(was), 'triangles', before, '->', len(bm.faces)); bm.to_mesh(o.data); bm.free(); o.data.update()


os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); bpy.context.view_layer.update(); got, place = {}, {}
for x in [x for x in bpy.data.objects if x.type == 'MESH']: place[x.name] = TURN @ x.matrix_world.copy(); got[x.name] = x
moved = {name: place[name] @ place[first].inverted() for name, first in [('pole_r', 'pole_l')] + [(f'shield_{m}', 'shield_fl') for m in ('fr', 'rl', 'rr')]}
rear = place['bearer_rl'] @ place['bearer_fl'].inverted(); moved.update(pad_r=MIRROR, bearer_fr=MIRROR, bearer_rl=rear, bearer_rr=MIRROR @ rear)
got['pad_l'] = got.pop('pads'); place['pad_l'] = place['pads']; own = []
for name in OWN: x = got[name]; x.data = x.data.copy(); x.parent = None; x.data.transform(place[name]); x.matrix_world = Matrix(); x.name = name; own.append(x)
for x in list(bpy.data.objects):
    if x not in own: bpy.data.objects.remove(x)
for x in own:
    ju.weld(x); nt = x.data.materials[0].node_tree; to = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color']; via = to.links[0].from_node
    if via.type == 'MIX':                                                    # the king came with a colour by point; the first one, which is shown, must be white, or the look of model/light would change
        assert min(min(d.color[:3]) for d in x.data.color_attributes[0].data) > .99; nt.links.new(next(l.from_socket for i in via.inputs for l in i.links if l.from_node.type == 'TEX_IMAGE'), to)
    while x.data.color_attributes: x.data.color_attributes.remove(x.data.color_attributes[0])
x = own[OWN.index('pad_l')]; bm = bmesh.new(); bm.from_mesh(x.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x < 0], context='VERTS'); bm.to_mesh(x.data); bm.free()
king, man = own[OWN.index('king')], own[OWN.index('bearer_fl')]
t_pose(king, body, 'body', (0, 0, 0)); t_pose(man, bearer, 'bearer', (-pose.AT['f'], -pose.OUT, 0))
part_limbs(king, 2.16)
# Under the king and inside the seat nothing is ever seen: he never stands up.
ju.drop_hidden(own, lambda c: c.z < 2.28 and abs(c.x) < .75 and c.y > -.75 and c.z > 1.45, rays=500)
for x in own:
    if 'tpose' not in x.data.attributes: x.data.attributes.new('tpose', 'FLOAT_VECTOR', 'POINT')
o = ju.join(own, 'Titan')


def more(c, part):
    name = OWN[part]; k = MORE[name]
    return k * (1.35 if name == 'king' and c.z > 2.93 else 1.25 if name == 'bearer_fl' and c.z > 1.45 else 1)
ju.one_texture(o, 'atdx', SIZE, SMALL, more, layout=ju.charts)

bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.verts.layers.int['part']
for name in PARTS[len(OWN):]:
    first = next(k for k in OWN if k[:4] == name[:4]); m = moved[name]
    new = bmesh.ops.duplicate(bm, geom=list({g for f in bm.faces if f.verts[0][lay] == PARTS.index(first) for g in (f, *f.edges, *f.verts)}))['geom']
    for v in new:
        if isinstance(v, bmesh.types.BMVert): v.co = m @ v.co; v[lay] = PARTS.index(name)
    if m.determinant() < 0: bmesh.ops.reverse_faces(bm, faces=[f for f in new if isinstance(f, bmesh.types.BMFace)])
bm.to_mesh(o.data); bm.free(); o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'atdx-joined.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'atdx-joined.glb'), export_format='GLB', export_tangents=True)
c = ju.points(o); print('SAVED', ju.count(o), 'triangles', len(c), 'points', c.min(0).round(3), c.max(0).round(3))
