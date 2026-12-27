"""Pictures of the Griffon for the Hub (T507).

blender -b --factory-startup -P show.py -- <griffon.blend> <out dir> <kind> [pixels] [pose]
kind: sheet (six sides at rest), closeups, poses (one row per pose; or only the one named, to run several at once), skeleton, game (small, as in the game).
Writes <out dir>/<kind>-NN.png and prints the montage tiles, in order.
"""
import math, os, sys
import bpy
from mathutils import Vector
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import poses

blend, out, kind, *more = sys.argv[sys.argv.index('--') + 1:]; px = int(more[0]) if more else 700; only = more[1] if len(more) > 1 else None; out = os.path.abspath(out); os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend); s = bpy.context.scene; rig = bpy.data.objects['Armature']; o = bpy.data.objects['Griffon']
s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x = s.render.resolution_y = px; s.view_settings.view_transform = 'Standard'; s.eevee.taa_render_samples = 32
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.68, .7, .72, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 2.6; sun.rotation_euler = (math.radians(42), 0, math.radians(35))
if kind != 'skeleton':
    bpy.ops.mesh.primitive_plane_add(size=60); g = bpy.context.object; m = bpy.data.materials.new('ground'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (.20, .24, .16, 1) if kind == 'game' else (.42, .43, .44, 1); b.inputs['Roughness'].default_value = 1; g.data.materials.append(m)
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; c.data.type = 'ORTHO'; done = 0; ground = bpy.data.objects.get('Plane')


def shot(az, el, wide=3.8, at=(0, .03, .72)):
    global done
    a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); c.data.ortho_scale = wide
    if ground: ground.hide_render = el < 10                                                    # its edges would show
    c.location = Vector(at) + d * 12; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); done += 1; s.render.filepath = f'{out}/{kind}-{done:02d}.png'; bpy.ops.render.render(write_still=True)


if kind == 'sheet':
    for v in ((40, 38), (-140, 38), (0, 89), (0, 4), (90, 4), (180, 4)): shot(*v)
elif kind == 'closeups':
    shot(60, 20, .8, (0, -.8, 1.25)); shot(130, 50, 1.4, (.2, -.1, 1.1)); shot(40, 8, .7, (0, -.55, .2)); shot(140, 12, 1.1, (0, .8, .6))
    poses.make(rig, 'strike'); shot(70, 4, 1.0, (0, -.75, 3.75)); shot(20, -8, 1.6, (0, -.6, 3.2)); shot(-140, 45, 1.8, (0, -.1, 3.2)); shot(90, -10, 1.8, (0, .5, 2.6))
elif kind == 'poses':
    for name in [only] if only else poses.POSES:
        poses.make(rig, name); at = (0, .03, .75 + max(poses.POSES[name]["lift"], -.3))
        for v in ((40, 38), (90, 6), (0, 6), (-140, 38)): shot(*v, 3.8, at)
elif kind == 'game':
    for name in ('glide', 'up', 'down', 'strike'): poses.make(rig, name); shot(40, 38, 12, (0, .03, 2.2))
else:
    palette = [(.9, .3, .2), (.95, .65, .15), (.3, .7, .3), (.2, .6, .9), (.6, .35, .85), (.9, .4, .7), (.2, .75, .7), (.7, .75, .2)]; mats = []
    for col, alpha in [((.25, .22, .2), .5)] + [(q, 1) for q in palette]:
        m = bpy.data.materials.new('c'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Alpha'].default_value = alpha
        if alpha < 1: m.surface_render_method = 'BLENDED'
        mats.append(m)
    o.data.materials.clear(); o.data.materials.append(mats[0])
    for i, b in enumerate(rig.data.bones):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.025, location=b.head_local); bpy.context.object.data.materials.append(mats[1 + i % 8]); d = b.tail_local - b.head_local
        bpy.ops.mesh.primitive_cone_add(radius1=.018, radius2=0, depth=.12, location=b.head_local + d.normalized() * .06, rotation=d.to_track_quat('Z', 'Y').to_euler()); bpy.context.object.data.materials.append(mats[1 + i % 8])
    for v in ((40, 38), (90, 4), (0, 89)): shot(*v)
print('PICTURES', done)
