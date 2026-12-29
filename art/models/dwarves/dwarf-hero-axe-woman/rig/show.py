"""Pictures of the Axe Woman for the Hub (T606; from the Dwarf Hero, T583).

blender -b --factory-startup -P show.py -- <axe-woman.blend> <out dir> <kind> [pixels] [pose]
kind: sheet (six sides at rest), closeups, poses (one row per pose; or only the one named, to run several at once), skeleton, game (small, as in the game).
Writes <out dir>/<kind>-NN.png and prints the montage tiles, in order.
"""
import json, math, os, sys
import bpy
from mathutils import Vector
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import poses

blend, out, kind, *more = sys.argv[sys.argv.index('--') + 1:]; px = int(more[0]) if more else 700; only = more[1] if len(more) > 1 else None; out = os.path.abspath(out); os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend); s = bpy.context.scene; rig = bpy.data.objects['Armature']; o = bpy.data.objects['AxeWoman']
s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x = s.render.resolution_y = px; s.view_settings.view_transform = 'Standard'; s.eevee.taa_render_samples = 32
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.68, .7, .72, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 2.6; sun.rotation_euler = (math.radians(42), 0, math.radians(35))
if kind != 'skeleton':
    bpy.ops.mesh.primitive_plane_add(size=90, location=(0, 0, 0)); g = bpy.context.object
    m = bpy.data.materials.new('ground'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (.20, .24, .16, 1) if kind == 'game' else (.42, .43, .44, 1); b.inputs['Roughness'].default_value = 1; g.data.materials.append(m)
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; c.data.type = 'ORTHO'; done = 0; ground = bpy.data.objects.get('Plane')


def shot(az, el, wide=2.8, at=(0, 0, .85)):
    global done
    a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); c.data.ortho_scale = wide
    if ground: ground.hide_render = el < 10                                                    # its edges would show
    c.location = Vector(at) + d * 20; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); done += 1; s.render.filepath = f'{out}/{kind}-{done:02d}.png'; bpy.ops.render.render(write_still=True)


BONES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../pipeline/skeletons/humanoid.json')))['bones']; GRIP = json.load(open(os.path.join(os.path.dirname(blend), 'grip.json')))


def pose(name): poses.put(rig, GRIP, name, BONES); return Vector((0, -.1, 1.12))


if kind == 'sheet':
    for v in ((40, 38), (-140, 38), (0, 4), (90, 4), (180, 4), (0, 89)): shot(*v, 2.7, (0, -.2, .85))
elif kind == 'closeups':
    pose('guard'); shot(-12, 6, .66, (0, -.05, 1.25)); shot(165, 25, 1.3, (.1, .05, .85)); shot(20, 15, .5, (.43, -.22, .86)); shot(-30, 15, .5, (-.47, -.22, .82))
    pose('raised'); shot(-20, 10, .9, (-.3, 0, 1.18)); pose('stride'); shot(60, 8, 1.2, (0, 0, .5)); shot(150, 15, 1.3, (.1, .1, .75)); pose('strike'); shot(-60, 25, 1.1, (-.1, -.1, 1.0))
elif kind == 'poses':
    for name in [only] if only else poses.POSES:
        at = pose(name)
        for v in ((25, 38), (90, 6), (0, 6), (-140, 38)): shot(*v, 2.7, at)
elif kind == 'game':
    for name in poses.POSES: pose(name); shot(25, 38, 9, (0, 0, 1.1))
else:
    palette = [(.9, .3, .2), (.95, .65, .15), (.3, .7, .3), (.2, .6, .9), (.6, .35, .85), (.9, .4, .7), (.2, .75, .7), (.7, .75, .2)]; mats = []
    for col, alpha in [((.25, .22, .2), .5)] + [(q, 1) for q in palette]:
        m = bpy.data.materials.new('c'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Alpha'].default_value = alpha
        if alpha < 1: m.surface_render_method = 'BLENDED'
        mats.append(m)
    bpy.data.objects['WarAxe'].data.materials[0] = mats[0]; o.data.materials.clear(); o.data.materials.append(mats[0])
    for i, b in enumerate(rig.data.bones):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.016, location=b.head_local); bpy.context.object.data.materials.append(mats[1 + i % 8])
        if not b.parent or b.parent.name == 'root': continue
        d = b.head_local - b.parent.head_local                                                 # from the joint before it; the last bones go on along their own +Y
        for at, d in [(b.parent.head_local, d)] + ([(b.head_local, (b.tail_local - b.head_local) * 2)] if not b.children and b.name[:4] in ('weap', 'hand', 'ball', 'head', 'cape') else []):
            bpy.ops.mesh.primitive_cone_add(radius1=.012, radius2=.003, depth=d.length, location=at + d / 2, rotation=d.to_track_quat('Z', 'Y').to_euler()); bpy.context.object.data.materials.append(mats[1 + i % 8])
    for v in ((40, 38), (0, 4), (90, 4)): shot(*v, 2.7, (0, -.2, .85))
print('PICTURES', done)
