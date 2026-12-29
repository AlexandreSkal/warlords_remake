"""The bow of the Squire as a solid, with its string and one arrow (T607).

    blender -b --factory-startup --python-exit-code 1 -P make_bow.py -- <out dir>

Metres, 1.26 m tall, origin where the hand holds it, one end up (+Z), its back to the enemy (+X), the string behind (-X).
Short bow curved back at the ends, red-brown wood, pale windings, dark grip. The arrow lies along +X through the string, its nock on it.
Writes bow-high.glb, bow-light.glb/.blend and front, left, back, right .png.
"""
import math, os, runpy, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../../dwarves/dwarf-infantry/light'))
from bake import bake_from_high, export

out = sys.argv[sys.argv.index('--') + 1]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
TALL, BRACE, ARROW, SHELF = 1.26, .165, .60, .070                # SHELF: how far above the hand the arrow lies
# middle line of the upper limb (x ahead, z up), half thickness along x and across
LIMB = [(.000, .00, .0165, .0155), (.004, .075, .0160, .0150), (.014, .15, .0135, .0170), (.022, .25, .0115, .0175), (.012, .36, .0100, .0165), (-.030, .46, .0090, .0145), (-.088, .535, .0085, .0120), (-.118, .580, .0085, .0100), (-.112, .612, .0085, .0095), (-.082, .630, .0060, .0070)]
NOCK = 7                                                          # row where the string is tied
WOOD, CORD, GRIP, STRING, IRON, FEATHER = (0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 1), (1, 0, 1)


def curve(rows, n):
    a = np.array(rows, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a[:, :2], axis=0), axis=1))]; from_ = np.linspace(0, t[-1], n); m = np.gradient(a, t, axis=0); r = []
    for x in from_:
        i = min(np.searchsorted(t, x, 'right') - 1, len(t) - 2); h = t[i + 1] - t[i]; u = (x - t[i]) / h
        r.append((1 + 2 * u) * (1 - u) ** 2 * a[i] + u * (1 - u) ** 2 * h * m[i] + u * u * (3 - 2 * u) * a[i + 1] + u * u * (u - 1) * h * m[i + 1])
    return np.array(r)


def build(name, fine):
    bm = bmesh.new(); col = bm.loops.layers.float_color.new('mark'); kind = bm.verts.layers.int.new('kind')
    def tube(points, radii, sides, mark, k, caps=True):
        """points along a line in the plane y = 0; radii = (in the plane, across)."""
        p = np.array(points, float); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; rows = []
        for (x, z), (dx, dz), (a, b) in zip(p, d, radii):
            row = [bm.verts.new((x + dz * a * math.cos(t), b * math.sin(t), z - dx * a * math.cos(t))) for t in (2 * math.pi * (i + .5) / sides for i in range(sides))]
            for v in row: v[kind] = k
            rows.append(row)
        fs = [bm.faces.new((a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i])) for a, b in zip(rows, rows[1:]) for i in range(sides)]
        if caps: fs += [bm.faces.new(rows[0]), bm.faces.new(rows[-1])]
        for f in fs:
            for l in f.loops: l[col] = (*mark, 1)
        return rows
    limb = curve(LIMB, 40) if fine else np.array(LIMB); whole = np.vstack([limb[:0:-1] * (1, -1, 1, 1), limb]); sides = 20 if fine else 6
    tube(whole[:, :2], whole[:, 2:], sides, WOOD, 0)
    grip = [(0, z) for z in np.linspace(-.062, .062, 14 if fine else 2)]; tube(grip, [(.0200, .0190)] * len(grip), sides, GRIP, 0)
    for s in (1, -1):                                             # windings
        for a, b in ((.085, .118), (.505, .535)):
            line = curve(LIMB, 1500); at = line[(line[:, 1] > a) & (line[:, 1] < b)]; at = at[np.linspace(0, len(at) - 1, 14 if fine else 2).astype(int)]
            r = [(q[2] + .0030 + (.0010 * math.sin(i * 2.6) if fine else 0), q[3] + .0030) for i, q in enumerate(at)]; tube([(q[0], s * q[1]) for q in at], r, sides, CORD, 0)
    top = LIMB[NOCK]; t = .0030 if fine else .0036; ends = [(top[0] - .006, -top[1]), (-BRACE, SHELF), (top[0] - .006, top[1])]
    ring = tube(ends, [(t, t)] * 3, 10 if fine else 3, STRING, 1)
    for v in ring[1]: v[kind] = 2
    # the arrow: shaft, head, two crossed feathers
    x0 = -BRACE; x1 = x0 + ARROW
    tube([(x0, SHELF), (x1 - .05, SHELF)], [(.0042, .0042)] * 2, 10 if fine else 4, WOOD, 3); tube([(x1 - .055, SHELF), (x1 - .035, SHELF), (x1, SHELF)], [(.006, .006), (.013, .005), (.0008, .0008)], 12 if fine else 4, IRON, 3)
    for y, z in ((1, 0), (0, 1)):
        for s in (1, -1):
            vs = [bm.verts.new((x, s * y * r, SHELF + s * z * r)) for x, r in ((x0 + .02, .004), (x0 + .005, .021), (x0 + .085, .021), (x0 + .125, .004))]
            for v in vs: v[kind] = 3
            for l in bm.faces.new(vs).loops: l[col] = (*FEATHER, 1)
    solid = [f for f in bm.faces if len(f.verts) != 4 or f.verts[0][kind] != 3 or f.loops[0][col][2] == 0]; bmesh.ops.recalc_face_normals(bm, faces=solid)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(40)); return o


def material(o):
    m = bpy.data.materials.new('bow'); m.use_nodes = True; o.data.materials.append(m); nt = m.node_tree; N, L = nt.nodes, nt.links; b = next(x for x in N if x.type == 'BSDF_PRINCIPLED'); co = N.new('ShaderNodeTexCoord').outputs['Object']
    def noise(scale, stretch):
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; L.new(co, mp.inputs[0]); t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 6; L.new(mp.outputs[0], t.inputs['Vector']); return t.outputs[0]
    def ramp(f, a, c):
        r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .32, .70; r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*a, 1), (*c, 1); L.new(f, r.inputs[0]); return r.outputs[0]
    at = N.new('ShaderNodeVertexColor'); at.layer_name = 'mark'; grain = noise(24, (5, 5, .5)); fine = noise(60, (1, 1, 1)); looks = {WOOD: ramp(grain, (.095, .032, .012), (.260, .105, .040)), CORD: ramp(fine, (.30, .22, .13), (.52, .42, .28)), GRIP: ramp(fine, (.045, .024, .014), (.110, .062, .036)), STRING: ramp(fine, (.50, .45, .36), (.66, .60, .50)), IRON: ramp(fine, (.16, .16, .16), (.40, .40, .39)), FEATHER: ramp(fine, (.52, .46, .36), (.74, .68, .57))}
    last = None
    for mark, look in looks.items():
        d = N.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; L.new(at.outputs[0], d.inputs[0]); d.inputs[1].default_value = mark; near = N.new('ShaderNodeMath'); near.operation = 'LESS_THAN'; near.inputs[1].default_value = .5; L.new(d.outputs['Value'], near.inputs[0])
        if last is None: last = look; continue
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(near.outputs[0], x.inputs[0]); i = [k for k in x.inputs if k.type == 'RGBA']; L.new(last, i[0]); L.new(look, i[1]); last = next(k for k in x.outputs if k.type == 'RGBA')
    L.new(last, b.inputs['Base Color']); b.inputs['Metallic'].default_value = 0
    r = N.new('ShaderNodeMapRange'); L.new(grain, r.inputs[0]); r.inputs[3].default_value, r.inputs[4].default_value = .55, .80; L.new(r.outputs[0], b.inputs['Roughness'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .3; bump.inputs['Distance'].default_value = .001; L.new(grain, bump.inputs['Height']); L.new(bump.outputs[0], b.inputs['Normal'])


high = build('bow_high', True); material(high)
bpy.ops.object.select_all(action='DESELECT'); high.select_set(True); bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'bow-high.glb'), use_selection=True, export_format='GLB')
s = bpy.context.scene; s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 16; s.render.resolution_x = s.render.resolution_y = 2048; s.view_settings.view_transform = 'Standard'
s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; bg = next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 1.15
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = TALL / .9
for name, way in (('front', (1, 0, 0)), ('left', (0, 1, 0)), ('back', (-1, 0, 0)), ('right', (0, -1, 0))):
    w = Vector(way); cam.location = w * 5 + Vector((.05 if abs(way[1]) else 0, 0, 0)); cam.rotation_euler = (-w).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = os.path.join(out, name + '.png'); bpy.ops.render.render(write_still=True)
low = build('bow_light', False); bm = bmesh.new(); bm.from_mesh(low.data); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(low.data); bm.free()
while low.data.color_attributes: low.data.color_attributes.remove(low.data.color_attributes[0])
bake_from_high(high, low, out, 1024, .010, .03, angle=40); export(low, high, out, 'bow-light')
print('BOW', sum(len(p.vertices) - 2 for p in low.data.polygons), 'triangles')
