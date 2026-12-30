"""The mouth of the stone lizard: Tripo left holes through the snout and melted the teeth into the lip (T670, found by the reviewer).

agents/with-ram.py 3 -- blender -b --factory-startup --python-exit-code 1 -P mouth.py -- <body-high.glb|body-light.glb of v001> <out.glb> high|light
All between the lips is cut out and a dark hollow is built from the cut to the inside, so the lips are real edges. The teeth stand in the hollow with their
roots behind the lip, as in views/body. The pupils become upright slits. New faces take their paint from places of the pictures that no face uses.
Frame of T655: longest side 1, front +X, up +Z. In the light model the third horn gets its point back, and the belly pays for the new triangles.
"""
import sys
import bpy, bmesh
import numpy as np
from mathutils import Vector
src, out, kind = sys.argv[sys.argv.index('--') + 1:]; LIGHT = kind == 'light'; LIMIT = 5990
BACK, FRONT = .372, .60          # the corner of the mouth, and past the snout
# the opening: under both UP, over both LOW lines; each a line (x0, z0, x1, z1). WAVE bends the lips a little, one wave for each plate of stone
UP = ((.372, -.0275, .392, -.0243), (.392, -.0243, .494, -.0320)); LOW = ((.372, -.0275, .432, -.0362), (.432, -.0362, .494, -.0405))
line = lambda l, x: l[1] + (x - l[0]) * (l[3] - l[1]) / (l[2] - l[0]); up = lambda x: np.minimum(line(UP[0], x), line(UP[1], x)); low = lambda x: np.maximum(line(LOW[0], x), line(LOW[1], x))
wave = lambda x: .0009 * np.sin((x - BACK) * 2 * np.pi / .027) + .0004 * np.sin((x - BACK) * 2 * np.pi / .0163 + 1)
DARK, PALE = (.13, .085, .075), (.80, .72, .58)

bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); bpy.context.view_layer.update(); o = next(x for x in bpy.data.objects if x.type == 'MESH')
o.data.transform(o.matrix_world); o.parent = None; o.matrix_world.identity()
for x in list(bpy.data.objects):
    if x != o: bpy.data.objects.remove(x)
me = o.data; n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)

# --- two free squares in the pictures, one dark, one pale
uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); S = 256; used = np.zeros((S, S), bool); me.calc_loop_triangles(); T = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('loops', T); q = uv[T].reshape(-1, 3, 2) * S
for q3 in q if LIGHT else ():
    x0, y0 = np.clip(np.floor(q3.min(0)).astype(int), 0, S - 1); x1, y1 = np.clip(np.ceil(q3.max(0)).astype(int), 0, S - 1); used[y0:y1 + 1, x0:x1 + 1] = True
if not LIGHT: i = np.clip(q.reshape(-1, 2).astype(int), 0, S - 1); used[i[:, 1], i[:, 0]] = True
SIDE = 5; free = [(x, y) for y in range(1, S - SIDE - 1) for x in range(1, S - SIDE - 1) if not used[y - 1:y + SIDE + 1, x - 1:x + SIDE + 1].any()]; a = free[0]; b = next(p for p in free if max(abs(p[0] - a[0]), abs(p[1] - a[1])) > SIDE + 1); print('free squares', len(free), a, b)
SPOT = {k: Vector(((p[0] + SIDE / 2) / S, (p[1] + SIDE / 2) / S)) for k, p in (('dark', a), ('pale', b))}
nt = me.materials[0].node_tree; bs = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED')
def picture(socket):
    x = socket.links[0].from_node
    while x.type != 'TEX_IMAGE': x = next(i for i in x.inputs if i.links).links[0].from_node
    return x.image
def pixels(im): w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); return px.reshape(h, w, 4)
def keep(im, px): im.pixels.foreach_set(px.ravel()); im.update(); im.pack()
for socket, paint in (('Base Color', (DARK, PALE)), ('Normal', ((.5, .5, 1),) * 2), ('Roughness', ((1, .8, 0), (1, .45, 0)))):
    im = picture(bs.inputs[socket]); w, h = im.size; px = pixels(im)
    for p, c in zip((a, b), paint): px[p[1] * h // S:(p[1] + SIDE) * h // S, p[0] * w // S:(p[0] + SIDE) * w // S, :3] = c
    keep(im, px)

# --- the eyes: every texel by its place; the round pupil turns red and a slit stands in the middle
im = picture(bs.inputs['Base Color']); w, h = im.size; px = pixels(im); V = np.empty(len(T), int); me.loop_triangles.foreach_get('vertices', V); P = co[V].reshape(-1, 3, 3); mid = P.mean(1)
for s in (1, -1):
    where, texel = [], []
    for t in np.flatnonzero((abs(mid[:, 0] - .380) < .022) & (abs(mid[:, 2] - .016) < .022) & (mid[:, 1] * s > .01)):
        g = uv[T[t * 3:t * 3 + 3]] * (w, h) - .5; e1, e2 = g[1] - g[0], g[2] - g[0]; area = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(area) < 1e-9: continue
        x0, y0 = np.maximum(np.floor(g.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(g.max(0)).astype(int) + 2, (w, h)); X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); dx, dy = X - g[0, 0], Y - g[0, 1]
        u = (dx * e2[1] - dy * e2[0]) / area; v = (dy * e1[0] - dx * e1[1]) / area; edge = 1.5 / max(abs(area) ** .5, 1); ok = (u > -edge) & (v > -edge) & (u + v < 1 + edge)
        where.append(P[t, 0] + u[ok][:, None] * (P[t, 1] - P[t, 0]) + v[ok][:, None] * (P[t, 2] - P[t, 0])); texel.append(np.stack([Y[ok], X[ok]], 1))
    where, texel = np.concatenate(where), np.concatenate(texel); c = px[texel[:, 0], texel[:, 1], :3]; red = (c[:, 0] > .55) & (c[:, 1] < .35) & (c[:, 2] < .25); lo, hi = np.percentile(where[red][:, [0, 2]], (3, 97), axis=0); m = (lo + hi) / 2; r = (hi - lo) / 2
    print('eye', s, red.sum(), 'at', m.round(4), 'half', r.round(4)); d = (where[:, [0, 2]] - m) / r; hue = np.median(c[red], axis=0); far = np.hypot(*d.T); soft = lambda v, e: np.clip(v / e + .5, 0, 1)
    k = soft(.62 - far, .15); c = c + (hue - c) * k[:, None]; k = soft(1 - np.hypot(d[:, 0] / .17, d[:, 1] / .74), .35); c = c + (np.array((.05, .02, .02)) - c) * k[:, None]; px[texel[:, 0], texel[:, 1], :3] = c
keep(im, px)

# --- the cut
bm = bmesh.new(); bm.from_mesh(me); L = bm.loops.layers.uv.active; bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); before = sum(len(f.verts) - 2 for f in bm.faces); old = {e for e in bm.edges if e.is_boundary}
for v in bm.verts: v.co.z -= wave(v.co.x)
for l in (*UP, *LOW):
    reach = [f for f in bm.faces if max(v.co.x for v in f.verts) > BACK and max(v.co.z - low(v.co.x) for v in f.verts) > 0 and min(v.co.z - up(v.co.x) for v in f.verts) < 0]
    bmesh.ops.bisect_plane(bm, geom=list({x for f in reach for x in (*f.verts, *f.edges, f)}), dist=1e-6, plane_co=(l[0], 0, l[1]), plane_no=Vector((-(l[3] - l[1]), 0, l[2] - l[0])).normalized())
inside = [f for f in bm.faces if (m := f.calc_center_median()).x > BACK and low(m.x) < m.z < up(m.x)]; bmesh.ops.delete(bm, geom=inside, context='FACES')
rim = [e for e in bm.edges if e.is_boundary and e not in old and all(v.co.x > BACK - .001 for v in e.verts)]; high = {e: abs(sum(v.co.z - up(v.co.x) for v in e.verts)) < abs(sum(v.co.z - low(v.co.x) for v in e.verts)) for e in rim}
print('cut', len(inside), 'faces out,', len(rim), 'edges of lip')
# the two lips as lines round the snout, by the angle at the corner
turn = lambda p: np.arctan2(p[1], p[0] - BACK + 1e-5); LIP = {}
for top in (True, False):
    pts = np.array([e.verts[0].co.lerp(e.verts[1].co, k)[:] for e in rim if high[e] == top for k in np.linspace(0, 1, 40 if LIGHT else 4)]); ang = turn(pts.T); rad = np.hypot(pts[:, 0] - BACK, pts[:, 1]); bins = np.linspace(-np.pi / 2, np.pi / 2, 181); i = np.digitize(ang, bins); mids = [(ang[i == j].mean(), rad[i == j].max()) for j in np.unique(i)]; mids = np.array(sorted(mids)); near = [mids[max(j - 2, 0):j + 3, 1].min() for j in range(len(mids))]; near = [np.median(near[max(j - 6, 0):j + 7]) if 6 < j < len(near) - 7 else near[j] for j in range(len(near))]; LIP[top] = np.stack([mids[:, 0], near], 1)
radius = lambda top, g: np.interp(g, LIP[top][:, 0], LIP[top][:, 1]); DEEP = .012
def inner(g, shrink=DEEP): r = min(radius(True, g), radius(False, g)); x = r * np.cos(g); r -= shrink * min(1, .12 + x / .03) * (1 - .5 * np.cos(g) ** 4); return BACK + r * np.cos(g), r * np.sin(g)
def face(vs, spot, away):
    f = bm.faces.new(vs); f.normal_update(); f.smooth = spot == 'dark' or not LIGHT
    if f.normal.dot(away) < 0: f.normal_flip()
    for l in f.loops: l[L].uv = SPOT[spot]
# from every edge of the lips a shelf goes inside, to the few points of the back wall; the wall joins the two shelves
wall = {}; TURNS = np.linspace(-np.pi / 2, np.pi / 2, 17 if LIGHT else 121)
def back(i, top):
    if (i, top) not in wall: x, y = inner(TURNS[i]); wall[i, top] = bm.verts.new((x, y, (max if top else min)(up(x), low(x)) if x > BACK + 1e-4 else up(BACK)))
    return wall[i, top]
hidden = lambda v: np.hypot(v.co.x - BACK, v.co.y) < np.hypot(*np.subtract(inner(turn(v.co)), (BACK, 0))) + .001      # edges of the old holes, behind the new wall
for e in rim:
    if all(map(hidden, e.verts)) and max(v.co.x for v in e.verts) > BACK + .01: continue
    p, q = e.verts; i, j = (int(np.argmin(abs(TURNS - turn(v.co)))) for v in (p, q)); away = Vector((0, 0, -1 if high[e] else 1)); face((p, q, back(i, high[e])), 'dark', away)
    for k in range(min(i, j), max(i, j)): face((q, back(k, high[e]), back(k + 1, high[e])), 'dark', away)
for i in range(len(TURNS) - 1):
    m = (TURNS[i] + TURNS[i + 1]) / 2; face((back(i, True), back(i + 1, True), back(i + 1, False), back(i, False)), 'dark', Vector((np.cos(m), np.sin(m), 0)))
# --- the teeth: along the lip by its length; the lower ones are more and longer, the upper ones stand between them
rng = np.random.default_rng(5); g = np.linspace(-1.5, 1.5, 600); r = radius(False, g); step = np.hypot(np.gradient(r), r * np.gradient(g)); long = np.cumsum(step); long /= long[-1]; sides = 3 if LIGHT else 10; count = 0; LOWER = 17; there = []
for top in (False, True):
    for i in range(LOWER - top):
        t = (i + .5 + .5 * top + rng.uniform(-.07, .07)) / LOWER; ang = np.interp(t, long, g); size = rng.uniform(.62, .80) if not top else rng.uniform(.42, .60); wide = rng.uniform(.0017, .0022) * (1.35 if LIGHT else 1)
        r = radius(top, ang); r = min(r, radius(not top, ang) + .001); r -= wide + .0007; x, y = BACK + r * np.cos(ang), r * np.sin(ang); gap = up(x) - low(x)
        if gap < .0042 or (top and abs(ang) < .25): continue
        if any(np.hypot(x - i, y - j) < wide + k + .0012 for i, j, k in there): continue
        there.append((x, y, wide)); z = up(x) if top else low(x); sign = -1 if top else 1; root = Vector((x, y, z - sign * .0007)); lean = Vector((np.cos(ang), np.sin(ang), 0)); side = Vector((-lean.y, lean.x, 0)); tip = Vector((x, y, z + sign * size * gap)) + side * rng.uniform(-.0006, .0006) + lean * .0004; wide *= min(1, gap / .006); count += 1
        ring = lambda c, w: [bm.verts.new(c + lean * w * .8 * np.cos(k) + side * w * np.sin(k)) for k in np.arange(sides) / sides * 2 * np.pi + (np.pi / 3 if LIGHT else 0)]
        rows = [ring(root, wide)] + ([] if LIGHT else [ring(root.lerp(tip, .55), wide * .78), ring(root.lerp(tip, .88), wide * .42)]); end = bm.verts.new(tip)
        for p, q in zip(rows, rows[1:] + [None]):
            for j in range(sides):
                k = (j + 1) % sides; m = (p[j].co + p[k].co) / 2 - root; m.z = 0; face((p[j], p[k], q[k], q[j]) if q else (p[j], p[k], end), 'pale', m)
for v in bm.verts: v.co.z += wave(v.co.x)
if LIGHT:
    horn = [v for v in bm.verts if abs(v.co.x - .100) < .022 and abs(v.co.y) < .03 and v.co.z > .10]; top = max(horn, key=lambda v: v.co.z).co.copy(); flat = [v for v in horn if (v.co - top).length < .012]; tip = sum((v.co for v in flat), Vector()) / len(flat); tip.z = top.z + .004
    for v in flat: v.co = tip
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
print('triangles', before, '->', len(bm.faces)); bm.to_mesh(me); bm.free(); me.validate(); me.update()
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
if LIGHT and len(me.polygons) > LIMIT:      # the belly, which no camera sees, gives the triangles back
    under = o.vertex_groups.new(name='under'); total = len(me.polygons)
    for p in me.polygons:
        if p.normal.z < -.5 and -.30 < p.center.x < .24 and abs(p.center.y) < .075: under.add(list(p.vertices), 1, 'REPLACE')
    m = o.modifiers.new('less', 'DECIMATE'); m.vertex_group = 'under'; m.use_collapse_triangulate = True; ratio = LIMIT / total
    for _ in range(30):
        m.ratio = ratio; k = len(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().polygons)
        if k <= LIMIT: break
        ratio -= .003
    print('belly', len([v for v in me.vertices if v.groups]), 'points', total, '->', k); bpy.ops.object.modifier_apply(modifier='less'); o.vertex_groups.clear()
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB'); print('MOUTH', kind, count, 'teeth', len(me.polygons), 'triangles')
