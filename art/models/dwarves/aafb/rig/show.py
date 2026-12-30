"""Pictures of the Firebat for the Hub (T527; from the Dragon, T506).

blender -b --factory-startup -P show.py -- <aafb.blend> <out dir> <kind> [pixels] [pose]
kind: sheet (six sides at rest), closeups, poses (one row per pose; or only the one named, to run several at once), skeleton, game (small, as in the game).
Writes <out dir>/<kind>-NN.png and prints the montage tiles, in order.
"""
import math, os, sys
import bpy
from mathutils import Vector
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import poses

blend, out, kind, *more = sys.argv[sys.argv.index('--') + 1:]; px = int(more[0]) if more else 700; only = more[1] if len(more) > 1 else None; out = os.path.abspath(out); os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend); s = bpy.context.scene; rig = bpy.data.objects['Armature']; o = next(x for x in bpy.data.objects if x.type == 'MESH')
s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x = s.render.resolution_y = px; s.view_settings.view_transform = 'Standard'; s.eevee.taa_render_samples = 32
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.68, .7, .72, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 2.6; sun.rotation_euler = (math.radians(42), 0, math.radians(35))
if kind != 'skeleton':
    bpy.ops.mesh.primitive_plane_add(size=90, location=(0, 0, -.07 if kind in ('sheet', 'closeups') else 0)); g = bpy.context.object      # at rest the finger tips hang 6 cm under the belly
    m = bpy.data.materials.new('ground'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (.20, .24, .16, 1) if kind == 'game' else (.42, .43, .44, 1); b.inputs['Roughness'].default_value = 1; g.data.materials.append(m)
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; c.data.type = 'ORTHO'; done = 0; ground = bpy.data.objects.get('Plane')


def shot(az, el, wide=3.1, at=(0, 0, .2)):
    global done
    a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); c.data.ortho_scale = wide
    if ground: ground.hide_render = el < 10                                                    # its edges would show
    c.location = Vector(at) + d * 20; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); done += 1; s.render.filepath = f'{out}/{kind}-{done:02d}.png'; bpy.ops.render.render(write_still=True)


if kind == 'sheet':
    for v in ((40, 38), (-140, 38), (0, 89), (0, 4), (90, 4), (180, 4)): shot(*v)
elif kind == 'closeups':
    shot(60, 15, .36, (0, -.42, .2)); shot(90, 60, .75, (.25, 0, .2)); shot(35, -25, .75, (.2, 0, .2)); shot(180, 50, .8, (.62, .02, .2))
    poses.make(rig, 'spit'); bpy.context.view_layer.update(); at = rig.pose.bones['jaw'].matrix.translation + Vector((0, -.03, .02)); shot(50, 5, .36, at); shot(10, -12, .36, at)
    poses.make(rig, 'up'); shot(130, 45, .9, (.25, .05, 2.28)); poses.make(rig, 'down'); shot(130, 45, .9, (.25, .05, 2.15))
elif kind == 'poses':
    for name in [only] if only else poses.POSES:
        poses.make(rig, name); at = (0, 0, .2 + poses.POSES[name]['lift'])
        for v in ((40, 38), (90, 6), (0, 6), (-140, 38)): shot(*v, 3.1, at)
elif kind == 'game':
    for name in ('glide', 'up', 'down', 'spit'): poses.make(rig, name); shot(40, 38, 12, (0, 0, 1.6))
else:
    palette = [(.9, .3, .2), (.95, .65, .15), (.3, .7, .3), (.2, .6, .9), (.6, .35, .85), (.9, .4, .7), (.2, .75, .7), (.7, .75, .2)]; mats = []
    for col, alpha in [((.25, .22, .2), .5)] + [(q, 1) for q in palette]:
        m = bpy.data.materials.new('c'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Alpha'].default_value = alpha
        if alpha < 1: m.surface_render_method = 'BLENDED'
        mats.append(m)
    o.data.materials.clear(); o.data.materials.append(mats[0])
    for i, b in enumerate(rig.data.bones):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.016, location=b.head_local); bpy.context.object.data.materials.append(mats[1 + i % 8])
        if not b.parent or b.parent.name == 'root': continue
        d = b.head_local - b.parent.head_local                                                 # from the joint before it; the last bones go on along their own +Y
        for at, d in [(b.parent.head_local, d)] + ([(b.head_local, (b.tail_local - b.head_local) * 2)] if not b.children and b.name[:4] in ('wing', 'ear_') else []):
            bpy.ops.mesh.primitive_cone_add(radius1=.012, radius2=.003, depth=d.length, location=at + d / 2, rotation=d.to_track_quat('Z', 'Y').to_euler()); bpy.context.object.data.materials.append(mats[1 + i % 8])
    for v in ((40, 38), (90, 4), (0, 89)): shot(*v, 3.05)
print('PICTURES', done)
