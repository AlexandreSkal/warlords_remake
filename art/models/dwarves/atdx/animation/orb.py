"""The orb of lightning that ends the Titan, for the film of Burst (T565): what the effect in Unreal has to look like.

blender -b <titan-clips.blend> -P orb.py -- <out dir> <az,el> scene|light [frames=20,28] [size=720]
Two passes, joined by orb_film.py: `scene`, the unit, the pieces and the light the orb throws on them; `light`, only what glows, hidden by what stands before it.
Metres. All of it hangs on frames of the clip: orb (it lights up), burst.
"""
import json, math, os, random, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector as V, noise
out, view, mode, *rest = sys.argv[sys.argv.index('--') + 1:]; opt = dict(a.split('=') for a in rest); s = bpy.context.scene; rig, body = bpy.data.objects['Armature'], bpy.data.objects['Titan']
info = json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), 'clips.json')))['Burst']; ORB, BURST, LAST = info['events']['orb'], info['events']['burst'], info['frames'][1]
rig.animation_data.action = bpy.data.actions['Burst']; LIT = mode == 'light'; clamp = lambda x, a=0., b=1.: max(a, min(b, x)); ease = lambda x: clamp(x) ** 2 * (3 - 2 * clamp(x))
s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x = s.render.resolution_y = int(opt.get('size', 720)); s.eevee.taa_render_samples = 12; s.view_settings.view_transform = 'Raw' if LIT else 'Standard'
WIDE = 9.0; MID = V((0, 0, 2.45))


def glow(name, colour, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*colour, 1); e.inputs[1].default_value = strength; o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0], o.inputs[0]); return m
def lit(name, colour, rough=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*colour, 1); b.inputs['Roughness'].default_value = rough; return m


BLACK = glow('black', (0, 0, 0), 0); CORE, ARC, FAINT = glow('core', (.80, .93, 1.), 1), glow('arc', (.16, .50, 1.), .95), glow('faint', (.16, .14, .85), .6)
def plasma(name, colour, cull):
    """Light without a hard edge. Returns the material and its knobs: rim, veins and middle, how strong each is, and time, which moves the veins."""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); m.surface_render_method = 'BLENDED'; m.use_backface_culling = cull; new = t.nodes.new; join = lambda a, b: t.links.new(a, b)
    def math_(op, a, b=None, clampit=False):
        n = new('ShaderNodeMath'); n.operation = op; n.use_clamp = clampit
        for i, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: join(x, n.inputs[i])
        return n.outputs[0]
    knobs = {k: new('ShaderNodeValue') for k in ('rim', 'veins', 'middle', 'time')}; face = new('ShaderNodeLayerWeight'); face.inputs[0].default_value = .5; edge = face.outputs['Facing']
    geo = new('ShaderNodeNewGeometry'); veins = []
    for size, power in ((1.5, 13), (3.4, 9)):                                     # veins are the thin places where a noise crosses its middle: a web, not a cloud
        n = new('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; join(geo.outputs['Normal'], n.inputs['Vector']); join(knobs['time'].outputs[0], n.inputs['W']); n.inputs['Scale'].default_value = size; n.inputs['Detail'].default_value = 3.5; n.inputs['Distortion'].default_value = 1.1
        veins.append(math_('POWER', math_('SUBTRACT', 1, math_('ABSOLUTE', math_('MULTIPLY', math_('SUBTRACT', n.outputs[0], .5), 4), None), True), power))
    web = math_('ADD', veins[0], math_('MULTIPLY', veins[1], .55)); fall = math_('POWER', math_('SUBTRACT', 1, edge), 1.7)
    total = math_('ADD', math_('ADD', math_('MULTIPLY', math_('POWER', edge, 3.2), knobs['rim'].outputs[0]), math_('MULTIPLY', web, knobs['veins'].outputs[0])), math_('MULTIPLY', fall, knobs['middle'].outputs[0]), True)
    ramp = new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (*colour, 1); ramp.color_ramp.elements[1].color = (.85, .95, 1, 1); ramp.color_ramp.elements[0].position = .25; ramp.color_ramp.elements[1].position = .95; join(total, ramp.inputs[0])
    emit = new('ShaderNodeEmission'); join(ramp.outputs[0], emit.inputs[0]); clear = new('ShaderNodeBsdfTransparent'); mix = new('ShaderNodeMixShader'); join(total, mix.inputs[0]); join(clear.outputs[0], mix.inputs[1]); join(emit.outputs[0], mix.inputs[2]); o = new('ShaderNodeOutputMaterial'); join(mix.outputs[0], o.inputs[0])
    def turn(**k): [setattr(knobs[n].outputs[0], 'default_value', v) for n, v in k.items()]
    return m, turn


SKIN, skin = plasma('skin', (.05, .26, 1.), True); HOT, hot = plasma('hot', (.10, .40, 1.), True)

w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0, 0, 0, 1) if LIT else (.42, .47, .45, 1); bg.inputs[1].default_value = 0 if LIT else .75
bpy.ops.mesh.primitive_plane_add(size=90); ground = bpy.context.object; EARTH = lit('ground', (.16, .19, .13)); ground.data.materials.append(BLACK if LIT else EARTH)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 0 if LIT else 2.2; sun.rotation_euler = (math.radians(45), 0, math.radians(35))
lamp = bpy.data.objects.new('lamp', bpy.data.lights.new('lamp', 'POINT')); s.collection.objects.link(lamp); lamp.data.color = (.35, .62, 1.); lamp.data.shadow_soft_size = .5
if not LIT:                                                                       # burnt ground: black in the middle, thrown out in rays
    t = EARTH.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); at = t.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'burnt'; MARK = lit('mark', (.012, .011, .013)); t = MARK.node_tree; MARK.surface_render_method = 'BLENDED'; at = t.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'burnt'
    t.links.new(at.outputs['Color'], next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Alpha']); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=150, y_segments=150, size=4.2); me = bpy.data.meshes.new('mark'); bm.to_mesh(me); bm.free(); col = me.color_attributes.new('burnt', 'FLOAT_COLOR', 'POINT')
    for i, v in enumerate(me.vertices):
        r = v.co.length; a = math.atan2(v.co.y, v.co.x); ray = noise.noise(V((math.cos(a) * 5, math.sin(a) * 5, 3))) * .9 + noise.noise(v.co * 2.2) * .35; k = clamp((2.35 + ray * 1.5 - r) / 1.5) ** 1.3 * .93; col.data[i].color = (k, k, k, 1)
    mark = bpy.data.objects.new('mark', me); s.collection.objects.link(mark); me.materials.append(MARK); mark.location.z = .006
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; c.data.type = 'ORTHO'; c.data.ortho_scale = WIDE; az, el = (math.radians(float(x)) for x in view.split(',')); eye = V((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); c.location = MID + eye * 25; c.rotation_euler = (-eye).to_track_quat('-Z', 'Y').to_euler()

# ---------------------------------------------------------------- what is left of the throne: pieces of the model itself, wood and iron only; no man comes apart (owner, 2026-12-24)
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent.parent / 'rig')]
from titan import PARTS
s.frame_set(BURST); shown = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); part = [d.value for d in body.data.attributes['part'].data]; rnd = random.Random(11); bits = []
stiff = {PARTS.index(k) for k in ('throne', 'pole_l', 'pole_r', 'standard', 'hammer', 'helmet', 'shield_fl', 'shield_fr', 'shield_rl', 'shield_rr')}; bm = bmesh.new(); bm.from_mesh(shown); bmesh.ops.delete(bm, geom=[v for v in bm.verts if part[v.index] not in stiff], context='VERTS'); pile = [bm]
for size in (1.4, .8, .5):                                                       # every piece longer than this is cut across its longest side, a little crooked
    done = []
    while pile:
        q = pile.pop(); co = np.array([v.co for v in q.verts])
        if len(co) < 4: q.free(); continue
        span = np.ptp(co, axis=0)
        if span.max() < size: done.append(q); continue
        n = V([1. if i == span.argmax() else rnd.uniform(-.45, .45) for i in range(3)]).normalized(); at = V((co.min(0) + co.max(0)) / 2) + n * rnd.uniform(-.12, .12) * float(span.max())
        for side in (1, -1): h = q.copy(); bmesh.ops.bisect_plane(h, geom=[*h.verts, *h.edges, *h.faces], plane_co=at, plane_no=n * side, clear_outer=True); pile.append(h)
        q.free()
    pile = done
CHAR = body.data.materials[0].copy()                                                 # the same wood and iron, burnt
t = CHAR.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); link = b.inputs['Base Color'].links[0]; dark = t.nodes.new('ShaderNodeMix'); dark.data_type = 'RGBA'; dark.blend_type = 'MULTIPLY'; dark.inputs[0].default_value = 1; a, k = [i for i in dark.inputs if i.type == 'RGBA'][:2]; k.default_value = (.30, .27, .27, 1)
t.links.new(link.from_socket, a); t.links.new(next(x for x in dark.outputs if x.type == 'RGBA'), b.inputs['Base Color'])
HEART = V((0, -.05, 2.75)) + V((0, 0, .40))
for i, q in enumerate(pile):
    co = V(np.mean([v.co for v in q.verts], axis=0)); bmesh.ops.translate(q, verts=q.verts, vec=-co); me = bpy.data.meshes.new(f'bit{i}'); q.to_mesh(me); q.free(); me.materials.append(BLACK if LIT else CHAR); o = bpy.data.objects.new(f'bit{i}', me); s.collection.objects.link(o)
    if rnd.random() < .5: bpy.data.objects.remove(o); continue                    # half of it is burnt to nothing
    way = (co - HEART); way = (way.normalized() + V([rnd.uniform(-.45, .45) for _ in range(3)])).normalized(); bits.append((o, co, V((way.x * rnd.uniform(3, 10), way.y * rnd.uniform(3, 10), way.z * 3 + rnd.uniform(-1, 5))), V([rnd.uniform(-1, 1) for _ in range(3)]).normalized(), rnd.uniform(4, 15)))
if LIT: body.data.materials.clear(); body.data.materials.append(BLACK)


# ---------------------------------------------------------------- lightning
def jag(r, a, b, rough, deep):
    """A broken line from a to b."""
    pts = [a, b]
    for _ in range(deep):
        new = [pts[0]]
        for p, q in zip(pts, pts[1:]): d = q - p; side = V([r.gauss(0, 1) for _ in range(3)]); side -= d.normalized() * side.dot(d.normalized()) if d.length else side * 0; new += [(p + q) / 2 + side * d.length * rough, q]
        pts = new
    return pts


class Glow:
    """All that shines on one frame, as thin tubes in one mesh."""
    def __init__(self): self.bm = bmesh.new()
    def line(self, pts, wide, mat, thin=.25):
        n = len(pts); rings = []
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized(); x = d.cross(eye); x = x.normalized() if x.length > 1e-4 else V((1, 0, 0)); y = d.cross(x); r = wide * (1 - (1 - thin) * i / max(n - 1, 1)); rings.append([self.bm.verts.new(p + (x * math.cos(a) + y * math.sin(a)) * r) for a in (0, 1.571, 3.142, 4.712)])
        for u, v in zip(rings, rings[1:]):
            for k in range(4): self.bm.faces.new((u[k], u[(k + 1) % 4], v[(k + 1) % 4], v[k])).material_index = mat
    def bolt(self, r, a, b, wide, rough=.17, deep=5, twigs=3, wrap=None):
        """Blue with a white heart; twigs leave it forward. wrap: lays the points on a ball (middle, radius)."""
        fit = (lambda p: p) if not wrap else (lambda p: wrap[0] + (p - wrap[0]).normalized() * wrap[1]); pts = [fit(p) for p in jag(r, a, b, rough, deep)]; self.line(pts, wide, 1); self.line([p + eye * wide * 1.5 for p in pts], wide * .42, 0)
        for _ in range(twigs): i = r.randrange(2, len(pts) - 4); d = pts[i + 3] - pts[i]; far = (b - a).length * r.uniform(.12, .32); end = pts[i] + (d.normalized() + V([r.gauss(0, .55) for _ in range(3)])).normalized() * far; self.line([fit(p) for p in jag(r, pts[i], end, .2, 3)], wide * .42, 1 if r.random() < .6 else 2, .1)
    def ball(self, at, radius): self.add(at, radius, 4)
    def skin(self, at, radius): self.add(at, radius, 3)
    def add(self, at, radius, mat):
        n = len(self.bm.faces); bmesh.ops.create_icosphere(self.bm, subdivisions=4, radius=radius, matrix=Matrix.Translation(at)); self.bm.faces.ensure_lookup_table()
        for f in self.bm.faces[n:]: f.material_index = mat; f.smooth = True
    def show(self):
        me = bpy.data.meshes.new('glow'); self.bm.to_mesh(me); self.bm.free(); [me.materials.append(m) for m in (CORE, ARC, FAINT, SKIN, HOT)]; o = bpy.data.objects.new('glow', me); s.collection.objects.link(o); return o


def on_ball(r, low=-1.): z = r.uniform(low, 1); a = r.uniform(0, math.tau); q = math.sqrt(1 - z * z); return V((q * math.cos(a), q * math.sin(a), z))
def heart(f): m = rig.pose.bones['body'].matrix; return m @ V((0, -.05, 1.33)) if f <= BURST else HEART
sparks = [(on_ball(rnd, -.35), rnd.uniform(4, 13), rnd.uniform(.35, .85), rnd.uniform(.008, .022)) for _ in range(170)]
rays = [(math.tau * (i + rnd.uniform(-.35, .35)) / 13, rnd.uniform(2.6, 4.6)) for i in range(13)]


def radius(f):
    """Grows round the king, trembles, draws in for two frames, then runs out."""
    if f < ORB: return 0
    if f <= BURST - 3: return .25 + 1.60 * ease((f - ORB) / (BURST - 3 - ORB)) + .035 * math.sin(f * 2.3)
    if f <= BURST: return (1.45, .95, .75)[f - BURST + 2]
    return 4.3 * (1 - math.exp(-(f - BURST) / 1.9))


def lights(f):
    r = random.Random(f // 2 * 31 + 5); g = Glow(); at, big = heart(f), radius(f); age = f - BURST; skin(rim=0, veins=0, middle=0, time=f * .11); hot(rim=0, veins=.6, middle=1.0, time=f * .3)
    if f < ORB: return g.show()
    if age <= 0:
        k = clamp((f - ORB) / (BURST - ORB)); skin(rim=.45 + .35 * k, veins=.55 + .45 * k, middle=.05 + .22 * k); g.skin(at, big); g.ball(at + eye * big * .4, big * (.30 + .28 * k) if age < -2 else big * (.75, 1.0, 1.35)[age + 2])
        for _ in range(int(9 + 20 * k)):                                          # crawls on the orb, and runs from its heart to the skin
            a = on_ball(r); b = (a + on_ball(r) * r.uniform(.7, 1.3)).normalized(); g.bolt(r, at + a * big, at + b * big, .010 + .012 * k, .13, 4, 2, (at, big * r.uniform(1, 1.05)))
        for _ in range(int(3 + 6 * k)): g.bolt(r, at, at + on_ball(r) * big, .010 + .010 * k, .15, 4, 1)
        m = rig.pose.bones['body'].matrix; ends = [m @ V(p) for p in ((0, .71, 4.1), (.86, .70, 3.83), (-.86, .70, 3.83), (.62, .75, 2.1), (-.62, .75, 2.1), (.9, -1.55, 0), (-.9, -1.55, 0))]          # iron draws it: standard, bar, horns, spikes of the poles
        for e in r.sample(ends, min(int(1 + 4 * k), 5)): g.bolt(r, at + (e - at).normalized() * big, e, .011 + .008 * k, .14, 4, 2)
        if k > .3:
            for _ in range(int(1 + 5 * k)): a = r.uniform(0, math.tau); d = r.uniform(1.3, 2.7); e = V((math.cos(a) * d, math.sin(a) * d, .02)); g.bolt(r, at + (e - at).normalized() * big, e, .013 + .013 * k, .16, 5, 4)
    else:
        fade = clamp(1 - age / 9)
        if age <= 4: hot(rim=0, veins=.9, middle=(2.2, .75, .32, .12)[age - 1]); g.ball(HEART + eye * 1.5, (3.0, 2.7, 2.3, 1.9)[age - 1])
        if age <= 4:                                                              # each bearer goes in a flash of his own
            for x in (1.085, -1.085):
                for y in (-.75, 1.0): q = V((x, y, .8)); g.ball(q + eye * .8, (1.15, .95, .7, .4)[age - 1]); [g.bolt(r, HEART, q + on_ball(r) * .5, .034, .14, 5, 3) for _ in range(2 if age < 4 else 1)]
        if age <= 9:
            skin(rim=.35 * fade ** 2, veins=1.1 * fade ** 1.4, middle=.10 * fade ** 3); g.skin(HEART, big)
            for _ in range(int(30 * fade)): a = on_ball(r, -.8); b = (a + on_ball(r) * r.uniform(.5, 1.0)).normalized(); g.bolt(r, HEART + a * big, HEART + b * big, .030 * fade, .13, 4, 2, (HEART, big))
        if age <= 6:
            for a, d in rays: e = V((math.cos(a), math.sin(a), 0)) * d * clamp(.45 + age * .2); e.z = .03; g.bolt(r, HEART * .6 if age > 2 else HEART, e, .042 * clamp(1.15 - age / 7), .13, 5, 4)
            for _ in range(int(12 * clamp(1.2 - age / 6))): g.bolt(r, HEART, HEART + on_ball(r, 0) * big * r.uniform(.8, 1.2), .032 * clamp(1.15 - age / 7), .14, 5, 4)
        if age <= 8:                                                              # a ring runs over the ground
            n, q = 72, 1.0 + 4.0 * (1 - math.exp(-age / 3)); ring = [V((math.cos(math.tau * i / n), math.sin(math.tau * i / n), 0)) * (q + r.gauss(0, .05)) + V((0, 0, .05 + abs(r.gauss(0, .05)))) for i in range(n)]; g.line(ring + ring[:1], .035 * fade, 1, 1); g.line(ring + ring[:1], .013 * fade, 0, 1)
        if 2 < age < 20:                                                          # what is left creeps over the burnt ground
            left = clamp(1 - (age - 2) / 18)
            for _ in range(int(13 * left + r.random())): a, d = r.uniform(0, math.tau), 2.6 * r.random() ** .6; p = V((math.cos(a) * d, math.sin(a) * d, .04)); a += r.gauss(0, 1.2); q = p + V((math.cos(a), math.sin(a), 0)) * r.uniform(.4, 1.3); g.bolt(r, p, q, .011 + .012 * left, .16, 4, 2)
    if age >= 0:
        for way, speed, life, wide in sparks:
            x = age / 24
            if x > life: continue
            where = lambda x: HEART + way * speed * (1 - math.exp(-2.2 * x)) / 2.2 + V((0, 0, -4.2 * x * x)); p, q = where(x), where(max(x - .045, 0))
            if p.z > 0: g.line([p, (p + q) / 2, q], wide * (1 - x / life * .6), 0 if x < life * .35 else 1 if x < life * .7 else 2, .1)
    return g.show()


wisps = []
if not LIT:                                                                       # thin smoke off the burnt ground, only at the end
    SMOKE = bpy.data.materials.new('smoke'); SMOKE.use_nodes = True; SMOKE.surface_render_method = 'BLENDED'; t = SMOKE.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.17, .18, .21, 1); b.inputs['Roughness'].default_value = 1
    cov = t.nodes.new('ShaderNodeVertexColor'); cov.layer_name = 'cover'; own = t.nodes.new('ShaderNodeObjectInfo'); mul = t.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; t.links.new(cov.outputs['Color'], mul.inputs[0]); t.links.new(own.outputs['Alpha'], mul.inputs[1]); t.links.new(mul.outputs[0], b.inputs['Alpha'])
    for i in range(18):
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=36, y_segments=36, size=1); me = bpy.data.meshes.new('wisp'); bm.to_mesh(me); bm.free(); col = me.color_attributes.new('cover', 'FLOAT_COLOR', 'POINT')
        for n, v in enumerate(me.vertices): q = v.co + V((0, 0, i * 7)); k = clamp(1 - v.co.length) ** 1.1 * clamp(.5 + 1.5 * noise.fractal(q * 1.7 + V((noise.noise(q * 1.3), noise.noise(q * 1.3 + V((9, 0, 0))), 0)) * .9, 1, 2, 4)); col.data[n].color = (k, k, k, 1)
        me.materials.append(SMOKE); o = bpy.data.objects.new('wisp', me); s.collection.objects.link(o); o.visible_shadow = False; a, d = rnd.uniform(0, math.tau), 2.1 * rnd.random() ** .6; wisps.append((o, V((math.cos(a) * d, math.sin(a) * d, .25)), rnd.uniform(.6, 1.5), rnd.uniform(.5, 1.2), rnd.uniform(0, 5)))
frames = [int(x) for x in opt['frames'].split(',')] if 'frames' in opt else range(1, LAST + 1); to = os.path.join(os.path.abspath(out), f"Burst_{view.replace(',', '_')}_{mode}"); os.makedirs(to, exist_ok=True)
for f in frames:
    s.frame_set(f); body.hide_render = f > BURST; age = f - BURST; r = random.Random(f // 2)
    for o, at, v, axis, spin in bits:
        o.hide_render = age < 1; x = max(age, 0) / 24; p = at + v * x + V((0, 0, -8 * x * x)); low = .07
        if p.z < low: hit = (v.z + math.sqrt(v.z ** 2 + 32 * max(at.z - low, 0))) / 16; q = x - hit; slow = (1 - math.exp(-5 * q)) / 5 * .5; p = V((at.x + v.x * (hit + slow), at.y + v.y * (hit + slow), low + max(0, .22 * math.sin(min(q * 9, math.pi))))); x = hit + slow
        o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(spin * x, 4, axis)
    for o, at, rise, wide, late in wisps: x = (age - 2 - late) / 24; o.hide_render = x <= 0; q = max(x, 0); o.color = (1, 1, 1, .62 * clamp(q * 5) * clamp(1.5 - q * 1.15)); o.matrix_world = Matrix.Translation(at + V((.2 * q, 0, rise * q))) @ eye.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Scale(wide * (.7 + .9 * q), 4)
    if LIT: g = lights(f)
    else:
        mark.hide_render = age < 1; k = clamp((f - ORB) / (BURST - ORB)); flick = .75 + .5 * r.random(); lamp.location = heart(f) + eye * .9 + V((0, 0, .1)) if age <= 0 else V((0, 0, 1.6)); lamp.data.energy = 0 if f < ORB else (150 + 1500 * k) * flick if age <= 0 else 5000 * math.exp(-age / 2.6) + 260 * clamp(1 - age / 18) * flick
    s.render.filepath = f'{to}/{f:03d}.png'; bpy.ops.render.render(write_still=True)
    if LIT: bpy.data.objects.remove(g)
