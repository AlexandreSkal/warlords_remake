"""Pictures of the Titan for the Hub (T540; from the Firebat, T527).

blender -b --factory-startup -P show.py -- <atdx.blend> <out dir> <kind> [pixels] [pose]
kind: sheet (at rest), closeups, poses (one row per pose, or only the one named), skeleton, game (small, as in the game).
Writes <out dir>/<kind>-NN.png (poses: <kind>-<pose>-NN.png) and prints how many.
"""
import math, os, sys
import bpy
from mathutils import Vector
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import poses

blend, out, kind, *more = sys.argv[sys.argv.index('--') + 1:]; px = int(more[0]) if more else 700; only = more[1] if len(more) > 1 else None; out = os.path.abspath(out); os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend); s = bpy.context.scene; rig = bpy.data.objects['Armature']; o = bpy.data.objects['Titan']
s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x = s.render.resolution_y = px; s.view_settings.view_transform = 'Standard'; s.eevee.taa_render_samples = 32
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (.68, .7, .72, 1); b.inputs[1].default_value = .9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 2.6; sun.rotation_euler = (math.radians(42), 0, math.radians(35))
if kind != 'skeleton':
    bpy.ops.mesh.primitive_plane_add(size=120); g = bpy.context.object; m = bpy.data.materials.new('ground'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (.20, .24, .16, 1) if kind == 'game' else (.42, .43, .44, 1); b.inputs['Roughness'].default_value = 1; g.data.materials.append(m)
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; c.data.type = 'ORTHO'; done = 0; ground = bpy.data.objects.get('Plane')


def shot(az, el, wide=6.4, at=(0, 0, 2.7), name=kind):
    global done
    a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); c.data.ortho_scale = wide
    if ground: ground.hide_render = el < 0
    c.location = Vector(at) + d * 25; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); done += 1; s.render.filepath = f'{out}/{name}-{done:02d}.png'; bpy.ops.render.render(write_still=True)


if kind == 'sheet':
    for v in ((0, 3), (90, 3), (180, 3), (40, 38), (-140, 38), (0, 88)): shot(*v)
elif kind == 'closeups':
    shot(15, 20, 1.7, (0, -.1, 2.85)); shot(-60, 25, 1.7, (0, -.1, 2.85)); poses.make(rig, 'raise'); shot(15, 20, 1.9, (0, -.1, 3.0)); shot(-70, 25, 1.9, (0, -.1, 3.0))
    poses.make(rig, 'step'); shot(70, 10, 2.0, (1.1, -.67, .95)); shot(-150, 15, 2.0, (1.1, .93, .95)); shot(-40, 25, 2.0, (1.1, -.67, 1.1)); poses.make(rig, 'look'); shot(20, 25, 1.5, (1.1, -.67, 1.35))
elif kind == 'poses':
    for name in [only] if only else [k for k in poses.POSES if k != 'stand']:
        poses.make(rig, name); done = 0
        for v in ((40, 38), (90, 4), (0, 6), (-140, 38)): shot(*v, name=f'{kind}-{name}')
elif kind == 'game':
    for name in ('stand', 'step', 'raise', 'blast'): poses.make(rig, name); shot(40, 38, 22, (0, 0, 2.4))
else:
    palette = [(.9, .3, .2), (.95, .65, .15), (.3, .7, .3), (.2, .6, .9), (.6, .35, .85), (.9, .4, .7), (.2, .75, .7), (.7, .75, .2)]; mats = []
    for col, alpha in [((.25, .22, .2), .35)] + [(q, 1) for q in palette]:
        m = bpy.data.materials.new('c'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Alpha'].default_value = alpha
        if alpha < 1: m.surface_render_method = 'BLENDED'
        mats.append(m)
    o.data.materials.clear(); o.data.materials.append(mats[0])
    for i, b in enumerate(rig.data.bones):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.045, location=b.head_local); bpy.context.object.data.materials.append(mats[1 + i % 8])
        if not b.parent or b.parent.name == 'root': continue
        d = b.head_local - b.parent.head_local; way = [(b.parent.head_local, d)]
        if b.name.startswith('hand'): way.append((b.head_local, (b.tail_local - b.head_local) * 1.2))
        for at, d in way:
            if d.length > .01: bpy.ops.mesh.primitive_cone_add(radius1=.03, radius2=.01, depth=d.length, location=at + d / 2, rotation=d.to_track_quat('Z', 'Y').to_euler()); bpy.context.object.data.materials.append(mats[1 + i % 8])
    for v in ((40, 25), (90, 3), (0, 3)): shot(*v)
print('PICTURES', done)
