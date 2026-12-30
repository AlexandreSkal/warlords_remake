"""Cut out pictures for the sheet of his effect (T679): the Troll at some frames of his throw, and his boulder alone, turned, all at one scale.

blender -b <troll-clips.blend> --python-exit-code 1 -P moments.py -- <out dir>        then: python3 sheet.py <out dir> <sheet.png>
"""
import math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

out = sys.argv[-1]; os.makedirs(out, exist_ok=True); s = bpy.context.scene; rig = bpy.data.objects['Armature']; body = bpy.data.objects['Troll']; rig.animation_data.action = bpy.data.actions['Attack']
s.render.engine = 'BLENDER_EEVEE'; s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'; s.eevee.taa_render_samples = 16; s.render.image_settings.color_mode = 'RGBA'
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.42, .44, .46, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 2.8; sun.data.color = (1, .93, .82); sun.rotation_euler = (math.radians(42), 0, math.radians(-70))
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.type = 'ORTHO'; az, el = math.radians(-66), math.radians(32); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()


def shot(name, at, metres, pixels): c.location = Vector(at) + d * 9; c.data.ortho_scale = metres; s.render.resolution_x = s.render.resolution_y = pixels; s.render.filepath = os.path.join(out, name + '.png'); bpy.ops.render.render(write_still=True)


for f in (1, 14, 21, 25): s.frame_set(f); shot(f'troll-{f:02d}', (0, 0, .95), 3.4, 680)        # 200 pixels a metre of the rig
s.frame_set(1); part = [x.value for x in body.data.attributes['part'].data]; bpy.ops.object.select_all(action='DESELECT'); stone = body.copy(); stone.data = body.data.copy(); s.collection.objects.link(stone); stone.modifiers.clear(); stone.parent = None; stone.matrix_world = Matrix()
import bmesh
bm = bmesh.new(); bm.from_mesh(stone.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i, p in enumerate(part) if p == 0], context='VERTS'); bm.to_mesh(stone.data); bm.free(); body.hide_render = True
q = np.array([v.co for v in stone.data.vertices]); mid = Vector((q.min(0) + q.max(0)) / 2); stone.data.transform(Matrix.Translation(-mid))
for i, turn in enumerate((0, 50, 110, 170, 215)): stone.matrix_world = Matrix.Rotation(math.radians(turn), 4, Vector((1, .25, .1))); shot(f'stone-{i}', (0, 0, 0), .5, 100)
