"""Pictures of the rigged Gobshooter (T675).

blender -b --factory-startup -P show.py -- <gobshooter.blend> <out dir> <sheet|closeups|poses|skeleton|game> [pixels] [pose,...]
"""
import math, os, sys
import bpy
from mathutils import Vector
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from poses import POSES
from state import Machine
blend, out, kind, *px = sys.argv[sys.argv.index('--') + 1:]; only = px[1].split(',') if len(px) > 1 else list(POSES); px = int(px[0]) if px else 700; out = os.path.abspath(out); os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend); s = bpy.context.scene; rig = bpy.data.objects['Armature']; o = bpy.data.objects['Gobshooter']; it = Machine(rig, o)
s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x = s.render.resolution_y = px; s.view_settings.view_transform = 'Standard'; s.eevee.taa_render_samples = 16
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.68, .7, .72, 1); bg.inputs[1].default_value = .9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 2.6; sun.rotation_euler = (math.radians(42), 0, math.radians(35))
if kind != 'skeleton':
    bpy.ops.mesh.primitive_plane_add(size=60); g = bpy.context.object; m = bpy.data.materials.new('ground'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (.20, .24, .16, 1) if kind == 'game' else (.42, .43, .44, 1); b.inputs['Roughness'].default_value = 1; g.data.materials.append(m)
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; c.data.type = 'ORTHO'; done = 0; ground = bpy.data.objects.get('Plane')


def shot(az, el, wide=4.6, at=(0, -.1, .75)):
    global done
    a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); c.data.ortho_scale = wide
    if ground: ground.hide_render = el < 10
    c.location = Vector(at) + d * 14; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); done += 1; s.render.filepath = f'{out}/{kind}-{done:02d}.png'; bpy.ops.render.render(write_still=True)


if kind == 'sheet':
    for v in ((40, 38), (-140, 38), (0, 4), (90, 4), (180, 4), (-90, 4)): shot(*v)
elif kind == 'closeups':
    shot(30, 25, 1.4, (0, .45, 1.3)); shot(150, 35, 1.8, (0, 1.0, 1.1)); shot(35, 25, 1.9, (.3, -1.5, .8)); shot(-60, 20, 1.4, (0, .45, 1.3))
elif kind == 'poses':
    for name in only:
        it.set(POSES[name])
        for v in ((40, 38), (90, 6), (-140, 38), (0, 60)): shot(*v, 5.2, (0, -.3, .85))
elif kind == 'game':
    for name in ('seated', 'wave', 'shot', 'wreck'): it.set(POSES[name]); shot(40, 45, 9)
else:
    palette = [(.9, .3, .2), (.95, .65, .15), (.3, .7, .3), (.2, .6, .9), (.6, .35, .85), (.9, .4, .7), (.2, .75, .7), (.7, .75, .2)]; mats = []
    for col, alpha in [((.6, .6, .62), .22)] + [(q, 1) for q in palette]:
        m = bpy.data.materials.new('c'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Alpha'].default_value = alpha
        if alpha < 1: m.surface_render_method = 'BLENDED'
        mats.append(m)
    o.data.materials.clear(); o.data.materials.append(mats[0])
    for i, b in enumerate(rig.data.bones):
        k = 1 if b.parent and b.name not in ('winch', 'seat', 'wheel_fl', 'wheel_fr') and not b.name.startswith('b') else 2
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.018 * k, location=b.head_local); bpy.context.object.data.materials.append(mats[1 + i % 8]); d = b.tail_local - b.head_local
        bpy.ops.mesh.primitive_cone_add(radius1=.012 * k, radius2=0, depth=.05 + .07 * k, location=b.head_local + d.normalized() * .05 * k, rotation=d.to_track_quat('Z', 'Y').to_euler()); bpy.context.object.data.materials.append(mats[1 + i % 8])
    for v in ((40, 38), (90, 4), (0, 60)): shot(*v)
    shot(60, 20, 1.3, (0, .5, 1.3))
print('PICTURES', done)
