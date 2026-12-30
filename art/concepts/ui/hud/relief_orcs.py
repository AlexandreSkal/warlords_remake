"""The panels of the Orcs (T693), drawn by relief.py for the looks orcs-sun, orcs-skull and orcs-palisade.

sun:       hides laced to raw poles, with the black sun of the horde painted on them by hand
skull:     the bulging red mud brick of their houses, a round doorway with tusks, the skull of the Totem in it
palisade:  sharpened raw logs side by side, an ox skull with great horns lashed on a beam

Materials and skulls are those of their buildings: `~/Projects/warlords-media/art/orcs/buildings-kit/img`, the skull of the Totem and
`hud-panels/work/ox-skull-high.npz` (make_skull.py of the building kit, before it is made light). No blue: a panel does not know the
colour of its player. One unit is 100 px of the mock-up, y goes down as on screen, a smaller depth is nearer.
"""
import math, os, zlib

import bpy
import numpy as np
from mathutils import Matrix, Vector

ART = os.path.expanduser('~/Projects/warlords-media/art/orcs/')
IMG = ART + 'buildings-kit/img/'


class Relief:
    def __init__(self, w, h):
        self.w, self.h, self.mats = w, h, {}

    def p(self, x, y, d=0.0):
        return ((x - self.w / 2) / 100, d, (self.h / 2 - y) / 100)

    # ---- materials
    def mat(self, name, tone=(1, 1, 1), full=.75, bump=.5, rough=.88, deep=.25, sign=None, metal=0.0, key=''):
        """A picture of the building kit: tone and full (colour kept) make it calmer, hollows go dark."""
        key = (name, tone, full, bump, key)
        if key in self.mats:
            return self.mats[key]
        m = bpy.data.materials.new(name); m.use_nodes = True
        t = m.node_tree; n, link = t.nodes, t.links.new
        b = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
        x = n.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(name if '/' in name else f'{IMG}{name}/tile.png', check_existing=True)
        hue = n.new('ShaderNodeHueSaturation'); hue.inputs['Saturation'].default_value = full
        link(x.outputs[0], hue.inputs['Color'])
        def times(a, c):
            k = n.new('ShaderNodeMix'); k.data_type, k.blend_type = 'RGBA', 'MULTIPLY'; k.inputs[0].default_value = 1
            link(a, k.inputs[6])
            if isinstance(c, tuple):
                k.inputs[7].default_value = (*c, 1)
            else:
                link(c, k.inputs[7])
            return k.outputs[2]
        colour = times(hue.outputs[0], tone)
        if sign:                                              # paint that has sunk into the hide
            uv = n.new('ShaderNodeUVMap'); uv.uv_map = 'sign'
            s = n.new('ShaderNodeTexImage'); s.image, s.extension = sign, 'CLIP'
            link(uv.outputs[0], s.inputs[0])
            k = n.new('ShaderNodeMix'); k.data_type = 'RGBA'
            link(s.outputs[1], k.inputs[0]); link(colour, k.inputs[6]); link(s.outputs[0], k.inputs[7])
            colour = k.outputs[2]
        ao = n.new('ShaderNodeAmbientOcclusion'); ao.samples = 8; ao.inputs['Distance'].default_value = .25
        r = n.new('ShaderNodeMapRange'); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value = .2, .95, deep * .5
        link(ao.outputs['AO'], r.inputs[0])
        link(times(colour, r.outputs[0]), b.inputs['Base Color'])
        b.inputs['Roughness'].default_value, b.inputs['Metallic'].default_value = rough, metal
        if bump:
            u = n.new('ShaderNodeBump'); u.inputs['Strength'].default_value, u.inputs['Distance'].default_value = bump, .05
            link(x.outputs[0], u.inputs['Height']); link(u.outputs[0], b.inputs['Normal'])
        self.mats[key] = m
        return m

    log = property(lambda s: s.mat('log', (.47, .44, .38), .60, .6))
    dark = property(lambda s: s.mat('log', (.33, .305, .265), .55, .6, key='dark'))
    tip = property(lambda s: s.mat('log', (.74, .72, .62), .52, .5, key='tip'))
    rope = property(lambda s: s.mat('rope', (.92, .84, .68), .8, .7))
    horn = property(lambda s: s.mat('horn', (.74, .70, .62), .62, .3, .6))
    bone = property(lambda s: s.mat('horn', (.70, .66, .57), .5, .35, .7, key='bone'))
    brick = property(lambda s: s.mat('mudwall', (.42, .34, .29), .74, .5))
    clay = property(lambda s: s.mat('mudwall', (.52, .43, .36), .62, .4, key='clay'))
    hide = property(lambda s: s.mat('hide', (.42, .37, .31), .64, .5))
    iron = property(lambda s: s.mat('stone', (.30, .28, .26), .3, .6, .5, metal=.6))

    # ---- shapes
    def mesh(self, name, points, faces, uv, mat, smooth=True, sign=None):
        """points: n x 3; uv: one for each point."""
        me = bpy.data.meshes.new(name)
        me.from_pydata(np.asarray(points, float).tolist(), [], np.asarray(faces).tolist() if not isinstance(faces, list) else faces)
        at = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', at)
        me.uv_layers.new(name='uv').data.foreach_set('uv', np.asarray(uv, np.float32)[at].ravel())
        if sign is not None:
            me.uv_layers.new(name='sign').data.foreach_set('uv', np.asarray(sign, np.float32)[at].ravel())
        me.uv_layers[0].active_render = True
        me.materials.append(mat)
        if smooth:
            me.shade_smooth()
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        return o

    def rnd(self, *key):
        return np.random.default_rng(zlib.crc32(repr([round(float(k), 1) for k in key]).encode()))

    def tube(self, path, radius, mat, size=3.0, n=20, along=None, cap=True, turn=0.0):
        """path: (x, y, depth) in px, px and units; radius in px."""
        q = np.array([self.p(*v) for v in path]); r = np.asarray(radius, float) / 100 * np.ones(len(q))
        d = np.gradient(q, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
        x = np.cross(d[0], (0, 1, 0)); x = x if np.linalg.norm(x) > .1 else np.array((1., 0, 0))
        long = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        ang = np.linspace(0, math.tau, n + 1) + turn
        points, uv = [], []
        for i in range(len(q)):
            x = x - d[i] * (x @ d[i]); x /= np.linalg.norm(x); y = np.cross(d[i], x)
            points.append(q[i] + r[i] * (np.cos(ang)[:, None] * x + np.sin(ang)[:, None] * y))
            v = long[i] / size if along is None else along[0] + (along[1] - along[0]) * long[i] / long[-1]
            uv.append(np.stack([ang / math.tau * max(1, round(math.tau * r.max() / size * 2) / 2) + turn, np.full(n + 1, v)], 1))
        k = n + 1
        faces = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(len(q) - 1) for j in range(n)]
        points, uv = np.concatenate(points), np.concatenate(uv)
        if cap:
            for i in (0, len(q) - 1):
                faces.append(tuple(range(i * k, i * k + n)))
        return self.mesh('tube', points, faces, uv, mat)

    def pole(self, a, b, r, mat=None, tip=0, lean=.02):
        """A raw log from a to b (x, y, depth); tip: px of sharpened pale wood beyond b."""
        a, b = np.array(a, float), np.array(b, float); g = self.rnd(*a, *b, r)
        flat = np.hypot(*(b - a)[:2]); d = np.append((b - a)[:2] / flat, 0)
        side = np.array((-d[1], d[0], 0)); k = max(4, int(flat / 26))
        t = np.linspace(0, 1, k)
        bow = np.cumsum(g.normal(0, 1, k)); bow -= np.linspace(bow[0], bow[-1], k)
        path = a + (b - a) * t[:, None] + side * (bow * r * lean)[:, None]
        rad = r * (1 + g.normal(0, .022, k)) * (1 - .06 * t)
        self.tube(path, rad, mat or self.log, 2.6, 24, turn=g.uniform(0, 6))
        if tip:
            s = np.linspace(0, 1, 7)
            self.tube(b + d * (s * tip)[:, None] + side * (s * g.uniform(-.1, .1) * r)[:, None], rad[-1] * np.maximum(1 - s ** 1.35, .02), self.tip, 1.6, 14, turn=g.uniform(0, 6))

    def lash(self, c, d, r, turns=4, thick=5.0, slant=.12):
        """Rope wound round a log: c its middle, d its way on the screen, r the log."""
        c, d = np.array(c, float), np.array((*d, 0), float) / math.hypot(*d); g = self.rnd(*c, r)
        side, step = np.array((-d[1], d[0], 0)), thick * .92
        t = np.linspace(0, turns * math.tau, int(turns * 22))
        out = r + thick * .28
        where = c + d * ((t / math.tau - turns / 2) * step + np.cos(t) * out * slant)[:, None] + side * (np.cos(t) * out)[:, None]
        where[:, 2] += -np.sin(t) * out / 100
        long = turns * math.tau * out / 100
        self.tube(where, thick / 2 * (1 + .05 * np.sin(t * 5.3 + g.uniform(0, 6))), self.strand(), 1, 9, along=(0, long / (thick / 100) / 6))

    def strand(self):
        """One strand of the rope, cut out of its picture by the place on it."""
        return self.rope

    def cross(self, c, r, thick=5.0):
        """Two poles tied together: rope over the crossing, both ways."""
        x, y, depth = c
        for way in (1, -1):
            for i in (-1, 0, 1):
                s = np.linspace(-1, 1, 16)
                q = [(x + v * r * 1.15 * way - i * thick * .66 * way, y + v * r * 1.15 + i * thick * .66, depth - (r * .012 + thick * .006) * math.cos(v * 1.45) - (.02 if way > 0 else 0)) for v in s]
                self.tube(q, thick / 2, self.rope, 1, 9, along=(0, 1.4))

    def tusk(self, a, b, r, bend=(0, 0), depth=(-.05, -.25), mat=None):
        """A curved horn from its root a to its tip b."""
        a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 1, 26)
        mid = (a + b) / 2 + np.array(bend, float) * 2
        q = a * ((1 - t) ** 2)[:, None] + mid * (2 * t * (1 - t))[:, None] + b * (t ** 2)[:, None]
        q = np.column_stack([q, depth[0] + (depth[1] - depth[0]) * t])
        self.tube(q, r * np.maximum((1 - t) ** .72, .02) * (1 + .05 * np.cos(t * 13)), mat or self.horn, 1, 22, along=(.06, .97), turn=self.rnd(*a).uniform(0, 6))

    def sheet(self, x0, y0, x1, y1, depth, mat, size, step=4, shape=None, keep=None, sign=None, offset=(0, 0)):
        """A bent surface: depth plus shape(x, y); keep(x, y) says where there is any. sign: (x, y, radius) of the painted sign."""
        xs, ys = np.arange(x0, x1 + step, step), np.arange(y0, y1 + step, step)
        gx, gy = np.meshgrid(xs, ys); n, m = gx.shape
        d = depth + (shape(gx, gy) if shape else 0 * gx)
        points = np.stack([(gx - self.w / 2) / 100, d, (self.h / 2 - gy) / 100], 2).reshape(-1, 3)
        i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing='ij')
        faces = np.stack([i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1], 2).reshape(-1, 4)
        if keep is not None:
            ok = keep(gx, gy).ravel(); faces = faces[ok[faces].all(1)]
        uv = np.stack([gx / 100 / size + offset[0], -gy / 100 / size + offset[1]], 2).reshape(-1, 2)
        on = None if sign is None else np.stack([(gx - sign[0]) / sign[2] / 4 + .5, .5 - (gy - sign[1]) / sign[2] / 4], 2).reshape(-1, 2)
        return self.mesh('sheet', points, faces, uv, mat, sign=on)

    def lumps(self, seed, size, high):
        """A soft uneven surface."""
        g = np.random.default_rng(seed); waves = [(g.normal(0, 1 / size), g.normal(0, 1 / size), g.uniform(0, 6), g.uniform(.4, 1)) for _ in range(14)]
        return lambda x, y: high * sum(a * np.sin(x * u + y * v + f) for u, v, f, a in waves) / 4

    # ---- skulls
    def totem_skull(self, x, y, tall, depth, turn=0.0, nod=0.0, tone=(.62, .57, .48)):
        """The skull on the Totem, from its forehead to its chin `tall` px high."""
        old = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=ART + 'totem/work/skull/skull-tripo.glb')
        new = [o for o in bpy.data.objects if o not in old]
        for o in [o for o in new if o.type == 'MESH']:
            picture = next(l.from_node.image for s in o.material_slots for l in s.material.node_tree.links if l.to_node.type == 'BSDF_PRINCIPLED' and l.to_socket.name == 'Base Color' and l.from_node.type == 'TEX_IMAGE')
            path = bpy.path.abspath(picture.filepath) if picture.filepath else ''
            if not path or not os.path.exists(path):
                path = os.path.join(bpy.app.tempdir, 'totem-skull.png'); picture.filepath_raw = path; picture.file_format = 'PNG'; picture.save()
            me = o.data; me.transform(o.matrix_world)
            me.transform(Matrix.Translation(self.p(x, y, depth)) @ Matrix.Rotation(nod, 4, 'X') @ Matrix.Rotation(turn - math.pi / 2, 4, 'Z') @ Matrix.Scale(tall / 100, 4))
            me.materials.clear(); me.materials.append(self.mat(path, tone, .42, .25, .8, .10)); me.shade_smooth()
            bpy.context.scene.collection.objects.link(bpy.data.objects.new('skull', me))
        for o in new:
            bpy.data.objects.remove(o)

    def ox_skull(self, x, y, size, depth, horns=1.0, lift=.55):
        """The long skull of the Goblin Tower, 1.44 of size high, with great horns of its own."""
        f = np.load(ART + 'hud-panels/work/ox-skull-high.npz')
        v = f['v'] * size / 100
        uv = np.stack([f['v'][:, 0] * .35 + .5, .55 + f['v'][:, 2] * .25], 1)
        o = self.mesh('ox', v + np.array(self.p(x, y, depth)), f['f'], uv, self.bone)
        if horns:
            for e in (-1, 1):
                a = np.array((x + e * size * .22, y - size * .26)); s = size * horns
                t = np.linspace(0, 1, 30)
                q = np.stack([a[0] + e * s * (1.05 * np.sin(t * 1.75)), a[1] + s * (.16 * np.sin(t * 3.1) - lift * 1.5 * t ** 2.3), depth - .05 - .25 * t], 1)
                self.tube(q, size * .125 * np.maximum((1 - t) ** .62, .02) * (1 + .03 * np.cos(t * 40) * (1 - t)), self.horn, 1, 24, along=(.05, .97))
        return o


def sign_picture(seed=5, size=1024):
    """The black sun with a ring of ragged white rays (standard of the Orc Hero), painted with a coarse brush: worn, thin, never round."""
    g = np.random.default_rng(seed)
    y, x = np.mgrid[0:size, 0:size]; x, y = (x + .5) / size * 4 - 2, (y + .5) / size * 4 - 2
    waves = lambda scales, wide=1.0: sum(np.sin(x * g.normal(0, q) + y * g.normal(0, q * wide) + g.uniform(0, 6)) for q in scales) / len(scales) ** .5
    x, y = x + .022 * waves([5, 9, 14]), y + .022 * waves([5, 9, 14])            # the hand
    r, a = np.hypot(x, y), np.arctan2(y, x)
    edge = .012 * waves([24, 36, 55, 80])
    high = np.full(x.shape, .49)
    n = 14
    for i in range(n):                                        # long and short rays, each drawn in one stroke
        c, half, bend = math.tau * i / n + g.uniform(-.10, .10), g.uniform(.15, .20), g.uniform(-.22, .22)
        long = g.uniform(1.0, 1.22) if i % 2 == 0 else g.uniform(.74, .95)
        t = np.clip((r - .44) / (long - .44), 0, 1)
        off = np.abs((a - c - bend * t * .5 + np.pi) % math.tau - np.pi)
        high = np.where((off + edge * 1.5 < half * (1 - t) ** g.uniform(1.0, 1.3)) & (r < long), np.maximum(high, r + .03), high)
    white = r + edge < high
    round_ = .44 + .012 * np.sin(2 * a + 1) + .009 * np.sin(3 * a + 4)
    black = r + edge * .35 < round_
    along = a * 9 + 1.6 * waves([3, 4])                       # the hairs of the brush: along the rays
    hairs = sum(np.sin(along * k + g.uniform(0, 6)) for k in (3.1, 5.3, 8.7, 13.9)) / 4
    patch = waves([4, 6, 9, 14, 20])
    thin = np.clip(.80 + .22 * patch + .42 * hairs * np.clip((r - .4) * 2.2, .3, 1), 0, 1)
    out = np.zeros((size, size, 4), np.float32)
    out[..., :3] = np.where(black[..., None], (.012, .010, .009), (.44, .385, .30))
    out[..., 3] = np.where(black, np.clip(.90 + .12 * patch, .4, .97), np.where(white, thin * .95, 0))
    out[..., 3] = (out[..., 3] + np.roll(out[..., 3], 1, 0) + np.roll(out[..., 3], 1, 1) + np.roll(out[..., 3], (1, 1), (0, 1))) / 4
    im = bpy.data.images.new('sign', size, size, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(out.ravel()); im.update()
    return im


# ---------------------------------------------------------------- the black sun on hides

def sun(s, scene, w, h):
    folds = s.lumps(3, 60, .05)
    OCHRE = ((.54, .44, .33), .80, .5)                        # the hides of the Orchold, brighter than those of the wall
    painted = lambda: s.mat('hide', *OCHRE, sign=sign_picture(), key='sign')
    ochre = lambda: s.mat('hide', *OCHRE, key='ochre')
    back = lambda: s.mat('hide', (.22, .19, .17), .5, .5, key='back')
    def wall(mat=None, size=4.6, sign=None):
        s.sheet(-20, -20, w + 20, h + 20, .05, mat or s.hide, size, 1.5 if sign else 3, folds, sign=sign, offset=(.13, .31))
    def stretched(x, y, half, tall, r, sign):
        """A hide laced into a frame of poles, the sign on it."""
        g = s.rnd(x, y)
        pull = 12 if half > 100 else 7
        def keep(a, b):                                       # drawn to the lacing, slack between
            u, v = (a - x) / half, (b - y) / tall
            edge = lambda along, k: .05 + .05 * np.abs(np.sin(along * k))
            return (np.abs(u) < 1 - edge(b / tall, pull * .9)) & (np.abs(v) < 1 - edge(a / half, pull * .8))
        s.sheet(x - half, y - tall, x + half, y + tall, -.035 if half < 100 else .06, painted(), 5.2, .45 if half < 100 else .6, lambda a, b: folds(a, b) * .6 - .10 * np.clip(1 - ((a - x) / half) ** 2, 0, 1) * np.clip(1 - ((b - y) / tall) ** 2, 0, 1), keep, sign, offset=(.52, .12))
        for e in (-1, 1):
            n = max(4, int(2 * tall / (r * 3.2)))
            for i in range(n):
                b = y - tall + 2 * tall * (i + .5) / n
                s.tube([(x + e * half * .90, b, -.02), (x + e * half * .98, b + r * .3, -.06), (x + e * (half + r * 1.2), b + r * .5, .0)], r * .17, s.rope, 1, 8, along=(0, .6))
            s.pole((x + e * (half + r * .7), h + 40, .02), (x + e * (half + r * .7), y - tall - r * 2.0, .02), r)
        for e in (-1, 1):
            b = y + e * (tall + r * .5)
            if b - r > h or b + r < 0:
                continue
            s.pole((x - half - r * 3.2, b, -.10), (x + half + r * 3.2, b + g.uniform(-2, 2), -.10), r * .92)
            for q in (-1, 1):
                s.cross((x + q * (half + r * .7), b, -.10 - r / 100), r, r * .42)
            n = max(4, int(2 * half / (r * 3.2)))
            for i in range(n):
                a = x - half + 2 * half * (i + .5) / n
                s.tube([(a, y + e * tall * .88, -.04), (a + r * .2, y + e * tall * .97, -.10), (a + r * .4, b + e * r * .6, -.12)], r * .17, s.rope, 1, 8, along=(0, .6))
    if scene == 'slab':
        wall()
    elif scene in ('sheet', 'game-sheet'):                    # before the red wall of the later Orchold
        middle, sides = (577, (157, 1022)) if scene == 'sheet' else (587, (163,))
        s.sheet(-20, -20, w + 20, h + 20, .42, s.mat('mudwall', (.33, .26, .22), .72, .5, key='far'), 4.2, 3, s.lumps(4, 70, .05), offset=(.05, .1))
        stretched(middle, 330, 166, 292, 15, (middle, 186, 140))
        for x in sides:
            s.sheet(x - 118, 70, x + 118, 742, .10, ochre(), 4.6, .7, lambda a, b: folds(a, b) - .06 * np.sin((a - x) / 118 * 5), lambda a, b: b < 700 + 18 * np.sin(a * .09) + 14 * np.sin(a * .21), offset=(.3, .8))
            s.pole((x - 150, 62, -.02), (x + 150, 58, -.02), 13)
            for i in range(7):
                s.lash((x - 105 + 35 * i, 60, -.02), (1, 0), 13, 2, 5)
            s.ox_skull(x, 150, 104, -.12, 1.0)
    elif scene == 'frieze':                                   # a calm hide under the titles; the sign whole, left of them
        s.sheet(-20, -20, w + 20, h + 20, .05, painted(), 5.0, .7, s.lumps(8, 34, .03), sign=(70, 43, 27), offset=(.1, .55))
        s.pole((-10, 7, -.05), (w + 10, 8, -.05), 6)
        for i in range(13):
            s.lash((21 + 43 * i, 7, -.05), (1, 0), 6, 2, 3.2)
    elif scene == 'army':                                     # the cards lie over the rest: the sign has the free corner
        wall(s.mat('hide', (.42, .37, .31), .64, .5, sign=sign_picture(), key='corner'), sign=(324, 39, 29))
    else:                                                     # the sign up at the right: words may stand under it
        x, y, half, tall, r, sign = {'well': (456, 76, 66, 62, 6, (490, 54, 24)), 'hero': (344, 113, 66, 84, 8, (346, 111, 54))}[scene]
        wall()
        s.sheet(x - half - 4, y - tall - 4, x + half + 4, y + tall + 4, .0, back(), 4.6, 4, folds)
        stretched(x, y, half, tall, r, sign)


# ---------------------------------------------------------------- the skull in the red wall

def skull(s, scene, w, h):
    bulge = s.lumps(4, 70, .05)
    def wall(doors, back=.55, size=4.2, offset=(.05, .1)):
        """doors: (x, top, half) of a round doorway, a little wider at its foot."""
        def outside(a, b, more=0):
            ok = np.ones(a.shape, bool)
            for x, top, half in doors:
                y = top + half
                wide = np.where(b < y, np.sqrt(np.maximum(0, half ** 2 - (b - y) ** 2)), half + (b - y) * .05)
                ok &= ~((np.abs(a - x) < wide + more) & (b > top - more))
            return ok
        s.sheet(-20, -20, w + 20, h + 20, 0, s.brick, size, 3 if w > 600 else 2, bulge, outside if doors else None, offset=offset)
        if doors:
            s.sheet(-20, -20, w + 20, h + 20, back, s.mat('mudwall', (.23, .19, .17), .5, .5, key='back'), size * .8, 6, offset=(.4, .3))
        for x, top, half in doors:                            # a thick lip of clay goes round it, and the wall is deep behind it
            y = top + half; t = np.linspace(-math.pi, 0, 40)
            path = [(x - half - (h + 40 - y) * .05, h + 40), *((x + half * math.cos(v), y + half * math.sin(v)) for v in t), (x + half + (h + 40 - y) * .05, h + 40)]
            path = np.array(path); more = []
            for a, b in zip(path, path[1:]):
                n = max(1, int(np.linalg.norm(b - a) / 8)); more += [a + (b - a) * i / n for i in range(n)]
            more = np.array(more + [path[-1]]); g = s.rnd(x, top, half)
            r = half * .115 * (1 + .10 * np.convolve(g.normal(0, 1, len(more) + 6), np.ones(7) / 4, 'valid'))
            s.tube(np.column_stack([more, np.full(len(more), -.01)]), r, s.clay, 1.4, 18)
            for k in range(1, 5):
                s.tube(np.column_stack([more, np.full(len(more), back * k / 4.5)]), half * .10, s.mat('mudwall', (.33, .27, .24), .5, .4, key='deep'), 1.4, 12)
    def crown(x, y, r, n, long, thick, start=math.pi * 1.02, end=math.pi * 1.98, skip=()):
        """Tusks that stand out all round a doorway."""
        for i in range(n):
            if i in skip:
                continue
            a = start + (end - start) * i / (n - 1); g = s.rnd(x, i, n)
            far, up = long * g.uniform(.88, 1.1), -math.cos(a)
            root = (x + r * math.cos(a), y + r * math.sin(a))
            tip = (x + (r + far) * math.cos(a), y + (r + far) * math.sin(a) - far * .18)
            s.tusk(root, tip, thick * g.uniform(.9, 1.1), (up * far * .10 * abs(math.cos(a)), far * .10 * abs(math.cos(a))), (-.02, -.12 - long / 400))
            s.tube([(root[0] - thick * .1 * math.cos(a), root[1] - thick * .1 * math.sin(a), -.01), (root[0] + thick * .5 * math.cos(a), root[1] + thick * .5 * math.sin(a), -.04)], thick * 1.25, s.clay, 1.4, 14)
    if scene == 'slab':
        wall([])
    elif scene in ('sheet', 'game-sheet'):
        middle, sides = (577, (157, 1022)) if scene == 'sheet' else (587, (163,))
        wall([(middle, 96, 150)] + [(x, 250, 92) for x in sides])
        crown(middle, 246, 158, 9, 88, 17)
        for x in sides:
            crown(x, 342, 98, 7, 62, 13)
            s.pole((x, h + 40, .28), (x, 520, .28), 30, s.log)
            s.lash((x, 560, .28), (1e-3, 1), 30, 4, 11)
            s.totem_skull(x, 430, 300, .16)
    elif scene == 'frieze':
        s.sheet(-20, -20, w + 20, h + 20, 0, s.brick, 2.6, 1.5, s.lumps(9, 40, .03), offset=(.2, .4))
        for i in range(14):
            x = 20 + 40 * i
            if abs(x - 279) > 70:
                s.tusk((x, 80), (x + (6 if x > 279 else -6), 14), 9, ((5 if x < 279 else -5), 0), (-.02, -.12))
        for e in (-1, 1):
            s.tusk((279 + e * 30, 60), (279 + e * 92, -4), 12, (e * 16, 12), (-.02, -.2))
        s.totem_skull(279, 40, 104, -.02)
    else:
        x, top, half, tall = {'well': (440, 26, 52, 122), 'hero': (342, 40, 58, 142), 'army': (292, 34, 54, 128)}[scene]
        wall([(x, top, half)], size=3.0)
        crown(x, top + half, half * 1.06, 7, half * .62, half * .13)
        s.totem_skull(x, top + half + tall * .16, tall, .14)


# ---------------------------------------------------------------- the ox skull on the palisade

def palisade(s, scene, w, h):
    def logs(step, top=None, dark=False, x0=-20, x1=None, depth=.1):
        """Logs side by side; top(x): where they end in a point."""
        x = x0
        while x < (w + 20 if x1 is None else x1):
            g = s.rnd(x, step, 3); r = step * g.uniform(.46, .58)
            y = -40 if top is None else top(x + r) + g.uniform(-.25, .25) * step
            s.pole((x + r, h + 40, depth + g.uniform(-.05, .05)), (x + r + g.uniform(-.04, .04) * step, y, depth), r, s.dark if dark else s.log, 0 if top is None else step * 1.25)
            x += 2 * r * .97
    def night():
        s.sheet(-20, -20, w + 20, h + 20, 1.2, s.mat('hide', (.16, .14, .125), .45, .4, key='night'), 4.6, 8, s.lumps(3, 60, .05), offset=(.13, .31))
    def beam(y, r, depth=-.22, knots=(), a=-30, b=None):
        s.pole((a, y, depth), (w + 30 if b is None else b, y - r * .3, depth), r)
        for x in knots:
            s.cross((x, y, depth - r / 100), r * 1.05, r * .40)
    if scene == 'slab':
        logs(46)
    elif scene in ('sheet', 'game-sheet'):
        middle, sides = (577, (157, 1022)) if scene == 'sheet' else (587, (163,))
        night()
        logs(56, lambda x: 150 - 118 * math.exp(-((x - middle) / 190) ** 2) if abs(x - middle) > 0 else 40)
        beam(330, 17, knots=[middle - 214, middle + 214] + [x + e * 110 for x in sides for e in (-1, 1)])
        beam(690, 17, knots=[middle - 200, middle + 200])
        s.ox_skull(middle, 168, 190, -.45, 1.0, .5)
        for x in sides:
            s.ox_skull(x, 380, 150, -.45, .95)
            for e in (-1, 1):
                s.tusk((x + e * 34, 690), (x + e * 84, 545), 19, (e * 16, 26), (-.3, -.5))
    elif scene == 'frieze':
        night()
        logs(25, lambda x: 26 + 12 * min(1, abs(x - 279) / 120) if abs(x - 279) > 66 else 34)
        beam(60, 6.5, knots=[26 + 46 * i for i in range(12) if abs(26 + 46 * i - 279) > 60])
        s.ox_skull(279, 34, 62, -.4, 1.15, .32)
    else:
        x, step, size, y = {'well': (444, 27, 70, 68), 'hero': (350, 31, 84, 94), 'army': (298, 29, 74, 86)}[scene]
        night()
        logs(step, lambda a: 26 + 10 * min(1, abs(a - x) / 60))
        beam(y + size * .26, step * .26, knots=[x - size * 1.0, x + size * 1.0])
        s.ox_skull(x, y, size, -.42, .80, .62)


# ---------------------------------------------------------------- frame and plaque

def frame(s, motif, w, h):
    """Two raw poles cross at each corner and are tied there; the sides are plain, for they are stretched."""
    r, at = 6.4, 8.0
    m = s.dark if motif != 'skull' else s.iron
    if motif == 'skull':                                      # flat robbed iron with rivets, a tusk tip in each corner
        for a, b in (((-9, at), (w + 9, at)), ((-9, h - at), (w + 9, h - at)), ((at, -9), (at, h + 9)), ((w - at, -9), (w - at, h + 9))):
            horizontal = a[1] == b[1]
            q = [(max(1, min(w - 1, a[0])), a[1]), (max(1, min(w - 1, b[0])), b[1])] if horizontal else [(a[0], 1), (b[0], h - 1)]
            for off, rr in ((-3.2, 2.0), (0, 2.8), (3.2, 2.0)):
                s.tube([(q[0][0] + (0 if horizontal else off), q[0][1] + (off if horizontal else 0), 0), (q[1][0] + (0 if horizontal else off), q[1][1] + (off if horizontal else 0), 0)], rr, s.iron, 1.4, 12)
        for ex in (0, 1):
            for ey in (0, 1):
                q = lambda a, b: (w - a if ex else a, h - b if ey else b)
                s.tusk(q(5, 33), q(33, 5), 5.6, ((-6.5 if not ex else 6.5), (-6.5 if not ey else 6.5)), (-.10, -.14))
                for a, b in ((8, 8), (8, 36), (36, 8)):
                    s.tube([(*q(a, b), -.03), (*q(a, b), -.13)], [4.2, 2.6], s.iron, 1, 14)
        return
    for e in (at, h - at):
        s.pole((1, e, 0), (w - 1, e, 0), r, m, lean=0)
    for e in (at, w - at):
        s.pole((e, h - 1, -.03), (e, 1, -.03), r, m, lean=0)
    for x in (at + 1.5, w - at - 1.5):
        for y in (at + 1.5, h - at - 1.5):
            s.cross((x, y, -.10), 7.6, 3.4)
            s.lash((x + (15 if x < w / 2 else -15), y - (1.5 if y < h / 2 else -1.5), 0), (1, 0), r, 3, 3.2, .05)
            s.lash((x - (1.5 if x < w / 2 else -1.5), y + (15 if y < h / 2 else -15), -.03), (0, 1), r, 3, 3.2, .05)


def plaque(s, w, h):
    """A plate of old bone with worn ends, tied at both; dark letters go on it."""
    g = s.rnd(w, h, 1); n, k = 120, 24
    xs = np.linspace(4, w - 4, n); wide = 16.5 * np.minimum(1, (np.minimum(xs - 2, w - 2 - xs) / 15) ** .45) + np.convolve(g.normal(0, 1, n + 8), np.ones(9) / 9, 'valid') * 1.2
    points, uv = [], []
    for x, r in zip(xs, wide):
        for v in np.linspace(-1, 1, k):
            points.append(s.p(x, h / 2 + v * r, -.09 * (1 - abs(v) ** 3))); uv.append((x / w * 2.4, .80 + v * .14))
    faces = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)]
    s.mesh('plate', points, faces, uv, s.mat('horn', (.92, .82, .64), .72, .3, .7, key='plate'))
    for x in (22, w - 22):
        s.lash((x, h / 2, .0), (1, .02), 15, 3, 4.4, .06)


def draw(motif, scene, w, h):
    s = Relief(w, h)
    if scene == 'frame':
        frame(s, motif, w, h)
    elif scene == 'plaque':
        plaque(s, w, h)
    else:
        {'sun': sun, 'skull': skull, 'palisade': palisade}[motif](s, scene, w, h)
