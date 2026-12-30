"""Sword, shield and standard of the Humans as solids traced from their drawings (T607).

blender -b --factory-startup --python-exit-code 1 -P make_gear.py -- <sword|shield|standard> <length in m> <out dir> <front.png> [back.png] [hem=.08]
The outline of the drawing gives the shape, the drawing itself the colour. Axes as kit/join.py wants a piece: +Z to its head,
+X out of its flat side (the face of a shield, the lion of a standard), the lower end at z = 0. `hem` is how far the lower
edge of a banner may rise at its corners, as a share of the length: more for a round one (High Elves, T694). Writes <kind>-high.glb,
<kind>-light.glb (same shape, fewer edges) and the views front, left, back and right.png.
"""
import math, os, sys
import bpy, bmesh
import numpy as np

kind, L, out, *files = sys.argv[sys.argv.index('--') + 1:]; HEM = float(next((f[4:] for f in files if f.startswith('hem=')), .08)); files = [f for f in files if not f.startswith('hem=')]; L = float(L); os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
S = 1024


def picture(path, flip=False):
    """The drawing cut to its outline, its colour carried out over the white, and its half widths from the foot up."""
    im = bpy.data.images.load(path); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[..., :3]          # rows from below, sRGB
    if flip: a = a[:, ::-1]
    light = a.min(2) > .955; white = light.copy(); white[1:-1, 1:-1] = False                                                                                      # the white that reaches the border: a polished blade is light too
    while True:
        n = white.copy(); n[1:] |= white[:-1]; n[:-1] |= white[1:]; n[:, 1:] |= white[:, :-1]; n[:, :-1] |= white[:, 1:]; n &= light
        if (n == white).all(): break
        white = n
    solid = ~white; solid &= np.roll(solid, 1, 0) & np.roll(solid, -1, 0) & np.roll(solid, 1, 1) & np.roll(solid, -1, 1); r, c = np.flatnonzero(solid.sum(1) > 2), np.flatnonzero(solid.sum(0) > 2); y0, y1, x0, x1 = r[0], r[-1] + 1, c[0], c[-1] + 1
    a, solid = a[y0:y1, x0:x1].copy(), solid[y0:y1, x0:x1]; inner = solid.copy()
    for _ in range(3): inner[1:-1, 1:-1] &= inner[:-2, 1:-1] & inner[2:, 1:-1] & inner[1:-1, :-2] & inner[1:-1, 2:]                                             # the edge of the drawing is mixed with white
    known, todo = inner.copy(), ~inner
    for _ in range(400):
        if not todo.any(): break
        s, n = np.zeros_like(a), np.zeros(known.shape)
        for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)):
            k = np.roll(known, d, ax); s += np.roll(a, d, ax) * k[..., None]; n += k
        new = todo & (n > 0); a[new] = s[new] / n[new][:, None]; known |= new; todo &= ~new
    return a, solid


def resized(a, size=S):
    y = np.clip(((np.arange(size) + .5) / size * a.shape[0]).astype(int), 0, a.shape[0] - 1); x = np.clip(((np.arange(size) + .5) / size * a.shape[1]).astype(int), 0, a.shape[1] - 1); return a[y][:, x]


def spans(solid):
    """Left and right edge of every row, from the middle, as shares of the height."""
    h = solid.shape[0]; mid = solid.shape[1] / 2; lo, hi = np.zeros(h), np.zeros(h)
    for i, r in enumerate(solid):
        k = np.flatnonzero(r)
        if len(k): lo[i], hi[i] = (k[0] - mid) / h, (k[-1] + 1 - mid) / h
    return lo, hi


front, solid = picture(files[0]); back, solid_b = picture(files[1]) if len(files) > 1 else (front, solid); lo, hi = spans(solid); H = solid.shape[0]; ratio = solid.shape[1] / H
half = lambda z: float(np.interp(z * H, np.arange(H) + .5, (hi - lo) / 2)); V, FACES = [], []                                                                     # V: x, y, z in heights; FACES: corners, side (0 front, 1 back)


def loft(rings, close=(True, True)):
    n = len(rings[0]); at = len(V); V.extend(p for r in rings for p in r)
    for i in range(len(rings) - 1):
        for j in range(n): FACES.append([at + i * n + j, at + i * n + (j + 1) % n, at + (i + 1) * n + (j + 1) % n, at + (i + 1) * n + j])
    if close[0]: FACES.append([at + j for j in range(n)][::-1])
    if close[1]: FACES.append([at + (len(rings) - 1) * n + j for j in range(n)])


def ring(z, y, x, n): return [(x * math.cos(t), y * math.sin(t), z) for t in (2 * math.pi * (i + .5) / n for i in range(n))]                                       # y: half width in the drawing, x: half depth
def lozenge(z, w, t): return [(t, 0, z), (0, w, z), (-t, 0, z), (0, -w, z)]


def shape(fine):
    V.clear(); FACES.clear()
    if kind == 'sword':
        w = (hi - lo) / 2; g = int(w.argmax()); wide = w > .55 * w.max(); a = b = g
        while wide[a - 1]: a -= 1
        while wide[b + 1]: b += 1
        a, b = (a - 1) / H, (b + 2) / H; blade = half(b + .10); t = max(blade * .28, .0045); tip = next(z for z in np.linspace(b + .3, 1, 400) if half(z) < blade * .55)
        zs = [b - .002, *np.linspace(b + .06, tip - .06, 6 if fine else 2), tip - .02, tip + (1 - tip) * .5]; loft([lozenge(z, half(max(z, b + .02)), t if z < tip - .03 else t * .7) for z in zs] + [lozenge(1, .0008, .0006)])
        d = max(half((a + b) / 2) * .10, t * 1.5); y = w.max(); loft([[(x, k, z) for x, z in ((d, a), (d, b), (-d, b), (-d, a))] for k in ((-y, -y * .5, 0, y * .5, y) if fine else (-y, y))])       # the guard
        n = 12 if fine else 6; pommel = int(w[:int(a * H * .35)].argmax()) / H; neck = next(z for z in np.linspace(pommel, a, 200) if half(z) < half(pommel) * .8) if half(pommel) > half(a * .6) * 1.2 else a * .2
        zs = [.0008, pommel * .45, pommel, neck, *np.linspace(neck, a, 6 if fine else 3)[1:]]; loft([ring(z, max(half(min(z, a - .012)), .004), max(half(min(z, a - .012)), .004) * .85, n) for z in zs])
    elif kind == 'shield':
        cols, rows = (12, 20) if fine else (4, 6); zz = [.0, .05, .22, .45, .68, .86, .955, 1.] if not fine else list(np.linspace(0, 1, rows)); curve = .16; thick = .022
        def sheet(side):
            for z in zz:
                e = (float(np.interp(z * H, np.arange(H) + .5, lo)), float(np.interp(z * H, np.arange(H) + .5, hi)))
                for j in range(cols + 1):
                    y = e[0] + (e[1] - e[0]) * j / cols; V.append((side * thick / 2 - curve * (y / (ratio / 2)) ** 2 * ratio, y, z))
        n = cols + 1; m = len(zz); sheet(1); sheet(-1)
        for i in range(m - 1):
            for j in range(cols): FACES.append([i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j]); q = n * m; FACES.append([q + i * n + j, q + (i + 1) * n + j, q + (i + 1) * n + j + 1, q + i * n + j + 1])
        rim = [i * n for i in range(m)] + [(m - 1) * n + j for j in range(1, n)] + [i * n + cols for i in range(m - 2, -1, -1)] + [j for j in range(cols - 1, 0, -1)]
        for a, b in zip(rim, rim[1:] + rim[:1]): FACES.append([a, b, b + n * m, a + n * m])
    else:                                                                                                                                                        # standard: pole, bar, half ring and banner
        w = (hi - lo) / 2; wide = np.flatnonzero(w > .55 * w.max()); a, b = wide[0] / H, wide[-1] / H; pole = half(a * .3); y = w.max(); n = 8 if fine else 5; bar = b - pole
        horns = next((k for k in np.linspace(b + .01, 1, 200) if half(k) > pole * 1.8), .95); loft([ring(z, pole, pole, n) for z in (.0005, bar, horns)])
        loft([[(pole * .8 * math.cos(t), k, bar + pole * .8 * math.sin(t)) for t in (2 * math.pi * i / 4 + .785 for i in range(4))] for k in (-y, y)])
        tops = np.flatnonzero(w[int(horns * H):] > 0); R = float(w[int((horns + .012) * H):].max()) - pole * .4; c = 1 - R * .95; m = 12 if fine else 7                # the half ring opens upwards
        arc = [math.radians(-90 + s) for s in np.linspace(-128, 128, m)]; loft([[((r * math.cos(u)), (R + r * math.sin(u) * 1.) * math.cos(t), c + (R + r * math.sin(u)) * math.sin(t)) for u in (0, 2.09, 4.19)] for t in arc for r in [pole * (.75 if abs(math.degrees(t) + 90) < 100 else .3)]])
        cols, rows = (12, 20) if fine else (4, 7); foot = a; body = w[int((a + .25 * (b - a)) * H)]; hem = [float(np.flatnonzero(solid[:, min(int((k * body + ratio / 2) * H), solid.shape[1] - 1)])[0]) / H for k in np.linspace(-.92, .92, cols + 1)]
        for side in (1, -1):
            at = len(V)
            for i in range(rows + 1):
                for j in range(cols + 1):
                    k = -1 + 2 * j / cols; z = bar + (min(max(hem[j], a - .02), a + HEM) - bar) * i / rows; V.append((pole * 1.15 + .004 * math.sin(k * 5) * i / rows + side * .0012, k * body, z))
            for i in range(rows):
                for j in range(cols): p = at + i * (cols + 1) + j; q = [p, p + cols + 1, p + cols + 2, p + 1]; FACES.append(q if side > 0 else q[::-1])


def material():
    """Both sides in one picture: the front on the left half, the back on the right one. Metal where the drawing is grey or gold and calm."""
    a = np.concatenate([resized(front), resized(back[:, ::-1])], 1); m = bpy.data.materials.new(kind); m.use_nodes = True; nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    top, low = a.max(2), a.min(2); sat = (top - low) / np.maximum(top, .01); metal = np.clip((.22 - sat) / .08, 0, 1) if kind != 'standard' else np.zeros(sat.shape); zrow = (np.arange(S) + .5) / S
    if 'gold' in out or 'titan' in out or 'lord' in out: metal = np.maximum(metal, ((a[..., 0] > a[..., 2] * 1.5) & (a[..., 0] > .5)) * 1.)
    if kind == 'shield': metal[:, S:] *= ((sat[:, S:] < .2) * 1.)
    rough = .78 - .38 * metal; nodes = {}
    grey = a.mean(2); gx, gy = np.gradient(grey, axis=1), np.gradient(grey, axis=0); k = 2.2; nm = np.stack([-gx * k, -gy * k, np.ones_like(gx)], 2); nm /= np.linalg.norm(nm, axis=2, keepdims=True)
    for name, px in (('color', a), ('normal', nm * .5 + .5), ('orm', np.stack([np.ones_like(rough), rough, metal * .9], 2))):
        im = bpy.data.images.new(f'{kind}_{name}', S * 2, S); im.colorspace_settings.name = 'sRGB' if name == 'color' else 'Non-Color'; q = np.ones((S, S * 2, 4), np.float32); q[..., :3] = px; im.pixels.foreach_set(q.ravel()); im.update(); im.pack(); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nodes[name] = t
    sep, n = nt.nodes.new('ShaderNodeSeparateColor'), nt.nodes.new('ShaderNodeNormalMap'); link = nt.links.new
    link(nodes['color'].outputs[0], bs.inputs['Base Color']); link(nodes['orm'].outputs[0], sep.inputs[0]); link(sep.outputs[1], bs.inputs['Roughness']); link(sep.outputs[2], bs.inputs['Metallic']); link(nodes['normal'].outputs[0], n.inputs['Color']); link(n.outputs[0], bs.inputs['Normal']); return m


def build(name, mat, fine):
    shape(fine); me = bpy.data.meshes.new(name); me.from_pydata([(x * L, y * L, z * L) for x, y, z in V], [], FACES); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces]) if kind != 'standard' else None; uv = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        f.smooth = True; s = 0 if f.normal.x >= -1e-4 else 1; edge = abs(f.normal.x) < .05
        for l in f.loops:
            c = l.vert.co / L; u = (c.y + ratio / 2) / ratio
            if edge: u = u + (.5 - u) * .04
            u = min(max(u, .004), .996); l[uv].uv = ((u / 2) if s == 0 else 1 - u / 2, min(max(c.z, .002), .998))                                                  # the back is kept mirrored in the picture, so that it reads right from behind
    bm.to_mesh(me); bm.free(); me.validate(); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38))
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, name + '.glb'), export_format='GLB', use_selection=True, export_apply=True); n = sum(len(p.vertices) - 2 for p in o.data.polygons); print('GEAR', name, n, 'triangles', [round(d, 3) for d in o.dimensions]); return o


mat = material(); high = build(kind + '-high', mat, True); low = build(kind + '-light', mat, False); high.hide_render = True
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.render.resolution_x = sc.render.resolution_y = 700; sc.view_settings.view_transform = 'Standard'
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True; world.node_tree.nodes['Background'].inputs[0].default_value = (.75, .75, .75, 1)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = L * 1.08; sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 2.2
for view, deg in (('front', 0), ('left', 90), ('back', 180), ('right', 270)):
    t = math.radians(deg); cam.location = (5 * L * math.cos(t), 5 * L * math.sin(t), L / 2); cam.rotation_euler = (math.pi / 2, 0, t + math.pi / 2); sun.rotation_euler = (math.radians(50), 0, t + math.pi / 2 + .5); sc.render.filepath = os.path.join(out, view + '.png'); bpy.ops.render.render(write_still=True)
