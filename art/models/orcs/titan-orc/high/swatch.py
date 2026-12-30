"""Pictures of the bare colours of the rider, straight from three sides, from which harness.py cuts its iron, leather, hide and bone (T676).

    blender -b --factory-startup --python-exit-code 1 -P swatch.py -- <rider-high.glb> <out dir>            front.png back.png top.png: 2 m wide, 1024 px = 1 m, the middle at (0, 0) or z .95
"""
import math, os, sys
import bpy
from mathutils import Matrix, Vector
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); s = bpy.context.scene; o = next(x for x in bpy.data.objects if x.type == 'MESH')
m = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix(); o.data.transform(Matrix.Translation((0, 0, .4657 * 1.95)) @ Matrix.Rotation(math.radians(-90), 4, 'Z') @ Matrix.Scale(1.95, 4) @ m)
img = next(i for i in bpy.data.images if 'olor' in i.name); mat = bpy.data.materials.new('bare'); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear(); t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; e = nt.nodes.new('ShaderNodeEmission'); q = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(t.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], q.inputs[0]); o.data.materials.clear(); o.data.materials.append(mat)
s.render.engine = next(i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items if 'EEVEE' in i.identifier); s.view_settings.view_transform = 'Standard'; s.render.resolution_x = s.render.resolution_y = 2048; s.render.film_transparent = True
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.type = 'ORTHO'; c.data.ortho_scale = 2
for n, at, look in (('front', (0, -5, .95), (0, 1, 0)), ('back', (0, 5, .95), (0, -1, 0)), ('top', (0, 0, 5), (0, 0, -1))):
    c.location = at; c.rotation_euler = Vector(look).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = os.path.join(out, n + '.png'); bpy.ops.render.render(write_still=True)
