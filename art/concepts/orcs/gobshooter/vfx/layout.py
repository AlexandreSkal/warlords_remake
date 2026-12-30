"""Places and sizes for the pictures of the shot, from the approved models at one true scale (T675).
blender -b --factory-startup -P layout.py -- <Attack.glb> <goblin.fbx> <goblin-color.png> <Idle.glb of an enemy> <Run.glb of an enemy> <out dir>
"""
import bpy, math, os, sys
from mathutils import Matrix, Vector as V
attack, gob, skin, foe, run, out = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 24
def still(path, frame, **k):
    """The mesh of a clip at one frame, without its bones."""
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); new = [o for o in bpy.data.objects if o not in old]; s.frame_set(frame); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); parts = []
    for o in new:
        if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers): me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); parts.append(me)
    for o in new: bpy.data.objects.remove(o)
    return parts
def put(meshes, x, y, turn=0, z=0, more=Matrix()):
    for me in meshes: o = bpy.data.objects.new('o', me); s.collection.objects.link(o); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ more
shot, ready, stand, runs = still(attack, 24), still(attack, 1), still(foe, 1), still(run, 6)
old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=gob); o = next(o for o in bpy.data.objects if o not in old and o.type == 'MESH'); me = o.data.copy(); me.transform(o.matrix_world); [bpy.data.objects.remove(x) for x in list(bpy.data.objects) if x not in old]
m = bpy.data.materials.new('g'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(skin); m.node_tree.links.new(t.outputs[0], next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color']); me.materials.clear(); me.materials.append(m)
rx = lambda a: Matrix.Rotation(math.radians(a), 4, 'X'); ry = lambda a: Matrix.Rotation(math.radians(a), 4, 'Y')
s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x, s.render.resolution_y = 1672, 941; s.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.30, .26, .23, 1); bg.inputs[1].default_value = 1.0
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 3.5; sun.data.color = (1, .85, .65); sun.rotation_euler = (math.radians(50), 0, math.radians(30))
bpy.ops.mesh.primitive_plane_add(size=200); g = bpy.data.materials.new('ground'); g.use_nodes = True; b = next(n for n in g.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.10, .075, .055, 1); b.inputs['Roughness'].default_value = 1; bpy.context.object.data.materials.append(g)
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; c.data.type = 'ORTHO'
def look(name, at, wide, el):
    e = math.radians(el); d = V((0, -math.cos(e), math.sin(e))); c.data.ortho_scale = wide; c.location = V(at) + d * 60; c.data.clip_end = 300; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = os.path.join(out, name); bpy.ops.render.render(write_still=True)
    for o in list(s.collection.objects):
        if o.name[0] == 'o': bpy.data.objects.remove(o)
E_ = 90                                                                                          # models face -Y; turned by 90 they face +X, to the right of the picture
put(shot, -5.6, 0, E_); put([me], -3.1, 0, E_, 2.3, rx(12)); put([me], -.4, 0, E_, 1.9, rx(200)); put([me], 2.8, -.3, E_, .55, rx(38)); put(stand, 1.6, .5, -90); put(stand, 3.9, .5, -90); put([me], 6.6, 0, E_, .24)
look('sheet-layout.png', (0, 0, 1.6), 16, 8)
put(shot, -6.6, 2.2, E_ - 8); put(ready, -6.4, -2.4, E_ - 4); put([me], -.6, 1.7, E_, 3.0, rx(200)); put([me], 3.6, -.2, E_, .55, rx(38)); put([me], 5.8, -2.2, 60, .24)
for i, (x, y) in enumerate(((2.5, .6), (4.8, .5), (6.6, 2.8), (4.4, 3.0), (7.6, .4), (3.0, -3.2), (7.7, -2.6), (5.4, -4.0))): put(stand if i < 2 else runs, x, y, -90 + (i * 37 % 30 - 15))
look('in-game-layout.png', (0, -.2, .8), 21, 38)
