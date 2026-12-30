"""Pictures of the Basilisk (T670). agents/with-ram.py 2 -- blender -b --factory-startup -P show.py -- <basilisk.blend> <out dir> sheet|poses|skeleton [pixels]
One montage for each kind: <out dir>/<kind>.png. poses: a row for each of lizard.POSES, game camera, side, front, behind."""
import math, os, subprocess, sys
import bpy
from mathutils import Vector
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import lizard

blend, out, kind, *more = sys.argv[sys.argv.index('--') + 1:]; px = int(more[0]) if more else 480; out = os.path.abspath(out); os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=blend); s = bpy.context.scene; rig = bpy.data.objects['Armature']; o = bpy.data.objects['Basilisk']
s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x = s.render.resolution_y = px; s.view_settings.view_transform = 'Standard'; s.eevee.taa_render_samples = 8
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.68, .7, .72, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 2.6; sun.rotation_euler = (math.radians(42), 0, math.radians(35))
bpy.ops.mesh.primitive_plane_add(size=90); ground = bpy.context.object; m = bpy.data.materials.new('g'); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.42, .43, .44, 1); ground.data.materials.append(m)
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; c.data.type = 'ORTHO'; files = []


def shot(az, el, wide=3.1, at=(0, 0, .4)):
    a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); c.data.ortho_scale = wide; ground.hide_render = el < 3
    c.location = Vector(at) + d * 20; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); files.append(f'{out}/{kind}-{len(files):02d}.png'); s.render.filepath = files[-1]; bpy.ops.render.render(write_still=True)


wide = 4
if kind == 'sheet':
    for v in ((40, 38), (-140, 38), (0, 89), (0, 5), (90, 5), (180, 5)): shot(*v)
    shot(50, 12, 1.0, (0, -1.0, .5)); shot(90, 10, 1.0, (.3, .1, .25)); 
elif kind == 'poses':
    for name, k in lizard.POSES.items():
        print(name, 'short', {n: round(v, 3) for n, v in lizard.pose(rig, k).items() if abs(v) > .002})
        for v in ((40, 38), (90, 6), (0, 6), (-140, 38)): shot(*v)
else:
    wide = 3; m = bpy.data.materials.new('c'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Alpha'].default_value = .35; m.surface_render_method = 'BLENDED'; o.data.materials.clear(); o.data.materials.append(m)
    r = bpy.data.materials.new('r'); r.use_nodes = True; next(n for n in r.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.9, .2, .1, 1)
    for n, up, at, _ in lizard.BONES[1:]:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.025, location=at); bpy.context.object.data.materials.append(r)
        if up != 'root': d = at - lizard.JOINT[up]; bpy.ops.mesh.primitive_cone_add(radius1=.02, radius2=.005, depth=d.length, location=lizard.JOINT[up] + d / 2, rotation=d.to_track_quat('Z', 'Y').to_euler()); bpy.context.object.data.materials.append(r)
    for v in ((40, 38), (90, 4), (0, 89)): shot(*v)
subprocess.run(['montage', *files, '-tile', f'{wide}x', '-geometry', '+4+4', f'{out}/{kind}.png'], check=True); [os.remove(f) for f in files]; print('PICTURES', kind)
