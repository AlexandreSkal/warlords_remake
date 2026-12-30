"""Film and contact sheet of one clip (T670). agents/with-ram.py 2 -- blender -b <basilisk-clips.blend> -P film.py -- <out dir> <clip> [every=1] [size=480] [scale=3.2] [at=.42]
scale: metres the picture shows, at: height of its middle; a taller unit on the same lizard needs more (T676).
Left from the side, right the game camera. Loops are repeated, other clips played twice."""
import json, math, os, subprocess, sys, tempfile
import bpy
from mathutils import Vector
out, name, *rest = sys.argv[sys.argv.index('--') + 1:]; opt = dict(a.split('=') for a in rest); P = int(opt.get('size', 480)); every = int(opt.get('every', 1)); os.makedirs(out, exist_ok=True)
info = json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), 'clips.json')))[name]; s = bpy.context.scene; rig = bpy.data.objects['Armature']; rig.animation_data.action = bpy.data.actions[name]; rig.animation_data.action_slot = rig.animation_data.action.slots[0]
s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x = s.render.resolution_y = P; s.view_settings.view_transform = 'Standard'; s.eevee.taa_render_samples = 8; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .6, .55, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 2.6; sun.rotation_euler = (math.radians(45), 0, math.radians(35))
# a ground with stripes that runs under a gait, so that a sliding paw is seen
bpy.ops.mesh.primitive_plane_add(size=60); g = bpy.context.object; m = bpy.data.materials.new('g'); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = 1; t = nt.nodes.new('ShaderNodeTexChecker'); t.inputs['Scale'].default_value = 2; c = nt.nodes.new('ShaderNodeTexCoord'); t.inputs['Color1'].default_value = (.20, .23, .20, 1); t.inputs['Color2'].default_value = (.25, .28, .25, 1); nt.links.new(c.outputs['Object'], t.inputs['Vector']); nt.links.new(t.outputs['Color'], b.inputs['Base Color']); g.data.materials.append(m)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = float(opt.get('scale', 3.2)); last = info['frames'][1] - info['loop']; frames = list(range(1, last + 1, every)); way = info.get('walkSpeed', 0) / 2400; tmp = tempfile.mkdtemp(dir=out)
loops = max(1, round(1 / (way * last))) if way else 1; count = 0; seq = [(f, k) for k in range(1) for f in frames]
for f, _ in seq:
    s.frame_set(f); g.location.y = (f - 1) * way % 1.0
    for v, (az, el) in enumerate(((80, 7), (40, 38))):
        a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); cam.location = Vector((0, 0, float(opt.get('at', .42)))) + d * 20; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = f'{tmp}/{v}-{count:03d}.png'; bpy.ops.render.render(write_still=True)
    count += 1
from_ = lambda v: f'{tmp}/{v}-%03d.png'; reps = max(2, round(120 / len(frames))) - 1 if info['loop'] else 1; fps = info['fps'] / every; tail = '' if info['loop'] else ',tpad=start_mode=clone:start_duration=0.3:stop_mode=clone:stop_duration=0.6'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-i', from_(0), '-framerate', str(fps), '-i', from_(1), '-filter_complex', f'[0][1]hstack{tail},loop={reps}:{len(frames) + 40}:0', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{out}/{name}.mp4'], check=True)
pick = [round(j * (count - 1) / 15) for j in range(16)]; args = [f'{tmp}/{v}-{i:03d}.png' for v in (0, 1) for i in pick]; subprocess.run(['montage', *args, '-tile', '8x', '-geometry', '300x300+2+2', f'{out}/{name}-sheet.png'], check=True); [os.remove(os.path.join(tmp, f)) for f in os.listdir(tmp)]; os.rmdir(tmp); print('FILM', name, count)
