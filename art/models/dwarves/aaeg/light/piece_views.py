"""Four views of the Eagle's body and of its left wing alone, for Tripo (T345).

    blender -b <solid.blend> -P piece_views.py -- <views/body/v001 folder> <out folder>

solid.blend comes from `art/concepts/dwarves/aaeg/views/solid.py`. On the whole bird the wings and the tail are edge-on
and the body is 170 px wide, so each piece gets its own pictures. Writes body-*.png and wing-*.png, 2048 px.
Body: without wings and tail; its front wears the approved front picture. Wing: stands on its root, tip up,
its upper side to the front and its leading edge to its own left.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector

src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True)
ROOT_X = .036                                     # the wing goes on this far under the body feathers
scene = bpy.context.scene; cam = scene.camera
parts = [o for o in bpy.data.objects if o.type == 'MESH']
wing = [o for o in parts if o.name.startswith('wing')]; body = [o for o in parts if not o.name.startswith(('wing', 'tail'))]


def corners(obs): return np.array([o.matrix_world @ v.co for o in obs for v in o.data.vertices])


def shoot(obs, name, toward, up, centre, scale):
    for o in parts: o.hide_render = o not in obs
    n, u = Vector(toward), Vector(up); r = u.cross(n)
    cam.matrix_world = Matrix.Translation(Vector(centre) + n * 3) @ Matrix((r, u, n)).transposed().to_4x4()
    cam.data.ortho_scale = scale; scene.render.filepath = os.path.join(out, name + '.png'); bpy.ops.render.render(write_still=True)


for o in wing:
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x < ROOT_X], context='VERTS'); bm.to_mesh(o.data); bm.free()
p = corners(wing); mid = (p.min(0) + p.max(0)) / 2; size = np.ptp(p, 0).max() / .88
for name, toward in dict(front=(0, 0, 1), back=(0, 0, -1), left=(0, -1, 0), right=(0, 1, 0)).items(): shoot(wing, 'wing-' + name, toward, (1, 0, 0), mid, size)

p = corners(body); mid = (p.min(0) + p.max(0)) / 2; size = np.ptp(p, 0).max() / .86
for name, toward in dict(front=(0, -1, 0), back=(0, 1, 0), left=(1, 0, 0), right=(-1, 0, 0)).items(): shoot(body, 'body-' + name, toward, (0, 0, 1), mid, size)
print('PLACE body centre', mid.round(4).tolist(), 'picture', round(size, 4))


def read(path):
    im = bpy.data.images.load(path); a = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)[..., :3]; bpy.data.images.remove(im); return a


# The approved front over the front of the solid: free below the wings, inside the outline of the solid where the wings begin.
page = read(os.path.join(out, 'body-front.png')); ok = read(os.path.join(src, 'front.png')); n = 2048
solid = page.min(2) < .93; whole = ok.min(2) < .92
low = float(np.flatnonzero(whole.any(1))[0]); foot = float(corners(body)[:, 2].min())              # lowest claw in both
z = mid[2] + ((np.arange(n) + .5) / n - .5) * size; x = ((np.arange(n) + .5) / n - .5) * size
row = np.clip(low + (z - foot) * .9 * n, 0, n - 1); col = np.clip(n / 2 + x * .9 * n, 0, n - 1)
r0, c0 = row.astype(int), col.astype(int); r1, c1 = np.minimum(r0 + 1, n - 1), np.minimum(c0 + 1, n - 1); fr, fc = (row - r0)[:, None, None], (col - c0)[None, :, None]
pic = (ok[r0][:, c0] * (1 - fc) + ok[r0][:, c1] * fc) * (1 - fr) + (ok[r1][:, c0] * (1 - fc) + ok[r1][:, c1] * fc) * fr
free = (z[:, None] < -.068) & (abs(x)[None] < np.where(z < -.080, .0455, .0405)[:, None])             # the wing tips hang beside it
page = np.where((solid | free)[..., None], pic, page)
im = bpy.data.images.new('front', n, n); a = np.ones((n, n, 4), np.float32); a[..., :3] = page; im.pixels.foreach_set(a.ravel()); im.filepath_raw = os.path.join(out, 'body-front.png'); im.file_format = 'PNG'; im.save()
