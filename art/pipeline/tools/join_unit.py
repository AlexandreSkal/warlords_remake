"""Shared parts of art step 7: close a hand round a bar, drop hidden faces, one texture for one mesh (T212, method of T207).

    import join_unit; body metres, facing -Y, T-pose, palms down, +X is the unit's left.
"""
import collections, heapq, math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../models/dwarves/dwarf-infantry/light'))
from bake import _pixels, _fill

rot = lambda deg, axis: Matrix.Rotation(math.radians(deg), 4, axis)
count = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
points = lambda o: np.array([v.co for v in o.data.vertices])


def weld(o):
    """glTF splits vertices at every seam: merge them again and keep the sharp edges. Its UV set becomes 'src'."""
    o.data.uv_layers[0].name = 'src'
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.remove_doubles(threshold=1e-5, use_sharp_edge_from_normals=True); bpy.ops.object.mode_set(mode='OBJECT')


def bend_hand(body, side, is_thumb, wrist, knuckle, mid, r, slant, most, thumb, thumb_root, cuts, start, finger=None):
    """Fold the fingers round a bar under the palm; returns the line of the bar.

    is_thumb(point) for the left hand (mirrored for the right); wrist: x where the hand begins to move;
    knuckle, mid: place of the bar, x and y; slant: degrees the bar runs from thumb side to finger side;
    most: largest turn of the finger tips; thumb: (fold, swing) in degrees about thumb_root (x, y);
    cuts: extra edges across the fingers; start: x range where the thumb starts to turn;
    finger: (height of the underside, half the thickness) of the fingers, when the palm is much thicker and they would close beside the bar.
    """
    s = 1 if side == 'l' else -1; a = math.radians(slant)
    bar = Vector((s * math.sin(a), -math.cos(a), 0)); away = Vector((s * math.cos(a), math.sin(a), 0)); at = Vector((s * knuckle, mid, 0))
    thumbs = lambda c: is_thumb(Vector((c.x * s, c.y, c.z)))
    me = body.data; bm = bmesh.new(); bm.from_mesh(me)
    tips = [v.co.z for v in bm.verts if v.co.x * s > knuckle + .02 and not thumbs(v.co)]
    palm, half = min(tips), (np.percentile(tips, 95) - min(tips)) / 2
    if finger: palm, half = finger
    for k in cuts:
        near = [f for f in bm.faces if all(v.co.x * s > wrist for v in f.verts) and not all(thumbs(v.co) for v in f.verts)]
        bmesh.ops.bisect_plane(bm, geom=list({g for f in near for g in [f, *f.edges, *f.verts]}), plane_co=at + away * k, plane_no=away, dist=.004)
    centre = at + Vector((0, 0, palm - r)); root = Vector((s * thumb_root[0], thumb_root[1], palm + half))
    for v in bm.verts:
        c = v.co
        if c.x * s < wrist: continue
        if thumbs(c):
            t = min(max((c.x * s - start[0]) / (start[1] - start[0]), 0), 1); q = c - root
            v.co = root + rot(s * thumb[0] * t, 'Y').to_3x3() @ (rot(-s * thumb[1] * t, 'Z').to_3x3() @ q); continue
        along = (c - at).dot(away)
        if along <= 0: continue
        h = min(max(c.z - palm - half + along * .06, -half), half); w = min(along / (r + half), math.radians(most))
        side_ = (c - at).dot(bar) * (1 - .05 * w); reach = r + half + h
        v.co = centre + bar * side_ + away * (reach * math.sin(w)) + Vector((0, 0, reach * math.cos(w)))
    bm.to_mesh(me); bm.free(); me.update(); print('hand', side, 'palm', round(palm, 3), 'half', round(float(half), 3))
    return {'at': list(centre), 'along': list(bar), 'away': list(away), 'radius': r}


def drop_hidden(objects, region, rays=400, lowest=-1):
    """Delete the faces inside `region` (test on the face centre) from which no ray gets out between the objects.

    lowest: smallest z of a ray; -.3 leaves out the views from below that no game camera has."""
    bms = []
    for o in objects: b = bmesh.new(); b.from_mesh(o.data); b.normal_update(); bms.append(b)
    walls = [BVHTree.FromBMesh(b) for b in bms]
    i = np.arange(rays) + .5; z = 1 - 2 * i / rays; w = i * math.pi * (1 + 5 ** .5); r = np.sqrt(1 - z * z); dirs = [Vector(t) for t in zip(r * np.cos(w), r * np.sin(w), z) if t[2] >= lowest]
    def seen(f):
        c = f.calc_center_median()
        for q in [c] + [c.lerp(v.co, .9) for v in f.verts]:
            q = q + f.normal * .0015
            if any(d.dot(f.normal) > .05 and not any(t.ray_cast(q, d)[0] for t in walls) for d in dirs): return True
        return False
    gone = [[f for f in b.faces if region(f.calc_center_median()) and not seen(f)] for b in bms]
    for o, b, g in zip(objects, bms, gone):
        print('hidden', o.name, sum(len(f.verts) - 2 for f in g)); bmesh.ops.delete(b, geom=g, context='FACES'); b.to_mesh(o.data); b.free(); o.data.update()


def join(objects, name):
    """One mesh; the vertex attribute `part` keeps the index of the piece."""
    for i, o in enumerate(objects):
        part = o.data.attributes.new('part', 'INT', 'POINT')
        for d in part.data: d.value = i
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects: o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]; bpy.ops.object.join(); o = objects[0]; o.name = o.data.name = name
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()      # the engine must cut the quads as the normal bake did
    print('JOINED', count(o), 'triangles'); return o


def charts(o, bend=.5, least=8):
    """Few large UV pieces in the active layer, instead of the many small ones of a smart project: every seam is a vertex more in the game.

    Faces join the neighbouring piece while they look within `bend` (cosine) of its mean direction; pieces under `least` faces go to a neighbour.
    """
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); bm.faces.ensure_lookup_table(); own = [-1] * len(bm.faces); mean = []

    def grow(faces, bend):
        free = {f.index for f in faces}
        for seed in sorted(faces, key=lambda f: -f.calc_area()):
            if seed.index not in free: continue
            c = len(mean); mean.append(Vector()); heap = [(0, seed.index)]
            while heap:
                _, i = heapq.heappop(heap); f = bm.faces[i]
                if i not in free or (mean[c].length and f.normal.dot(mean[c].normalized()) < bend): continue
                free.discard(i); own[i] = c; mean[c] += f.normal * f.calc_area()
                for e in f.edges:
                    for g in e.link_faces:
                        if g.index in free: heapq.heappush(heap, (1 - g.normal.dot(mean[c].normalized()), g.index))

    def unwrap():
        for _ in range(4):
            size = collections.Counter(own)
            for c in [c for c, k in size.items() if k < least]:
                fs = [f for f in bm.faces if own[f.index] == c]; near = collections.Counter()
                for f in fs:
                    for e in f.edges:
                        for g in e.link_faces:
                            if own[g.index] != c and mean[own[g.index]].normalized().dot(f.normal) > .15: near[own[g.index]] += e.calc_length()
                if near:
                    for f in fs: own[f.index] = near.most_common(1)[0][0]
        for e in bm.edges: e.seam = len({own[f.index] for f in e.link_faces}) != 1 or len(e.link_faces) != 2
        bm.to_mesh(o.data); print('UV charts', len(set(own)))
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.001); bpy.ops.object.mode_set(mode='OBJECT')

    grow(list(bm.faces), bend); unwrap()
    for tighter in (.7, .82, .9):                                # a piece that bends round the body can open with some of its faces squeezed to nothing: cut it smaller (T607)
        d, area = density(o), np.array([p.area for p in o.data.polygons]); which = np.array(own); bad = []
        for c in set(own):
            k = which == c; low = d[k] < np.median(d[k]) / 3
            if area[k][low].sum() > max(.02 * area[k].sum(), 2e-4): bad.append(c)
        if not bad: break
        print('squeezed UV charts', len(bad))
        for c in bad: grow([f for f in bm.faces if which[f.index] == c], tighter)
        unwrap()
    bm.free()
    for _ in range(3):                                           # faces that fold onto others get their own place
        bad = folded(o); d, area = density(o), np.array([p.area for p in o.data.polygons]); low = d < np.median(d) / 3
        if area[low].sum() > .008 * area.sum(): bad |= {int(i) for i in np.flatnonzero(low)}      # still squeezed after the cuts above: the same way out (T703)
        print('folded faces', len(bad))
        if not bad: break
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')      # else points and edges stay selected and the whole mesh is cut up
        for p in o.data.polygons: p.select = p.index in bad
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.uv.smart_project(angle_limit=math.radians(30), island_margin=.003)
        bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.003, rotate=False); bpy.ops.object.mode_set(mode='OBJECT')


def density(o):
    """Length in the active UV layer for each metre, one number for each face."""
    uv = o.data.uv_layers.active.data; out = []
    for p in o.data.polygons:
        q = [uv[l].uv for l in p.loop_indices]; a = abs(sum(q[i].cross(q[(i + 1) % len(q)]) for i in range(len(q)))) / 2; out.append(math.sqrt(a / max(p.area, 1e-10)))
    return np.array(out)


def folded(o, n=1024):
    """Faces that lie on another one in the active UV layer, the smaller of each two (T297)."""
    owner = np.full((n, n), -1, np.int32); uv = o.data.uv_layers.active.data; o.data.calc_loop_triangles(); found = set(); size = [p.area for p in o.data.polygons]
    for t in o.data.loop_triangles:
        q = np.array([uv[l].uv for l in t.loops]) * n; m = np.vstack([q.T, [1, 1, 1]])
        if abs(np.linalg.det(m)) < 1e-6: continue
        x0, y0 = np.maximum(np.floor(q.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 1, n)
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        inside = (np.einsum('ij,jkl->ikl', np.linalg.inv(m), np.stack([gx, gy, np.ones(gx.shape)])) > .02).all(0); part = owner[y0:y1, x0:x1]
        for other in np.unique(part[inside]):
            if other >= 0 and other != t.polygon_index: found.add(int(min(other, t.polygon_index, key=lambda k: size[k])))
        part[inside] = t.polygon_index
    return found


def islands(bm, lay):
    """The faces of each piece of a UV layer."""
    todo = set(bm.faces); out = []
    while todo:
        st = [todo.pop()]; isl = list(st)
        while st:
            for l in st.pop().loops:
                for k in [x for x in l.edge.link_loops if x != l]:
                    if k.face in todo and (l[lay].uv - k.link_loop_next[lay].uv).length < 1e-5 and (l.link_loop_next[lay].uv - k[lay].uv).length < 1e-5:
                        todo.remove(k.face); st.append(k.face); isl.append(k.face)
        out.append(isl)
    return out


def even(o):
    """Each UV piece as large as its surface. A piece that the unwrapping squeezed to a thread would become many times as long as it is, and leave no room for the others: it is laid flat as it is seen from its front (T727)."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); lay = bm.loops.layers.uv.active; flat = 0
    def scale(isl):
        there = sum(abs(sum(a[lay].uv.cross(b[lay].uv) for a, b in zip(f.loops, [*f.loops[1:], f.loops[0]]))) / 2 for f in isl)
        for l in [l for f in isl for l in f.loops] if there > 1e-12 else (): l[lay].uv *= math.sqrt(sum(f.calc_area() for f in isl) / there)
        return max((l[lay].uv - l.link_loop_next[lay].uv).length / max(l.edge.calc_length(), 1e-4) for f in isl for l in f.loops) if there > 1e-12 else math.inf
    for isl in islands(bm, lay):
        if scale(isl) < 3 or max(l.edge.calc_length() for f in isl for l in f.loops) < .1: continue
        n = sum((f.normal * f.calc_area() for f in isl), Vector())
        for group in [isl] if all(f.normal.dot(n.normalized()) > .5 for f in isl) else [[f] for f in isl]:
            n = sum((f.normal * f.calc_area() for f in group), Vector()).normalized(); a = n.orthogonal().normalized(); b = n.cross(a); flat += 1
            for l in [l for f in group for l in f.loops]: l[lay].uv = (l.vert.co.dot(a) + 3 * flat, l.vert.co.dot(b))
            scale(group)
    bm.to_mesh(o.data); bm.free(); print('UV pieces laid flat', flat)


def one_texture(o, name, size, small, face, gain=1.5, layout=None):
    """One UV layout with the same density everywhere, more where face(centre, part) is true (`gain` times, or as many times as the number it gives), and the texture sets baked into it. layout: makes new UV pieces, as charts()."""
    me = o.data; me.uv_layers.new(name='UVMap'); me.uv_layers.active_index = 1; me.uv_layers['UVMap'].active_render = True
    def uv_edit(step):
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); step(); bpy.ops.object.mode_set(mode='OBJECT')
    if layout: layout(o)
    even(o)
    bm = bmesh.new(); bm.from_mesh(me); lay = bm.loops.layers.uv['UVMap']; part = bm.verts.layers.int['part']; isles = islands(bm, lay)
    for isl in isles:
        k = face(sum((f.calc_center_median() for f in isl), Vector()) / len(isl), isl[0].verts[0][part])
        if k:
            for f in isl:
                for l in f.loops: l[lay].uv *= gain if isinstance(k, (bool, np.bool_)) else k
    bm.to_mesh(me); bm.free(); print('UV islands', len(isles))
    uv_edit(lambda: bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0025, shape_method='CONCAVE'))
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 4
    b = sc.render.bake; b.use_selected_to_active = False; b.margin = 8; b.use_clear = True; b.target = 'IMAGE_TEXTURES'; imgs = {}
    for k in ('color', 'normal', 'orm'):
        im = bpy.data.images.new(name + '_' + k, size, size, alpha=True); im.generated_color = (0, 0, 0, 0)
        im.colorspace_settings.name = 'sRGB' if k == 'color' else 'Non-Color'; imgs[k] = im
    sets = []; came = lambda s: s.links[0].from_node
    for m in me.materials:
        nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); mo = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'src'
        for n in [n for n in nt.nodes if n.type == 'TEX_IMAGE']: nt.links.new(u.outputs[0], n.inputs[0])
        for n in nt.nodes:
            if n.type == 'NORMAL_MAP': n.uv_map = 'src'
        rough = came(bs.inputs['Roughness']); rough = rough if rough.type == 'TEX_IMAGE' else came(rough.inputs[0])
        sets.append((nt, bs, mo, nt.nodes.new('ShaderNodeTexImage'), nt.nodes.new('ShaderNodeEmission'), {'color': came(bs.inputs['Base Color']).outputs[0], 'orm': rough.outputs[0]}))
    for k in imgs:
        for nt, bs, mo, t, e, s in sets:
            t.image = imgs[k]; nt.nodes.active = t
            if k == 'normal': nt.links.new(bs.outputs[0], mo.inputs[0])
            else: nt.links.new(s[k], e.inputs[0]); nt.links.new(e.outputs[0], mo.inputs[0])
        bpy.ops.object.bake(type='NORMAL' if k == 'normal' else 'EMIT'); a = _pixels(imgs[k]); hit = a[..., 3] > .5
        if k == 'color': print('texture used', round(float(hit.mean()), 2)); assert hit.mean() > .5, 'most of the texture is empty: one piece is too long for the others'
        if k == 'normal': a[~hit] = (.5, .5, 1, 1); a[..., 3] = 1; imgs[k].pixels.foreach_set(a.ravel()); imgs[k].update()
        else: _fill(imgs[k], hit)
        if k == 'orm': a = _pixels(imgs[k]); a[..., 0] = 1; imgs[k].pixels.foreach_set(a.ravel()); imgs[k].update()
        if k != 'color': imgs[k].scale(small, small)
        imgs[k].pack()
    mat = bpy.data.materials.new('M_' + o.name); mat.use_nodes = True; nt = mat.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); T = {}
    for k in imgs: T[k] = nt.nodes.new('ShaderNodeTexImage'); T[k].image = imgs[k]
    sep = nt.nodes.new('ShaderNodeSeparateColor'); nm = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(T['color'].outputs[0], bs.inputs['Base Color']); nt.links.new(T['orm'].outputs[0], sep.inputs[0])
    nt.links.new(sep.outputs[1], bs.inputs['Roughness']); nt.links.new(sep.outputs[2], bs.inputs['Metallic'])
    nt.links.new(T['normal'].outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], bs.inputs['Normal'])
    me.materials.clear(); me.materials.append(mat)
    for q in me.polygons: q.material_index = 0
    me.uv_layers.remove(me.uv_layers['src']); bpy.ops.outliner.orphans_purge(do_recursive=True)
