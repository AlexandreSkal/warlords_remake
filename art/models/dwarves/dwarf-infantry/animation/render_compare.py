"""Render the frames of a clip (T179); film.py joins them.

blender -b <dwarf-infantry-clips.blend> -P render_compare.py -- <clip> <view> <out dir> [all]
view: az,el (0 = front, -90 = his right side). Without `all` only the frames of the WBC2 sheet.
"""
import json, math, os, sys
import bpy
from mathutils import Vector

clip, view, out, *rest = sys.argv[sys.argv.index('--') + 1:]
info = json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), 'clips.json')))[clip]; rig = bpy.data.objects['Armature']; s = bpy.context.scene
rig.animation_data.action = bpy.data.actions[clip]
s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x = s.render.resolution_y = 400 if not rest else 640; s.view_settings.view_transform = 'Standard'; s.eevee.taa_render_samples = 8
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .6, .55, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 2.6; sun.rotation_euler = (math.radians(45), 0, math.radians(35))
bpy.ops.mesh.primitive_plane_add(size=20); g = bpy.context.object; m = bpy.data.materials.new('ground'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.20, .23, .20, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1; g.data.materials.append(m)
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; c.data.type = 'ORTHO'; c.data.ortho_scale = 3.0 if clip in ('Attack', 'Death', 'GetUp') else 2.35
az, el = (math.radians(float(x)) for x in view.split(',')); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
c.location = Vector((0, 0, .62)) + d * 8; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
end = info['frames'][1] - (1 if info['loop'] else 0); os.makedirs(out, exist_ok=True)
for i, f in enumerate(range(1, end + 1) if rest else info['wbc2Frames']):
    s.frame_set(f); s.render.filepath = os.path.join(os.path.abspath(out), f'{i:03d}.png'); bpy.ops.render.render(write_still=True)
