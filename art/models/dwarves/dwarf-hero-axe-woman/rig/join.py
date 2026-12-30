"""Join the light body and the standard of the Axe Woman in one mesh with one texture set; her axe stays a mesh of its own (T606, method of T583).

blender -b --factory-startup --python-exit-code 1 -P join.py -- <dir with body-, weapon- and standard-light.glb> <out dir> [--shape]
Metres, 1.50 m tall, facing -Y, T-pose. No finger bones: both hands are closed, the right one round the axe, the left one round
the standard. Writes axe-woman-joined.blend; the vertex attribute `part` marks the pieces of the body mesh: 0 body, 1 standard.
The object WarAxe has its origin where the hand closes, haft +Z to the head, blade +X ("Sockets" in art/pipeline/README.md).
grip.json has the line of both hafts. --shape stops before the bake.
The half cape and the coat grew together where they touch: free_cape() cuts them apart, so that it can swing.
free_hair() does the same between her hair and the steel cap on her shoulder.
The vertex attributes `cape` and `hair` are 1 there (`hair`: skin and leather too, it only counts beside the cap).
"""
import json, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/tools'))
import join_unit as ju
from bake import _pixels

R = .0245                                                        # radius of both hafts in the hands; 0.033 and 0.029 in model/light, too thick for her fingers
HOLD = {'axe': .17, 'standard': .84}                             # height of the hand on each piece, from its lower end
LONG = .80                                                       # length of the axe
src, out, *more = sys.argv[sys.argv.index('--') + 1:]
os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)


def bring(piece, name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, piece + '-light.glb')); new = set(bpy.data.objects) - old
    o = next(o for o in new if o.type == 'MESH'); m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); o.name = name
    for e in new - {o}: bpy.data.objects.remove(e)
    ju.weld(o); return o


def upright(o, turn, tall):
    o.data.transform(turn); c = ju.points(o); o.data.transform(Matrix.Scale(tall / np.ptp(c[:, 2]), 4) @ Matrix.Translation((0, 0, -c[:, 2].min())))


body, axe, standard = bring('body', 'body'), bring('weapon', 'WarAxe'), bring('standard', 'standard')
upright(body, ju.rot(-90, 'Z'), 1.5); upright(axe, ju.rot(90, 'Z') @ ju.rot(-90, 'X'), LONG)      # the axe stands on 0, head up, blade +X
c = ju.points(axe); c = c[c[:, 2] < .35]; mid = (c.min(0) + c.max(0)) / 2; axe.data.transform(Matrix.Translation((-mid[0], -mid[1], 0)))     # haft on the axis
print('triangles', {o.name: ju.count(o) for o in (body, axe, standard)}, 'haft', (c.max(0) - c.min(0))[:2].round(3))


def outward(new):
    """New faces look to the same side as the old ones they touch; the old ones stay as they are (recalc_face_normals turned the open coat inside out)."""
    left = set(new)
    while left:
        ready = [(f, l) for f in left for l in f.loops if l.link_loop_radial_next != l and l.link_loop_radial_next.face not in left]
        if not ready: break
        done = set()
        for f, l in ready:
            if f in done: continue
            done.add(f)
            if l.link_loop_radial_next.vert == l.vert: f.normal_flip()
        left -= done


def free_hair():
    """Her hair and the steel cap on her right shoulder touch in the T-pose and grew together: cut them apart. Each side is closed by itself."""
    me = body.data; img = next(i for i in bpy.data.images if i.name.startswith('body') and 'color' in i.name); px = _pixels(img); size = px.shape[0]
    me.attributes.new('hair', 'INT', 'POINT'); bm = bmesh.new(); bm.from_mesh(me); H = bm.verts.layers.int['hair']; uvs = bm.loops.layers.uv.active; before = {e for e in bm.edges if len(e.link_faces) == 1}; warm = {}
    for f in bm.faces:
        q = [l[uvs].uv for l in f.loops]; w = np.random.default_rng(f.index).dirichlet(np.ones(len(q)), 24); u = (w @ np.array(q) * size).astype(int) % size; c = px[u[:, 1], u[:, 0], :3]; warm[f] = float((c[:, 0] > c[:, 2] * 1.6).mean()) > .5
    for _ in range(3):                                           # the leather rim of the cap is warm too, but small
        share = {f: (lambda t: sum(l for l, k in t if k) / max(sum(l for l, _ in t), 1e-9))([(e.calc_length(), warm[g]) for e in f.edges for g in e.link_faces if g != f]) for f in bm.faces}; warm = {f: share[f] > (.34 if warm[f] else .66) for f in bm.faces}
    near = lambda c: -.36 < c.x < -.075 and 1.08 < c.z < 1.31
    border = [e for e in bm.edges if len(e.link_faces) == 2 and warm[e.link_faces[0]] != warm[e.link_faces[1]] and all(near(v.co) for v in e.verts)]
    bmesh.ops.split_edges(bm, edges=border); new = []
    for v in bm.verts: v[H] = sum(warm.get(f, False) for f in v.link_faces) * 2 > len(v.link_faces)
    for side in (True, False):
        rim = [e for e in bm.edges if len(e.link_faces) == 1 and e not in before and warm.get(e.link_faces[0]) == side]; links = {}
        for e in rim:
            for p, q in (e.verts, reversed(e.verts)): links.setdefault(p, []).append(q)
        while any(links.values()):                               # rings, or chains from one end of the cut to the other, closed by a straight edge
            path = [next((v for v in links if len(links[v]) == 1), next(v for v in links if links[v]))]
            while links[path[-1]]: v = path[-1]; w = links[v].pop(); links[w].remove(v); path.append(w)
            ring = path[:-1] if path[0] == path[-1] else path; ring = list(dict.fromkeys(ring))
            for t in tessellate_polygon([[v.co for v in ring]]) if len(ring) > 2 else ():
                if len(set(t)) == 3 and not bm.faces.get([ring[j] for j in t]): f = bm.faces.new([ring[j] for j in t]); new.append((f, side))
    rim = [e for e in bm.edges if len(e.link_faces) == 1 and e not in before]      # what is left where two chains met
    if rim: new += [(f, sum(v[H] for v in f.verts) * 2 > len(f.verts)) for f in bmesh.ops.triangulate(bm, faces=bmesh.ops.holes_fill(bm, edges=rim, sides=0)['faces'])['faces']]
    rim = {e for e in bm.edges if len(e.link_faces) == 1 and e not in before}; loose = [f for f in bm.faces if sum(e in rim for e in f.edges) == 2]
    new = [n for n in new if n[0] not in loose]; bmesh.ops.delete(bm, geom=loose, context='FACES')      # a flap that hangs on an edge which already has both its faces
    flat = lambda f: abs(sum(a[uvs].uv.cross(b[uvs].uv) for a, b in zip(f.loops, [*f.loops][1:] + [f.loops[0]]))) / 2; own = {f for f, _ in new}; zone = lambda f: near(f.calc_center_median())
    dense = float(np.median([np.sqrt(flat(f) / f.calc_area()) for f in bm.faces if f not in own and f.calc_area() > 1e-5])); spot = {}
    for k in (True, False): g = max((f for f in bm.faces if f not in own and warm.get(f) == k and zone(f)), key=flat); spot[k] = sum((l[uvs].uv for l in g.loops), Vector((0, 0))) / len(g.loops)
    outward(own); bm.normal_update()
    for i, (f, k) in enumerate(new):
        c = f.calc_center_median(); x = (f.verts[1].co - f.verts[0].co).normalized(); y = f.normal.cross(x)
        for l in f.loops: l[uvs].uv = spot[k] + Vector(((l.vert.co - c).dot(x), (l.vert.co - c).dot(y))) * .05 * dense + Vector((i % 7, i // 7)) * 1e-5
    print('hair: split', len(border), 'edges, closed with', len(new), '; still open', sum(len(e.link_faces) == 1 and e not in before for e in bm.edges)); bm.to_mesh(me); bm.free(); me.update()


def free_cape():
    """Tell the faces of the cape by their blue, split the mesh along its border and close both sides behind it. Nothing changes at rest."""
    me = body.data; img = next(i for i in bpy.data.images if i.name.startswith('body') and 'color' in i.name); px = _pixels(img); size = px.shape[0]
    me.attributes.new('cape', 'INT', 'POINT'); bm = bmesh.new(); bm.from_mesh(me); L = bm.verts.layers.int['cape']; uvs = bm.loops.layers.uv.active; before = {e for e in bm.edges if len(e.link_faces) == 1}; blue = {}
    for f in bm.faces:
        q = [l[uvs].uv for l in f.loops]; w = np.random.default_rng(f.index).dirichlet(np.ones(len(q)), 24); u = (w @ np.array(q) * size).astype(int) % size; c = px[u[:, 1], u[:, 0], :3]
        blue[f] = float((c[:, 2] > c[:, :2].max(1) * 1.15).mean()) if f.calc_center_median().x > .03 else 0.
    cape = {f for f in blue if blue[f] > .5}
    for _ in range(4):                                           # the dark holes in the cloth belong to it, a blue stain on the coat does not
        share = {f: (lambda t: sum(l for l, k in t if k) / max(sum(l for l, _ in t), 1e-9))([(e.calc_length(), g in cape) for e in f.edges for g in e.link_faces if g != f]) for f in bm.faces}
        cape = {f for f in bm.faces if share[f] > (.34 if f in cape else .66)}
    for f in bm.faces:                                           # blue that ran onto the coat where the cloth touched it becomes the grey of the coat
        if f in cape or not blue[f]: continue
        q = np.array([l[uvs].uv for l in f.loops]) * size
        for t in ((0, i, i + 1) for i in range(1, len(q) - 1)):
            m = np.vstack([q[list(t)].T, [1, 1, 1]]); x0, y0 = np.maximum(q.min(0).astype(int) - 1, 0); x1, y1 = np.minimum(q.max(0).astype(int) + 2, size)
            if abs(np.linalg.det(m)) < 1e-6: continue
            gx, gy = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); on = (np.einsum('ij,jkl->ikl', np.linalg.inv(m), np.stack([gx, gy, np.ones(gx.shape)])) > -.05).all(0); c = px[y0:y1, x0:x1, :3]
            on &= c[..., 2] > c[..., :2].max(-1) * 1.10; grey = c[on].mean(-1, keepdims=True) * .6; c[on] = grey * np.array([1.08, 1., .9])
    img.pixels.foreach_set(px.ravel()); img.update(); img.pack()
    flat = lambda f: abs(sum(a[uvs].uv.cross(b[uvs].uv) for a, b in zip(f.loops, [*f.loops][1:] + [f.loops[0]]))) / 2
    dense = float(np.median([np.sqrt(flat(f) / f.calc_area()) for f in bm.faces if f.calc_area() > 1e-5])); middle = lambda f: sum((l[uvs].uv for l in f.loops), Vector((0, 0))) / len(f.loops)
    spot = [middle(max((f for f in bm.faces if (f in cape) == k and f.calc_center_median().z < .8 and f.calc_center_median().y > .05), key=flat)) for k in (False, True)]      # colour of the faces that close the holes
    border = [e for e in bm.edges if len({f in cape for f in e.link_faces}) == 2]; bmesh.ops.split_edges(bm, edges=border)
    for f in cape:
        for v in f.verts: v[L] = 1
    new = []; left = {}
    for e in bm.edges:
        if len(e.link_faces) == 1 and e not in before:
            for p, q in (e.verts, reversed(e.verts)): left.setdefault(p, []).append(q)
    while any(left.values()):                                    # walk the open border; each time it meets itself a closed ring falls off
        path = [next(v for v in left if left[v])]
        while left[path[-1]]:
            v = path[-1]; w = left[v].pop(); left[w].remove(v)
            if w not in path: path.append(w); continue
            i = path.index(w); ring = path[i:]; path = path[:i + 1]
            for t in tessellate_polygon([[v.co for v in ring]]) if len(ring) > 2 else ():
                if ring[0][L] == 0 and sum(ring[j].co.z for j in t) > 3.03: continue      # on the shoulder it would come through the cape, which never lifts there
                if len(set(t)) == 3 and not bm.faces.get([ring[j] for j in t]): new.append(bm.faces.new([ring[j] for j in t]))
    outward(new); bm.normal_update()
    for i, f in enumerate(new):                                  # small flat pieces of one colour, each a UV island of its own
        c = f.calc_center_median(); x = (f.verts[1].co - f.verts[0].co).normalized(); y = f.normal.cross(x)
        for l in f.loops: l[uvs].uv = spot[f.verts[0][L]] + Vector(((l.vert.co - c).dot(x), (l.vert.co - c).dot(y))) * .05 * dense + Vector((i % 7, i // 7)) * 1e-5
    print('cape', len(cape), 'faces; split', len(border), 'edges, closed with', len(new), '; still open', sum(len(e.link_faces) == 1 and e not in before for e in bm.edges), 'mixed', sum(len({v[L] for v in f.verts}) > 1 for f in bm.faces)); bm.to_mesh(me); bm.free(); me.update()


def plain_collar():
    """The collar came with a small woven pattern, which the style of the race forbids: plain dark leather, and no relief."""
    me = body.data; bm = bmesh.new(); bm.from_mesh(me); uvs = bm.loops.layers.uv.active; bs = next(n for n in me.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    img = bs.inputs['Base Color'].links[0].from_node.image; nm = bs.inputs['Normal'].links[0].from_node.inputs['Color'].links[0].from_node.image
    a, q = _pixels(img), _pixels(nm); size = a.shape[0]; on = np.zeros((size, size), bool); assert q.shape == a.shape
    for f in bm.faces:
        c = f.calc_center_median()
        if not (1.185 < c.z < 1.285 and abs(c.x) < .100 and -.12 < c.y < .13): continue
        p = np.array([l[uvs].uv for l in f.loops]) * size; m = np.vstack([p[:3].T, [1, 1, 1]])
        if abs(np.linalg.det(m)) < 1e-6: continue
        x0, y0 = np.maximum(p.min(0).astype(int) - 1, 0); x1, y1 = np.minimum(p.max(0).astype(int) + 2, size); gx, gy = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
        on[y0:y1, x0:x1] |= (np.einsum('ij,jkl->ikl', np.linalg.inv(m), np.stack([gx, gy, np.ones(gx.shape)])) > -.03).all(0)
    warm = (a[..., 0] > a[..., 2] * 1.55) & (a[..., 0] > .16); blue = a[..., 2] > a[..., :2].max(-1) * 1.15; on &= ~warm & ~blue
    a[on, :3] = np.array([.105, .090, .078]) + (a[on, :3].mean(-1, keepdims=True) - .2) * .06; q[on, :3] = (.5, .5, 1)
    for im, v in ((img, a), (nm, q)): im.pixels.foreach_set(v.ravel()); im.update(); im.pack()
    bm.free(); print('collar', int(on.sum()), 'texels')


free_hair()
free_cape()
plain_collar()

# --- hands, measured on the left one: palm to x 0.72, fingers to 0.819, the thumb beside them ----------------------------------
thumb = lambda c: c.y < (-.030 if c.x < .690 else -.020) and c.x < .760
HAND = dict(is_thumb=thumb, wrist=.640, knuckle=.695, mid=.044, r=R, slant=8, most=200, thumb=(62, 18), thumb_root=(.668, -.030), start=(.648, .685), cuts=(.004, .038, .074))
GRIP = {s: ju.bend_hand(body, s, **HAND) for s in 'rl'}


def slim(o, lo, hi, r0):
    """Bring what is only haft from radius r0 to R."""
    for v in o.data.vertices:
        c = v.co
        if lo <= c.z <= hi and np.hypot(c.x, c.y) < r0 * 1.25: c.x *= R / r0; c.y *= R / r0


def place(side, name, o, front):
    """Matrix from the piece, upright on 0, into the hand. front: its own direction that looks away from the knuckles."""
    g = GRIP[side]; along, away = Vector(g['along']), Vector(g['away']); f = Vector(front)
    own = Matrix((f, Vector((0, 0, 1)).cross(f), (0, 0, 1))).transposed(); goal = Matrix((away, along.cross(away), along)).transposed(); z = ju.points(o)[:, 2]
    GRIP[name] = {'front': list(along), 'edge': list(away), 'at': g['at'], 'head': float(z.max() - HOLD[name]), 'butt': float(z.min() - HOLD[name])}
    return Matrix.Translation(g['at']) @ (goal @ own.inverted()).to_4x4()


slim(axe, .05, .56, .0335); slim(standard, .1799, 2.20, .0290)
m = place('r', 'axe', axe, (1, 0, 0)); axe.data.transform(Matrix.Translation((0, 0, -HOLD['axe']))); axe.data.name = 'WarAxe'; axe.matrix_world = m
m = place('l', 'standard', standard, (0, -1, 0)); standard.data.transform(m @ Matrix.Translation((0, 0, -HOLD['standard'])))
o = ju.join([body, standard], 'AxeWoman'); json.dump(GRIP, open(os.path.join(out, 'grip.json'), 'w'), indent=1)
print('SHAPE', ju.count(o), '+', ju.count(axe), 'triangles')
if '--shape' in more: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'axe-woman-shape.blend')); sys.exit()
axe.hide_render = True
ju.one_texture(o, 'axewoman', 2048, 1024, lambda c, part: 1.6 if part == 0 and c.z > 1.27 and abs(c.x) < .12 and c.y < 0 else False)
axe.hide_render = False; axe.data.materials[0].name = 'M_WarAxe'; axe.data.uv_layers[0].name = 'UVMap'
for n in axe.data.materials[0].node_tree.nodes:
    if n.type == 'NORMAL_MAP': n.uv_map = 'UVMap'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'axe-woman-joined.blend'), compress=True)
c = ju.points(o); print('SAVED', ju.count(o), 'triangles', len(o.data.vertices), 'vertices', c.min(0).round(3), c.max(0).round(3))
