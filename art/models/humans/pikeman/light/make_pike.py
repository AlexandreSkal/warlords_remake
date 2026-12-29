"""The pike of the Pikeman as a solid: high detail, light and its four sides (T607).

    blender -b --factory-startup --python-exit-code 1 -P make_pike.py -- <out dir>

Metres, 2.60 m long, the blade up (+Z), its flat side to +X, origin at the foot. Ash shaft 4 cm thick, long leaf blade
with a ridge, socket, two langets with rivets, iron foot. Writes pike-high.glb, pike-light.glb/.blend and front, left,
back, right .png. Both pieces come from the same measures, so the bake fits.
"""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../dwarves/dwarf-infantry/light'))
from bake import bake_from_high, export

out = sys.argv[sys.argv.index('--') + 1]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); LONG, FOOT, NECK, TIP = 2.60, .09, 2.13, 2.60
# half width of the blade along its height, from the end of the socket
LEAF = [(2.235, .013), (2.262, .030), (2.30, .043), (2.34, .047), (2.40, .041), (2.47, .029), (2.54, .014), (TIP, .0015)]


def ring(bm, z, r, n, wobble=0):
    return [bm.verts.new(((r + wobble * math.sin(3 * a + z * 7) * r) * math.cos(a), (r + wobble * math.sin(2 * a + z * 5) * r) * math.sin(a), z)) for a in (2 * math.pi * (i + .5) / n for i in range(n))]


def loft(bm, rows, mark, layer, caps=True):
    fs = [bm.faces.new((a[i], a[(i + 1) % len(a)], b[(i + 1) % len(a)], b[i])) for a, b in zip(rows, rows[1:]) for i in range(len(a))]
    if caps: fs += [bm.faces.new(rows[0][::-1]), bm.faces.new(rows[-1])]
    for f in fs:
        for l in f.loops: l[layer] = (mark, 0, 0, 1)


def build(name, n, fine):
    bm = bmesh.new(); lay = bm.loops.layers.float_color.new('iron')
    zs = np.linspace(FOOT - .02, NECK + .02, 60 if fine else 4)
    loft(bm, [ring(bm, z, .020, n, .03 if fine else 0) for z in zs], 0, lay)
    loft(bm, [ring(bm, z, r, n) for z, r in ((0, .006), (.012, .015), (.05, .022), (FOOT, .0235))], 1, lay)                       # foot
    loft(bm, [ring(bm, z, r, n) for z, r in ((NECK, .0250), (NECK + .015, .0255), (2.20, .0195), (2.262, .012))], 1, lay)        # socket
    rows = []
    for z, w in LEAF:                                                                       # flat lozenge: ridge to both faces
        t = min(.0095, w * .55 + .001); rows.append([bm.verts.new(p) for p in ((t, 0, z), (0, w, z), (-t, 0, z), (0, -w, z))])
    if fine:
        for r in rows[:-1]:
            r[1].co.y += .0012 * math.sin(r[1].co.z * 90); r[3].co.y -= .0012 * math.sin(r[3].co.z * 77)
    loft(bm, rows, 1, lay)
    if fine:
        for x in (1, -1):                                                                   # langets and rivets, only in the relief
            for a, b in (((.0195, -.007), (.0245, .007)),):
                vs = [bm.verts.new((x * u, y, z)) for z in (1.93, NECK + .01) for u, y in ((a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1]))]
                for q in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                    for l in bm.faces.new([vs[i] for i in q]).loops: l[lay] = (1, 0, 0, 1)
            for z in (1.955, 2.03, 2.105):
                got = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=.0055); bmesh.ops.translate(bm, verts=got['verts'], vec=(x * .0245, 0, z))
                for v in got['verts']:
                    for l in v.link_loops: l[lay] = (1, 0, 0, 1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(35)); return o


def material(o):
    m = bpy.data.materials.new('pike'); m.use_nodes = True; o.data.materials.append(m); nt = m.node_tree; N, L = nt.nodes, nt.links
    b = next(x for x in N if x.type == 'BSDF_PRINCIPLED'); co = N.new('ShaderNodeTexCoord').outputs['Object']
    def noise(scale, detail, stretch=(1, 1, 1)):
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; L.new(co, mp.inputs[0]); t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail; L.new(mp.outputs[0], t.inputs['Vector']); return t.outputs[0]
    def ramp(f, *stops):
        r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = stops[0][0], stops[-1][0]
        for s in stops[1:-1]: r.color_ramp.elements.new(s[0])
        for e, s in zip(r.color_ramp.elements, stops): e.color = (*s[1], 1)
        L.new(f, r.inputs[0]); return r.outputs[0]
    def mix(f, a, c):
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(f, x.inputs[0]); i = [k for k in x.inputs if k.type == 'RGBA']; L.new(a, i[0]); L.new(c, i[1]); return next(k for k in x.outputs if k.type == 'RGBA')
    at = N.new('ShaderNodeVertexColor'); at.layer_name = 'iron'; sep = N.new('ShaderNodeSeparateColor'); L.new(at.outputs[0], sep.inputs[0]); iron = sep.outputs[0]
    wood = ramp(noise(26, 6, (6, 6, .35)), (.30, (.105, .052, .022)), (.52, (.235, .125, .055)), (.72, (.330, .190, .090)))
    steel = ramp(noise(16, 8), (.30, (.085, .080, .076)), (.50, (.255, .250, .245)), (.75, (.400, .395, .385)))
    L.new(mix(iron, wood, steel), b.inputs['Base Color'])
    rough = N.new('ShaderNodeMapRange'); L.new(iron, rough.inputs[0]); rough.inputs[3].default_value, rough.inputs[4].default_value = .82, .50; L.new(rough.outputs[0], b.inputs['Roughness'])
    metal = N.new('ShaderNodeMath'); metal.operation = 'MULTIPLY'; L.new(iron, metal.inputs[0]); metal.inputs[1].default_value = .85; L.new(metal.outputs[0], b.inputs['Metallic'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .35; bump.inputs['Distance'].default_value = .002; L.new(noise(40, 5, (5, 5, .5)), bump.inputs['Height']); L.new(bump.outputs[0], b.inputs['Normal'])


high = build('pike_high', 32, True); material(high)
bpy.ops.object.select_all(action='DESELECT'); high.select_set(True); bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'pike-high.glb'), use_selection=True, export_format='GLB')
s = bpy.context.scene; s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 16; s.render.resolution_x = s.render.resolution_y = 2048; s.view_settings.view_transform = 'Standard'
s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; bg = next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 1.15
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = LONG / .92
for name, way in (('front', (1, 0, 0)), ('left', (0, 1, 0)), ('back', (-1, 0, 0)), ('right', (0, -1, 0))):
    w = Vector(way); cam.location = w * 5 + Vector((0, 0, LONG / 2)); cam.rotation_euler = (-w).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = os.path.join(out, name + '.png'); bpy.ops.render.render(write_still=True)
low = build('pike_light', 8, False); bpy.ops.object.select_all(action='DESELECT')
bm = bmesh.new(); bm.from_mesh(low.data); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(low.data); bm.free()
while low.data.color_attributes: low.data.color_attributes.remove(low.data.color_attributes[0])
bake_from_high(high, low, out, 1024, .010, .03, angle=35); export(low, high, out, 'pike-light')
