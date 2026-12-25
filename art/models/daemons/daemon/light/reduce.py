"""Shared by make_light_body.py and make_light_wing.py of the Daemon: reduce a high detail model and clean its pictures (T302)."""
import os, sys
import bpy, bmesh
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../dwarves/dwarf-infantry/light'))
from bake import _pixels

HIDE = (160, 58, 43)                                                       # red of the bare skin in model/body v001; the wings follow it
ROOT = os.path.dirname(os.path.abspath(__file__))
while not os.path.exists(os.path.join(ROOT, 'content/art/unit-standard.json')): ROOT = os.path.dirname(ROOT)


def close(high, name, voxel):
    """Copy of the high model as one closed skin; hidden shells and loose bits are dropped."""
    low = high.copy(); low.data = high.data.copy(); low.name = low.data.name = name; bpy.context.scene.collection.objects.link(low)
    low.data.materials.clear()
    while low.data.uv_layers: low.data.uv_layers.remove(low.data.uv_layers[0])
    bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active = low
    low.data.remesh_voxel_size = voxel; low.data.remesh_voxel_adaptivity = 0; bpy.ops.object.voxel_remesh()
    bm = bmesh.new(); bm.from_mesh(low.data); left, best = set(bm.verts), []
    while left:
        todo = [left.pop()]; part = list(todo)
        while todo:
            for e in todo.pop().link_edges:
                for v in e.verts:
                    if v in left: left.remove(v); todo.append(v); part.append(v)
        if len(part) > len(best): best = part
    keep = set(best); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in keep], context='VERTS'); bm.to_mesh(low.data); bm.free(); return low


def points(low):
    p = np.empty(len(low.data.vertices) * 3); low.data.vertices.foreach_get('co', p); return p.reshape(-1, 3)


def put(low, p): low.data.vertices.foreach_set('co', p.ravel()); low.data.update()


def smooth(low, pick, times):
    bm = bmesh.new(); bm.from_mesh(low.data); bm.verts.ensure_lookup_table(); some = [bm.verts[i] for i in np.flatnonzero(pick)]
    for _ in range(times): bmesh.ops.smooth_vert(bm, verts=some, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(low.data); bm.free()


class Stretch:
    """Smoothly enlarge part of a model along one axis and across it, and undo it: larger parts keep more triangles."""
    def __init__(self, axis, steps, centre):
        self.axis, self.centre = axis, np.array(centre); self.at = np.linspace(-1, 1, 4001)
        self.k = np.interp(self.at, *zip(*steps)); way = np.cumsum(self.k) * (self.at[1] - self.at[0]); self.to = way - np.interp(0, self.at, way)
    def go(self, p, back=False):
        t = p[:, self.axis]; old = np.interp(t, self.to, self.at) if back else t; k = np.interp(old, self.at, self.k)
        q = self.centre + (p - self.centre) * (1 / k if back else k)[:, None]; q[:, self.axis] = old if back else np.interp(t, self.at, self.to); return q


def decimate(low, target, warps=()):
    for q in warps: put(low, q.go(points(low)))
    m = low.modifiers.new('d', 'DECIMATE'); m.ratio = target / sum(len(q.vertices) - 2 for q in low.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
    for q in warps[::-1]: put(low, q.go(points(low), True))
    bm = bmesh.new(); bm.from_mesh(low.data); bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces)
    print('triangles', len(bm.faces), 'open edges', sum(len(e.link_faces) == 1 for e in bm.edges), 'edges of more than two faces', sum(len(e.link_faces) > 2 for e in bm.edges))
    bmesh.ops.join_triangles(bm, faces=bm.faces, angle_face_threshold=.35, angle_shape_threshold=.6); bm.to_mesh(low.data); bm.free()


def folded(low, n=1024):
    """Faces that lie on another one in the picture, the smaller of each two (T297)."""
    owner = np.full((n, n), -1, np.int32); uv = low.data.uv_layers.active.data; low.data.calc_loop_triangles(); found = set(); size = [p.area for p in low.data.polygons]
    for t in low.data.loop_triangles:
        q = np.array([uv[l].uv for l in t.loops]) * n; m = np.vstack([q.T, [1, 1, 1]])
        if abs(np.linalg.det(m)) < 1e-6: continue
        x0, y0 = np.maximum(np.floor(q.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 1, n)
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        inside = (np.einsum('ij,jkl->ikl', np.linalg.inv(m), np.stack([gx, gy, np.ones(gx.shape)])) > .02).all(0); part = owner[y0:y1, x0:x1]
        for other in np.unique(part[inside]):
            if other >= 0 and other != t.polygon_index: found.add(int(min(other, t.polygon_index, key=lambda k: size[k])))
        part[inside] = t.polygon_index
    return found


def unfold(low):
    """Give folded faces their own place in the picture."""
    for _ in range(4):
        bad = folded(low); print('folded faces', len(bad))
        if not bad: break
        for p in low.data.polygons: p.select = p.index in bad
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.uv.smart_project(angle_limit=np.radians(30), island_margin=.003)
        bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.003, rotate=False)
        bpy.ops.object.mode_set(mode='OBJECT')


def image(end): return next(i for i in bpy.data.images if i.name.endswith(end))
def store(img, a): img.pixels.foreach_set(a.ravel()); img.update(); img.pack()


BLUE = lambda q: np.clip((q[..., 2] / np.maximum(q[..., 0], .02) - 1.08) / .15, 0, 1)
RED = lambda q: np.clip((q[..., 0] / np.maximum(q[..., 1], .02) - 1.5) / .2, 0, 1)


def pull(view, parts):
    """Bring the colours Tripo changed back to the median of the approved view, or to a given colour."""
    img = image('_color'); a = _pixels(img); pic = bpy.data.images.load(os.path.join(ROOT, 'content/art/daemons/aade/views', view)); f = _pixels(pic)[..., :3].reshape(-1, 3); f = f[f.min(1) < .8]
    for name, (part, goal) in parts.items():
        c = a[..., :3].copy(); flat = c.reshape(-1, 3); want, have = (np.median(q[part(q) > .9], 0) for q in (f, flat)); want = want if goal is None else np.array(goal) / 255; print(name, (have * 255).round(), 'to', (want * 255).round())
        a[..., :3] = np.clip(c * (1 + (want / have - 1) * part(c)[..., None]), 0, 1)
    store(img, a); bpy.data.images.remove(pic)


def matte(rough):
    """No metal at all and nothing shinier than this: Tripo leaves white glints on bone."""
    img = image('_orm'); a = _pixels(img); a[..., 1] = np.maximum(a[..., 1], rough); a[..., 2] = 0; store(img, a)


def calm():
    """Where two parts nearly touch the ray met the wrong one and the relief points away: limit its slope."""
    img = image('_normal'); q = _pixels(img); v = q[..., :3] * 2 - 1
    v[v[..., 2] < .1] = (0, 0, 1); slope = np.hypot(v[..., 0], v[..., 1]) / v[..., 2]; v[..., :2] *= np.minimum(1, 1.2 / np.maximum(slope, 1e-6))[..., None]
    q[..., :3] = v / np.linalg.norm(v, axis=-1, keepdims=True) * .5 + .5; store(img, q)
