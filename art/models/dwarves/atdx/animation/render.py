"""Render frames of a clip; film.py joins them (T559; from the Firebat, T541).

blender -b <titan-clips.blend> -P render.py -- <out dir> <clip> <az,el> [<az,el> ...] [frames=1,5,9 | count=16] [size=320]
az: 0 = front, -90 = its right side. Writes <out dir>/<clip>_<az>_<el>/NNN.png.
"""
import json, math, os, sys
import bpy
from mathutils import Vector

out, clip, *rest = sys.argv[sys.argv.index('--') + 1:]; opt = dict(a.split('=') for a in rest if '=' in a); views = [a for a in rest if '=' not in a]
info = json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), 'clips.json')))[clip]; s = bpy.context.scene
bpy.data.objects['Armature'].animation_data.action = bpy.data.actions[clip]
s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x = s.render.resolution_y = int(opt.get('size', 480)); s.view_settings.view_transform = 'Standard'; s.eevee.taa_render_samples = 8
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .6, .55, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 2.6; sun.rotation_euler = (math.radians(45), 0, math.radians(35))
bpy.ops.mesh.primitive_plane_add(size=90); g = bpy.context.object; m = bpy.data.materials.new('ground'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.20, .23, .20, 1); b.inputs['Roughness'].default_value = 1; g.data.materials.append(m)
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; c.data.type = 'ORTHO'; near = [float(x) for x in opt.get('near', '0,0,2.55,6.6').split(',')]; c.data.ortho_scale = near[3]
last = info['frames'][1]; end = last - (1 if info['loop'] else 0); n = int(opt.get('count', end)); frames = [int(x) for x in opt['frames'].split(',')] if 'frames' in opt else [1 + round(i * (end - 1) / max(n - 1, 1)) for i in range(n)]
for v in views:
    az, el = (math.radians(float(x)) for x in v.split(',')); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); g.hide_render = el < .1
    c.location = Vector(near[:3]) + d * 20; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); to = os.path.join(os.path.abspath(out), f"{clip}_{v.replace(',', '_')}"); os.makedirs(to, exist_ok=True)
    for f in frames: s.frame_set(f); s.render.filepath = f'{to}/{f:03d}.png'; bpy.ops.render.render(write_still=True)
