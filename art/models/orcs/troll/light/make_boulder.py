"""The boulder of the Troll from the ball of the Catapult (T679): made uneven, and painted with the two approved views.

    agents/with-ram.py 2 -- blender -b --factory-startup --python-exit-code 1 -P make_boulder.py -- <ball-solid-hd.glb> <views/boulder/vNNN> <out dir>

Writes boulder-high.glb, 1 long. Its light one: ../../dwarves/hero-bodies/make_light.py <boulder-high.glb> <out> weapon 260 size=512
The views are laid on it from six sides (box projection) and mixed by a slow noise, so that no side repeats another.
"""
import os, sys
import bpy
import numpy as np
from mathutils import Vector, noise

ball, views, out = sys.argv[sys.argv.index('--') + 1:][:3]; os.makedirs(out, exist_ok=True); SIZE = 1024
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=ball)
o = next(x for x in bpy.data.objects if x.type == 'MESH'); m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world.identity()
for x in list(bpy.data.objects):
    if x != o: bpy.data.objects.remove(x)
bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT')
if o.data.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
co = np.array([v.co for v in o.data.vertices]); mid = (co.min(0) + co.max(0)) / 2
s = o.modifiers.new('s', 'SUBSURF'); s.levels = 1; bpy.ops.object.modifier_apply(modifier='s')


def relief(d):
    """How far the stone reaches in this direction: broad flats and bulges, then hollows, then grain."""
    broad = noise.noise(d * 1.25 + Vector((3.1, 7.7, 1.9))) * .085; lump = noise.noise(d * 3.1 + Vector((9, 2, 5))) * .036
    ridge = (1 - abs(noise.noise(d * 5.2 + Vector((1, 4, 8)))) * 2) * .012; grain = noise.fractal(d * 13, .9, 2.1, 4) * .0055; return 1 + broad + lump + ridge + grain


for v in o.data.vertices: d = (v.co - Vector(mid)).normalized(); v.co = d * relief(d)
co = np.array([v.co for v in o.data.vertices]); k = 1 / np.ptp(co, axis=0).max(); mid = (co.min(0) + co.max(0)) / 2
for v in o.data.vertices: v.co = (v.co - Vector(mid)) * k
o.data.shade_smooth(); o.name = o.data.name = 'boulder'


def stone(name):
    """The middle of a drawing, without its painted light: the slow part of its brightness is taken out."""
    im = bpy.data.images.load(os.path.join(views, name)); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[..., :3]
    r, c = np.flatnonzero((a.min(2) < .9).sum(1) > 20), np.flatnonzero((a.min(2) < .9).sum(0) > 20); cy, cx, R = (r[0] + r[-1]) // 2, (c[0] + c[-1]) // 2, min(np.ptp(r), np.ptp(c)) / 2; n = int(R * .70)
    a = a[cy - n:cy + n, cx - n:cx + n].copy(); grey = a.mean(2); y, x = np.mgrid[-1:1:grey.shape[0] * 1j, -1:1:grey.shape[1] * 1j]; F = np.stack([x ** i * y ** j for i in range(5) for j in range(5 - i)], -1); q = F[::16, ::16].reshape(-1, F.shape[-1]); c = np.linalg.lstsq(q, grey[::16, ::16].ravel(), rcond=None)[0]
    slow = np.maximum(F @ c, .08); a = np.clip(a * (grey.mean() / slow)[..., None], 0, 1); a = np.where(a > .62, .62 + (a - .62) * .35, a)
    img = bpy.data.images.new(name + '_flat', a.shape[1], a.shape[0]); p = np.ones((*a.shape[:2], 4), np.float32); p[..., :3] = a; img.pixels.foreach_set(p.ravel()); img.update(); print(name, 'mean colour', (a.mean((0, 1)) * 255).astype(int)); return img


while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
o.data.uv_layers.new(name='UVMap'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=1); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.02); bpy.ops.object.mode_set(mode='OBJECT')
o.data.materials.clear(); mat = bpy.data.materials.new('boulder'); mat.use_nodes = True; o.data.materials.append(mat); nt = mat.node_tree; N, L = nt.nodes, nt.links; N.clear()
where = N.new('ShaderNodeTexCoord'); layers = []
for name, way in (('front.png', (1, 1, 1)), ('left.png', (-1, 1, -1))):        # turned only by halves: the projection takes the sides from the object
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = way; mp.inputs['Location'].default_value = (.5, .5, .5); t = N.new('ShaderNodeTexImage'); t.image = stone(name); t.projection = 'BOX'; t.projection_blend = .45; t.extension = 'MIRROR'; L.new(where.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], t.inputs[0]); layers.append(t)
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.; L.new(where.outputs['Object'], nz.inputs['Vector']); ramp = N.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = .44, .56; L.new(nz.outputs[0], ramp.inputs[0])
mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; L.new(ramp.outputs[0], mix.inputs[0]); rgba = [s for s in mix.inputs if s.type == 'RGBA']; L.new(layers[0].outputs[0], rgba[0]); L.new(layers[1].outputs[0], rgba[1])
em = N.new('ShaderNodeEmission'); L.new(next(s for s in mix.outputs if s.type == 'RGBA'), em.inputs[0]); end = N.new('ShaderNodeOutputMaterial'); L.new(em.outputs[0], end.inputs[0])
paint = bpy.data.images.new('boulder_color', SIZE, SIZE); to = N.new('ShaderNodeTexImage'); to.image = paint; N.active = to
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; bpy.ops.object.bake(type='EMIT', margin=12); paint.pack()
N.clear(); b = N.new('ShaderNodeBsdfPrincipled'); t = N.new('ShaderNodeTexImage'); t.image = paint; end = N.new('ShaderNodeOutputMaterial'); L.new(t.outputs[0], b.inputs['Base Color']); L.new(b.outputs[0], end.inputs[0]); b.inputs['Roughness'].default_value = .88; b.inputs['Metallic'].default_value = 0
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'boulder-high.glb'), export_format='GLB'); print('SAVED', sum(len(p.vertices) - 2 for p in o.data.polygons), 'triangles', np.ptp(np.array([v.co for v in o.data.vertices]), axis=0).round(3))
