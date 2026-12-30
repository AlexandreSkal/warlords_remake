"""Pictures for in-game.png and the strike of the sheet (T679): two Trolls and three Dwarf Infantry seen by a camera like that of the match, all at their size in the game.

blender -b <troll-clips.blend> --python-exit-code 1 -P scene.py -- <dwarf-infantry-clips.blend> <out dir>      writes scene.png, dwarf-*.png and where.json (places on the picture)
"""
import json, math, os, sys
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

dwarfs, out = sys.argv[-2:]; s = bpy.context.scene; SIZE = 1.53
s.render.engine = 'BLENDER_EEVEE'; s.view_settings.view_transform = 'Standard'; s.eevee.taa_render_samples = 24; s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.36, .39, .44, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 3.4; sun.data.color = (1, .92, .80); sun.data.angle = .02; sun.rotation_euler = (math.radians(48), 0, math.radians(-60))
rig, body = bpy.data.objects['Armature'], bpy.data.objects['Troll']
with bpy.data.libraries.load(dwarfs) as (src, dst): dst.objects = [n for n in src.objects if n in ('Armature', 'SK_DwarfInfantry_T1')]; dst.actions = ['Idle', 'Death', 'IdleShield']
d_rig = next(o for o in dst.objects if o.type == 'ARMATURE'); d_body = next(o for o in dst.objects if o.type == 'MESH'); acts = {a.name.split('.')[0]: a for a in dst.actions}


def frozen(arm, mesh, action, frame, place, turn, size, name):
    """One of them as a still mesh: at place, facing turn degrees from -Y."""
    if arm.name not in s.collection.objects: s.collection.objects.link(arm)
    if mesh.name not in s.collection.objects and mesh.name not in s.objects: s.collection.objects.link(mesh)
    arm.animation_data_create(); arm.animation_data.action = action
    if hasattr(arm.animation_data, 'action_slot') and action.slots: arm.animation_data.action_slot = action.slots[0]
    s.frame_set(frame); e = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = bpy.data.meshes.new_from_object(e); m.transform(mesh.matrix_world); o = bpy.data.objects.new(name, m); s.collection.objects.link(o)
    o.matrix_world = Matrix.Translation(Vector(place)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Scale(size, 4); return o


def stone():
    """His boulder as an object of its own, from the rest pose."""
    import bmesh
    o = bpy.data.objects.new('stone', body.data.copy()); s.collection.objects.link(o); part = [int(round(v.value)) for v in o.data.attributes['part'].data]; bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i, p in enumerate(part) if p != 1], context='VERTS'); bm.to_mesh(o.data); bm.free(); q = np.array([v.co for v in o.data.vertices]); o.data.transform(Matrix.Translation(-Vector((q.min(0) + q.max(0)) / 2))); return o


def lay(o, at, turn): o.matrix_world = Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(turn), 4, Vector((1, .25, .1)).normalized()) @ Matrix.Scale(SIZE, 4)


FACE = 90                                                                        # they throw along +X
a = frozen(rig, body, bpy.data.actions['Attack'], 24, (0, 0, 0), FACE, SIZE, 'a'); b = frozen(rig, body, bpy.data.actions['Attack'], 27, (1.2, 4.6, 0), FACE, SIZE, 'b')
s1, s2 = stone(), stone(); lay(s1, (4.3, .15, 2.35), 70); hit = (8.0, 4.5, .85); lay(s2, hit, 200)
v = [frozen(d_rig, d_body, acts['Idle'], 1, (9.3, -.1, 0), -90, 1, 'v0'), frozen(d_rig, d_body, acts['Death'], 10, (8.55, 4.5, 0), -90, 1, 'v1'), frozen(d_rig, d_body, acts['IdleShield'], 20, (9.9, 2.3, 0), -90, 1, 'v2')]
for o in (rig, body, d_rig, d_body): o.hide_render = True
bpy.ops.mesh.primitive_plane_add(size=60, location=(4, 0, 0)); g = bpy.context.object; m = bpy.data.materials.new('g'); m.use_nodes = True; t = m.node_tree; p = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); p.inputs['Roughness'].default_value = 1
def noise(scale, detail): n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; c = t.nodes.new('ShaderNodeTexCoord'); t.links.new(c.outputs['Object'], n.inputs['Vector']); return n
big, fine = noise(.35, 6), noise(9, 12); r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .38, .62; r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (.060, .048, .032, 1), (.105, .110, .045, 1)
r2 = t.nodes.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position, r2.color_ramp.elements[1].position = .30, .72; r2.color_ramp.elements[0].color, r2.color_ramp.elements[1].color = (.35, .35, .35, 1), (1.5, 1.5, 1.4, 1)
x = t.nodes.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; t.links.new(big.outputs[0], r.inputs[0]); t.links.new(fine.outputs[0], r2.inputs[0]); t.links.new(r.outputs[0], x.inputs[0]); t.links.new(r2.outputs[0], x.inputs[1]); t.links.new(x.outputs[0], p.inputs['Base Color'])
bump = t.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .5; bump.inputs['Distance'].default_value = .08; t.links.new(fine.outputs[0], bump.inputs['Height']); t.links.new(bump.outputs[0], p.inputs['Normal']); g.data.materials.append(m)
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.angle = math.radians(30); look = Vector((4.6, 2.3, .8)); az, el = math.radians(14), math.radians(42); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); c.location = look + d * 23; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
s.render.resolution_x, s.render.resolution_y = 1920, 1080; bpy.context.view_layer.update(); s.render.filepath = os.path.join(out, 'scene.png'); bpy.ops.render.render(write_still=True)


def spot(q): k = world_to_camera_view(s, c, Vector(q)); return [k.x * 1920, (1 - k.y) * 1080]


metre = spot((8, 4.5, 0)), spot((9, 4.5, 0)); tail = [spot((4.3 - i * .16, .15, 2.35 - .0 * i + .018 * i - .0045 * i * i)) for i in range(12)]
json.dump(dict(hit=spot(hit), foot=spot((8.3, 4.5, 0)), stone=spot((4.3, .15, 2.35)), tail=tail, metre=math.dist(*metre)), open(os.path.join(out, 'where.json'), 'w'))
g.hide_render = True                                                              # and the struck one for the sheet, at its scale: 200 pixels a metre of the rig
for o in s.objects: o.hide_render = o.type == 'MESH'
c.data.type = 'ORTHO'; az, el = math.radians(-66), math.radians(32); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); s.render.resolution_x = s.render.resolution_y = 520; c.data.ortho_scale = 2.6 * SIZE
one = v[1]; one.hide_render = False; one.matrix_world = Matrix.Rotation(math.radians(180), 4, 'Z'); c.location = Vector((0, 0, .7)) + d * 9; s.render.filepath = os.path.join(out, 'dwarf-struck.png'); bpy.ops.render.render(write_still=True)
