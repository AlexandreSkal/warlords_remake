"""The rigged Giant Bat from the rigged Firebat: slimmer body, own colours, same mesh, weights and bones (T671).

blender -b --factory-startup --python-exit-code 1 -P make_bat.py -- <dwarves/aafb rig/body v002 aafb.blend> <out dir>
Writes giant-bat.blend, giant-bat.glb and SK_GiantBat.fbx. Seconds; no Tripo, no bake of detail: ORM is the Firebat's with dull eyes, normal too without the ridge of its stripes.
"""
import os, sys
import bpy
import numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import shape


def places(o, size):
    """Place and part of every pixel of the picture; pixels without a face take those of the nearest one with it."""
    me = o.data; me.calc_loop_triangles(); co = np.array([v.co for v in me.vertices], 'f4'); part = np.array([d.value for d in me.attributes['part'].data]); uv = np.array([l.uv for l in me.uv_layers[0].data], 'f4') * size
    pos = np.zeros((size, size, 3), 'f4'); kind = np.zeros((size, size), 'i1'); have = np.zeros((size, size), bool)
    for t in me.loop_triangles:
        q = uv[list(t.loops)]; p = co[list(t.vertices)]; lo = np.clip(np.floor(q.min(0) - 1).astype(int), 0, size - 1); hi = np.clip(np.ceil(q.max(0) + 1).astype(int), 0, size)
        d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
        if abs(d) < 1e-9: continue
        gx, gy = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5)
        b = ((gx - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (gy - q[0, 1])) / d; c = ((q[1, 0] - q[0, 0]) * (gy - q[0, 1]) - (gx - q[0, 0]) * (q[1, 1] - q[0, 1])) / d
        slack = 1.0 / max(np.sqrt(abs(d)), 1); on = (b > -slack) & (c > -slack) & (b + c < 1 + slack); s = np.s_[lo[1]:hi[1], lo[0]:hi[0]]; inside = (b >= 0) & (c >= 0) & (b + c <= 1); on &= inside | ~have[s]
        P = p[0] + b[..., None] * (p[1] - p[0]) + c[..., None] * (p[2] - p[0]); pos[s][on] = P[on]; kind[s][on] = part[t.vertices[0]]; have[s] |= on
    for _ in range(12):                                                                       # a margin round every piece for the smaller pictures
        for ax, k in ((0, 1), (0, -1), (1, 1), (1, -1)):
            h = np.roll(have, k, ax); new = h & ~have; pos[new] = np.roll(pos, k, ax)[new]; kind[new] = np.roll(kind, k, ax)[new]; have |= new
    return pos, kind, have


def mouth(me, have):
    """Palate and floor of the mouth shared a red spot of the body's picture. They get a free one of their own, dark red."""
    root = list(range(len(me.vertices)))
    def top(i):
        while root[i] != i: root[i] = root[root[i]]; i = root[i]
        return i
    for e in me.edges: a, b = map(top, e.vertices); root[a] = b
    part = [d.value for d in me.attributes['part'].data]; groups = {}
    for p in me.polygons:
        if part[p.vertices[0]] == 0: groups.setdefault(top(p.vertices[0]), []).append(p)
    lots = sorted(groups.values(), key=len); own = [g for g in lots if len(g) < 20]; print('MOUTH', [len(g) for g in lots]); assert len(own) == 2, 'palate and floor'
    n = 32; h = have.shape[0] // n; free = ~have.reshape(h, n, h, n).any((1, 3)); i, j = np.argwhere(free)[0]; uv = me.uv_layers[0].data
    for g in own:
        for p in g:
            for l, d in zip(p.loop_indices, ((-1, -1), (1, -1), (0, 1))): uv[l].uv = ((j * n + 16 + d[0] * 5) / have.shape[0], (i * n + 16 + d[1] * 5) / have.shape[0])
    return np.s_[i * n:i * n + n, j * n:j * n + n]


def pixels(im): a = np.empty(im.size[0] * im.size[1] * 4, 'f4'); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)


def plain_flanks(im, src, pos, kind):
    """The black stripes of the Firebat are a ridge in its normal picture; this bat has plain flanks."""
    a = pixels(im); n = im.size[0]; k = src.shape[0] // n; dark = ((src[..., :3].max(-1) < .33) & (kind == 0) & (pos[..., 1] > -.22))[:k * n, :k * n].reshape(n, k, n, k).mean((1, 3))
    for _ in range(10): dark = np.maximum(dark, sum(np.roll(dark, d, ax) for d in (1, -1) for ax in (0, 1)) / 4)
    t = np.clip(dark * 2, 0, .85)[..., None]; a[..., :3] = a[..., :3] + (np.array((.5, .5, 1), 'f4') - a[..., :3]) * t; im.pixels.foreach_set(a.ravel()); im.update(); im.pack(); print('FLANKS', round(float((t > .4).mean()), 3))


def main():
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=src)
    o, rig = bpy.data.objects['Firebat'], bpy.data.objects['Armature']; me = o.data; im = bpy.data.images['aafb_color']; a = pixels(im); size = im.size[0]
    pos, kind, have = places(o, size); new = a.copy(); c = shape.paint(a[..., :3], pos, kind); new[..., :3] = np.where(have[..., None], c, shape.EARTH); new[mouth(me, have)][..., :3] = shape.GUM
    plain_flanks(bpy.data.images['aafb_normal'], a, pos, kind)
    r = bpy.data.images['aafb_orm']; k = size // r.size[0]; r.pixels.foreach_set(shape.matt_eyes(pixels(r), np.where((kind == 0)[..., None], pos, 9)[k // 2::k, k // 2::k]).ravel()); r.update(); r.pack()
    im.pixels.foreach_set(new.ravel()); im.update(); im.pack()
    part = np.array([d.value for d in me.attributes['part'].data]); co = np.array([v.co for v in me.vertices]); co = np.where((part == 0)[:, None], shape.body(co), shape.wing(co)); me.vertices.foreach_set('co', co.ravel()); me.update()
    for i in bpy.data.images: i.name = i.name.replace('aafb', 'giant-bat')
    o.name = me.name = 'GiantBat'; me.materials[0].name = 'GiantBat'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'giant-bat.blend'), compress=True); bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'giant-bat.glb'), export_format='GLB', export_animations=False)
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_GiantBat.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
    im.filepath_raw = os.path.join(out, 'color.png'); im.file_format = 'PNG'; im.save(); print('BAT', co.min(0).round(3), co.max(0).round(3))


if __name__ == '__main__': main()
