"""Pictures of the adapted Firebat as geometry guide for the drawings (T671), on plain white.

blender -b --factory-startup -P guide.py -- <giant-bat.blend> <out dir>; then guide-sheet.png and guide-game.png with montage (guide.sh).
"""
import math, os, sys
import bpy
from mathutils import Vector
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../models/dwarves/aafb/rig')]
import poses
blend, out = sys.argv[sys.argv.index('--') + 1:][:2]; bpy.ops.wm.open_mainfile(filepath=blend); s = bpy.context.scene; rig = bpy.data.objects['Armature']; os.makedirs(out, exist_ok=True)
s.render.engine = 'BLENDER_EEVEE'; s.view_settings.view_transform = 'Standard'; s.render.film_transparent = False; s.eevee.taa_render_samples = 16
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 1.2; sun.rotation_euler = (math.radians(30), 0, math.radians(20))
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; c.data.type = 'ORTHO'; s.render.resolution_x, s.render.resolution_y = 1024, 768
def shot(name, az, el, pose='glide', wide=3.15):
    poses.make(rig, pose); at = Vector((0, 0, .2 + poses.POSES[pose]['lift'])); a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    c.data.ortho_scale = wide; c.location = at + d * 20; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = f'{out}/{name}.png'; bpy.ops.render.render(write_still=True)
shot('1-front', 0, 2); shot('2-side', -90, 2); shot('3-front-above', 0, 38); shot('4-back-above', 180, 38); shot('5-fly', 25, 38); shot('6-strike', 25, 38, 'up')
