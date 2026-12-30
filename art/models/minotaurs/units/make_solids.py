"""The flail of the Minotaur, the wheel of the Titan and the mace of the Giant of the Orcs (T674) as solids, high detail and light, painted by their approved views (T655).

    blender -b --factory-startup --python-exit-code 1 -P make_solids.py -- <flail|wheel|mace> <views dir of the piece> <out dir>

Measures are read on the views. Chain and wheel are simple shapes that Tripo spends 45 credits on and fuses. Front +X, up +Z, longest side 1,
origin at the middle, like the pieces of Tripo. The wheel turns on X, both faces alike. Writes <piece>-high.glb, <piece>-light.glb and .blend.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarves/dwarf-infantry/light'))
from bake import bake_from_high, export

piece, views, out = sys.argv[sys.argv.index('--') + 1:]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
pi, cos, sin = math.pi, math.cos, math.sin


def view(name):
    im = bpy.data.images.load(os.path.abspath(os.path.join(views, name + '.png'))); n = im.size[0]; a = np.empty(n * n * 4, np.float32)
    im.pixels.foreach_get(a); return a.reshape(n, n, 4)[::-1, :, :3]


def tile(a, n=1024):
    y = np.linspace(0, a.shape[0] - 1, n).round().astype(int); x = np.linspace(0, a.shape[1] - 1, n).round().astype(int); return a[y][:, x]


def noise(n, power, seed):  # repeats at its edges
    f = np.fft.fft2(np.random.default_rng(seed).normal(size=(n, n))); k = np.hypot(*np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n)); k[0, 0] = 1e9
    a = np.real(np.fft.ifft2(f / k ** power)); return (a / a.std()).astype(np.float32)


def material(tiles):
    """Four tiles in one picture: 0 lower left, 1 lower right, 2 upper left, 3 upper right; each with its roughness and metal."""
    col, orm = np.ones((2048, 2048, 4), np.float32), np.ones((2048, 2048, 4), np.float32)
    for i, (a, rough, metal) in enumerate(tiles):
        y, x = 1024 * (i // 2), 1024 * (i % 2); col[y:y + 1024, x:x + 1024, :3] = a[::-1]; orm[y:y + 1024, x:x + 1024, 1] = rough; orm[y:y + 1024, x:x + 1024, 2] = metal
    m = bpy.data.materials.new(piece); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    for name, a, space in (('color', np.clip(col, 0, 1), 'sRGB'), ('orm', orm, 'Non-Color')):
        im = bpy.data.images.new(piece + '_high_' + name, 2048, 2048); im.colorspace_settings.name = space; im.pixels.foreach_set(a.ravel()); im.update(); im.pack()
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = im
        if name == 'color': nt.links.new(t.outputs[0], b.inputs['Base Color'])
        else:
            s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness']); nt.links.new(s.outputs[2], b.inputs['Metallic'])
    return m


class Solid:
    def __init__(self, name): self.name, self.bm = name, bmesh.new(); self.uv = self.bm.loops.layers.uv.new('uv')

    def grid(self, rows, tile_no, uv, closed=True):
        """Rows of points joined by faces; a row of one point is a tip. `uv` takes the shares along the ring and along the rows."""
        vs = [[self.bm.verts.new(p) for p in r] for r in rows]; n = max(map(len, rows)); k = len(rows) - 1
        for j, (a, b) in enumerate(zip(vs, vs[1:])):
            for i in range(n if closed else n - 1):
                c = [(a[i % len(a)] if len(a) == 1 else a[i], i, j), (a[0] if len(a) == 1 else a[(i + 1) % n], i + 1, j), (b[0] if len(b) == 1 else b[(i + 1) % n], i + 1, j + 1), (b[0] if len(b) == 1 else b[i], i, j + 1)]
                q = [e for t, e in enumerate(c) if e[0] not in [d[0] for d in c[:t]]]
                f = self.bm.faces.new([e[0] for e in q]); f.smooth = True
                for l, e in zip(f.loops, q): self.put(l, tile_no, *uv(e[1] / n, e[2] / k, e[0].co))

    def put(self, loop, no, u, v): loop[self.uv].uv = ((no % 2 + .004 + .992 * u) / 2, (no // 2 + .004 + .992 * v) / 2)

    def lathe(self, profile, n, no, uv, place=Matrix(), turn=0):  # (radius, height) along +Z of `place`
        self.grid([[place @ Vector((0, 0, h))] if r == 0 else [place @ Vector((r * cos(a), r * sin(a), h)) for a in (2 * pi * i / n + turn for i in range(n))] for r, h in profile], no, uv)

    def link(self, wide, high, rod, n, sides, place, no, uv):
        rows = []
        for j in range(n + 1):
            a = 2 * pi * (j + .5) / n; c = Vector((0, (wide / 2 - rod) * cos(a), (wide / 2 - rod) * sin(a) + math.copysign((high - wide) / 2, sin(a)))); way = Vector((0, cos(a), sin(a)))
            rows.append([place @ (c + way * rod * cos(b) + Vector((rod * sin(b), 0, 0))) for b in (2 * pi * i / sides for i in range(sides))])
        self.grid(rows, no, uv)

    def done(self, m, angle):
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces); me = bpy.data.meshes.new(self.name); self.bm.to_mesh(me); self.bm.free()
        o = bpy.data.objects.new(self.name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); me.set_sharp_from_angle(angle=math.radians(angle)); return o


tri = lambda t: abs((t % 1) * 2 - 1)  # to and fro, so a strip meets itself without a seam

if piece == 'flail':
    a = view('front'); L, top, mid = 1887, 80, 1024
    ink = a.mean(2) < .9; rows = lambda t0, t1: slice(int(top + t0 * L), int(top + t1 * L))
    def strip(t0, t1, half): return a[rows(t0, t1), int(mid - half * L):int(mid + half * L)]
    d, spots = noise(1024, 1.6, 1), noise(1024, 1.3, 7); g = noise(1024, .6, 3)
    iron = np.array([.285, .255, .238]) * (1 + .20 * d + .06 * g)[..., None]; rust = np.array([.37, .24, .165]) * (1 + .1 * g)[..., None]; w = np.clip(spots - .9, 0, 1)[..., None] * .8
    iron = iron * (1 - w) + rust * w; tip = iron * np.linspace(1.45, .9, 1024)[:, None, None]
    M = material([(tile(strip(.722, .905, .026)), .72, 0), (iron, .52, .55), (tile(strip(.682, .706, .028)), .5, .5), (tip, .45, .6)])
    def build(name, ball, sides, seg, rod_sides, grip):
        s = Solid(name); at = lambda t, turned=False: Matrix.Translation((0, 0, .5 - t)) @ Matrix.Rotation(pi / 2 if turned else 0, 4, 'Z')
        R = .0885; c = Vector((0, 0, .5 - .119)); n, k = ball
        s.lathe([(0 if j in (0, k) else R * sin(pi * j / k), R * cos(pi * j / k)) for j in range(k + 1)], n, 1, lambda u, v, p: (tri(u), v), Matrix.Translation(c))
        way = [(90, 0)] + [(e, z) for e in (42, -42) for z in range(0, 360, 45)] + [(0, z) for z in (45, 90, 135, 225, 270, 315)]
        for e, z in way:
            v = Vector((cos(math.radians(e)) * cos(math.radians(z)), cos(math.radians(e)) * sin(math.radians(z)), sin(math.radians(e)))); q = Matrix.Translation(c + v * R) @ Vector((0, 0, 1)).rotation_difference(v).to_matrix().to_4x4()
            s.lathe([(.0165, -.004), (.0165, .003), (.0125, .004), (.007, .017), (.0018, .0302), (0, .0305)] if sides > 6 else [(.0155, -.004), (0, .0305)], sides, 3, lambda u, v, p: (tri(u) * .3, v), q)
        for i, t in enumerate((.236, .287, .334, .387, .437, .488, .538, .589, .640)): s.link(.062, .0815, .0085, seg, rod_sides, at(t, i % 2), 1, lambda u, v, p: (tri(u) * .15, tri(v) * .6))
        s.link(.044, .05, .0085, seg, rod_sides, at(.675, True), 1, lambda u, v, p: (tri(u) * .15, tri(v) * .4))
        s.link(.082, .082, .0085, seg if sides < 6 else seg * 2, rod_sides, at(.959), 1, lambda u, v, p: (tri(u) * .15, tri(v) * .6))
        wrap = lambda u, v, p: (tri(u * 2), v)
        s.lathe([(0, .5 - .672), (.031, .5 - .674), (.037, .5 - .684), (.037, .5 - .708), (.033, .5 - .714)] if grip > 8 else [(0, .5 - .672), (.037, .5 - .678), (.036, .5 - .714)], grip, 2, wrap)
        s.lathe([(.034, .5 - .712 - .203 * j / (12 if grip > 8 else 1)) for j in range(13 if grip > 8 else 2)], grip, 0, lambda u, v, p: (wrap(u, v, p)[0], 1 - v))
        s.lathe([(.033, .5 - .915), (.037, .5 - .919), (.037, .5 - .938), (.030, .5 - .945), (0, .5 - .947)] if grip > 8 else [(.036, .5 - .915), (.036, .5 - .940), (0, .5 - .947)], grip, 2, wrap)
        return s.done(M, 40 if grip > 8 else 60)
    high = build('flail_high', (96, 48), 16, 48, 12, 48); low = build('flail_light', (10, 6), 4, 6, 3, 6); cage, reach, size = .003, .012, 1024
elif piece == 'mace':
    a = np.rot90(view('front')); L, top, mid = 1886, 81, 1033                     # the ball up; the axis lies on this column
    strip = lambda t0, t1, half: a[int(top + t0 * L):int(top + t1 * L), int(mid - half * L):int(mid + half * L)]
    d, spots, g = noise(1024, 1.6, 1), noise(1024, 1.3, 7), noise(1024, .6, 3)
    iron = np.array([.255, .222, .203]) * (1 + .22 * d + .07 * g)[..., None]; w = np.clip(spots - .8, 0, 1)[..., None] * .8; iron = iron * (1 - w) + np.array([.36, .22, .135]) * (1 + .1 * g)[..., None] * w
    tip = np.array([.215, .175, .155]) * (1 + .15 * d + .06 * g)[..., None] * np.linspace(1.35, .8, 1024)[:, None, None]
    gold = np.array([.57, .385, .125]) * (1 + .13 * d + .05 * g)[..., None]; w = np.clip(spots - 1.0, 0, 1)[..., None] * .8; gold = gold * (1 - w) + np.array([.20, .13, .06]) * w
    turns = 10; y, x = np.mgrid[0:1024, 0:1024] / 1024; wind = (2 * x + y * turns) % 1        # two bands of leather wound round the wood
    blue = np.array([.150, .212, .37]) * (1 + .16 * d + .08 * g)[..., None]; w = np.clip(spots - .2, 0, 1)[..., None] * .8; blue = blue * (1 - w) + np.array([.30, .20, .13]) * w
    wood = np.array([.27, .175, .11]) * (1 + .18 * noise(1024, .8, 5) + .1 * g)[..., None]; gap = ((wind > .80) & (noise(1024, 2.2, 9) > -.2))[..., None]; edge = np.exp(-((wind - .80) / .035) ** 2)[..., None] + np.exp(-(wind / .03) ** 2)[..., None]
    grip_ = np.where(gap, wood, blue) * (1 - .55 * np.clip(edge, 0, 1))
    M = material([(grip_, .72, 0), (iron, .50, .6), (gold, .42, .75), (tip, .45, .6)])
    lift = lambda u, v: .0016 * (0 if (2 * u + (1 - v) * turns) % 1 > .80 else 1 - .5 * ((2 * u + (1 - v) * turns) % 1))
    spikes = [(math.asin(1 - 2 * (i + .75) / 25.5), i * pi * (3 - math.sqrt(5))) for i in range(24)]   # even over the ball, none where the shaft goes in
    def build(name, fine):
        s = Solid(name); R = .0985; c = Vector((0, 0, .5 - .030 - R)); wrap = lambda u, v, p: (tri(u), v); n, k = (96, 48) if fine else (12, 8)
        Q = R if fine else R * 1.03; s.lathe([(0 if j in (0, k) else Q * sin(pi * j / k), Q * cos(pi * j / k)) for j in range(k + 1)], n, 1, wrap, Matrix.Translation(c))
        for e, z in spikes:
            v = Vector((cos(e) * cos(z), cos(e) * sin(z), sin(e))); q = Matrix.Translation(c + v * R) @ Vector((0, 0, 1)).rotation_difference(v).to_matrix().to_4x4()
            s.lathe([(.0205, -.005), (.0205, .002), (.0178, .0045), (.0165, .006), (.0095, .021), (.0036, .033), (0, .0345)] if fine else [(.0200, -.006), (0, .0345)], 20 if fine else 5, 3, lambda u, v, p: (tri(u) * .5, v), q)
        ring = lambda z0, z1, r: [(r - .007 * (1 - sin(pi * t)) , z0 + (z1 - z0) * t) for t in np.linspace(0, 1, 9)]
        at = lambda t: t - .5
        if fine:
            s.lathe([(.030, at(.708))] + ring(at(.709), at(.728), .0405) + ring(at(.728), at(.748), .0395) + ring(at(.748), at(.768), .0405) + [(.028, at(.770)), (.028, at(.79))], 64, 2, wrap)
            s.lathe([(0, at(0))] + [(.0445 * sin(t), at(.0445) - .0445 * cos(t)) for t in np.linspace(.12, pi - .55, 24)] + [(.0255, at(.080))] + ring(at(.080), at(.093), .0345) + [(.028, at(.094))], 64, 2, wrap)
            rows = [[Vector(((.0268 + lift(i / 72, j / 260)) * cos(2 * pi * i / 72), (.0268 + lift(i / 72, j / 260)) * sin(2 * pi * i / 72), at(.093 + .616 * j / 260))) for i in range(72)] for j in range(261)]
            s.grid([[Vector((0, 0, at(.093)))]] + rows + [[Vector((0, 0, at(.709)))]], 0, lambda u, v, p: (u, v))
        else:
            s.lathe([(.034, at(.709)), (.0405, at(.719)), (.0405, at(.759)), (.030, at(.785))], 8, 2, wrap)
            s.lathe([(0, at(0)), (.034, at(.013)), (.0445, at(.044)), (.030, at(.079)), (.0345, at(.083)), (.0335, at(.094))], 8, 2, wrap)
            s.lathe([(0, at(.0931)), (.0285, at(.093)), (.0285, at(.710)), (0, at(.7099))], 8, 0, wrap)
        return s.done(M, 40 if fine else 60)
    high = build('mace_high', True); low = build('mace_light', False); cage, reach, size = .006, .020, 1024
else:
    f, side = view('front'), view('left'); R = 878; r = .5
    face = f[1024 - R:1024 + R, 1024 - R:1024 + R]
    tyre = side[1024:1024 + int(.42 * R), 1024 - int(.135 * R):1024 + int(.135 * R)]
    M = material([(tile(face), .62, .25), (tile(tyre), .55, .4), (tile(tyre), .55, .4), (tile(face), .62, .25)])
    flat = lambda u, v, p: (.5 + p.y / (2 * r) * .985, .5 + p.z / (2 * r) * .985)
    around = lambda u, v, p: (v, tri(u * 6) * .96 + .02)
    X = Matrix.Rotation(pi / 2, 4, 'Y')  # the lathe turns on X
    def build(name, n, fine):
        s = Solid(name); half = .5 * .160
        s.lathe([(r, -half), (r, half)] if not fine else [(r * .985, -half - .004), (r, -half + .004), (r, half - .004), (r * .985, half + .004)], n, 1, around, X)
        for w in (1, -1):
            P = X if w > 0 else Matrix.Rotation(-pi / 2, 4, 'Y')
            if not fine: s.lathe([(r, half), (r * .79, half + .008), (r * .21, .056), (0, .148)], n, 0, flat, P); continue
            s.lathe([(r * .985, half + .004), (r * .95, half + .009), (r * .81, half + .009), (r * .795, half + .004), (r * .79, .046), (0, .046)], n, 0, flat, P)
            s.lathe([(r * .226, .040), (r * .226, .100), (r * .215, .106), (r * .165, .106), (r * .16, .128), *((r * .15 * cos(q), .130 + .020 * sin(q)) for q in np.linspace(0, pi / 2, 8)[:-1]), (0, .150)], n, 0, flat, P)
            for i in range(4):  # the cross
                q = P @ Matrix.Rotation(pi / 4 + i * pi / 2, 4, 'Z'); a, b = r * .20, r * .80; h = r * .105
                ring = lambda x: [q @ Vector(v) for v in ((x, -h, .044), (x, -h, .064), (x, -h + .005, .068), (x, h - .005, .068), (x, h, .064), (x, h, .044))]
                s.grid([ring(a), ring(b)], 0, flat, closed=False)
            for i in range(16):
                c = P @ Matrix.Rotation(i * pi / 8, 4, 'Z') @ Matrix.Translation((r * .905, 0, half + .008)); s.lathe([(.019 * cos(t), .010 * sin(t)) if t < 1.5 else (0, .010) for t in np.linspace(0, pi / 2, 5)], 16, 0, flat, c)
        return s.done(M, 40)
    high = build('wheel_high', 128, True); low = build('wheel_light', 16, False); cage, reach, size = .035, .075, 1024

bpy.ops.object.select_all(action='DESELECT'); high.select_set(True); bpy.context.view_layer.objects.active = high
bpy.ops.export_scene.gltf(filepath=os.path.join(out, piece + '-high.glb'), use_selection=True, export_format='GLB')
print('STATS high', sum(len(p.vertices) - 2 for p in high.data.polygons))
bpy.ops.object.select_all(action='DESELECT'); low.data.materials.clear(); low.data.uv_layers.remove(low.data.uv_layers[0]); low.select_set(True); bpy.context.view_layer.objects.active = low
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
bake_from_high(high, low, out, size, cage, reach, angle=60)
export(low, high, out, piece + '-light')
