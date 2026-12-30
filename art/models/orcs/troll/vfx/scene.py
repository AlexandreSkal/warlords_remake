"""Pictures for in-game.png and the strike of the sheet (T679): two Trolls and three Dwarf Infantry seen by a camera like that of the match, all at their size in the game.

blender -b <troll-clips.blend> --python-exit-code 1 -P scene.py -- <dwarf-infantry-clips.blend> <grass.jpg> <soil.jpg> <out dir>
writes scene.png, struck.png, dwarf-struck.png, stone-sunk.png, stone-miss.png and where.json (places on the pictures)
"""
import json, math, os, random, sys
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

dwarfs, *grounds, out = sys.argv[-4:]; s = bpy.context.scene; SIZE = 1.53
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


def clods(at, away, n, far, size, seed, low=-9.):
    """Lit pieces of earth in the air round at, most of them along away: a few large, many small."""
    r = random.Random(seed); o = []
    for i in range(n):
        q = r.uniform(.055, .085) if i % 6 == 0 else r.uniform(.012, .038); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=q * size); c = bpy.context.object
        for v in c.data.vertices: v.co *= 1 + .5 * noise.noise(v.co * (1.6 / (q * size)) + Vector((i * 3.1, 0, 0)))
        d = Vector((r.gauss(0, .6), r.gauss(0, .6), r.gauss(.35, .5))).normalized() + Vector(away); p = Vector(at) + d * far * r.uniform(.35, 1); p.z = max(p.z, low); c.location = p; c.data.materials.append(EARTH); o.append(c)
    return o


def only(names, name, w, h=None):
    """These alone, on nothing."""
    was = {x: x.hide_render for x in s.objects}
    for x in s.objects: x.hide_render = x.type == 'MESH' and x not in names
    s.render.resolution_x, s.render.resolution_y = w, h or w; s.render.filepath = os.path.join(out, name + '.png'); bpy.ops.render.render(write_still=True)
    for x, k in was.items(): x.hide_render = k


EARTH = bpy.data.materials.new('earth'); EARTH.use_nodes = True; q = next(n for n in EARTH.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); q.inputs['Base Color'].default_value = (.075, .050, .032, 1); q.inputs['Roughness'].default_value = 1
for i in {n.image for m in d_body.data.materials for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.name.endswith('_BC')}:        # the enemy wears red: his blue cloth and shield
    p = np.empty(i.size[0] * i.size[1] * 4, np.float32); i.pixels.foreach_get(p); p = p.reshape(-1, 4); k = p[:, 2] > p[:, 0] * 1.25; p[k, 0], p[k, 1], p[k, 2] = p[k, 2] * 1.15, p[k, 0] * .55, p[k, 0] * .5; i.pixels.foreach_set(p.ravel()); i.update()


def struck(place, turn, lean, high):
    """He is knocked back, and the boulder touches him: the way to him is measured."""
    o = frozen(d_rig, d_body, acts['Death'], 9, (0, 0, 0), turn, 1, 'struck'); way = Matrix.Rotation(math.radians(turn), 4, 'Z') @ Vector((0, 1, 0))        # away from the blow
    o.matrix_world = Matrix.Translation(Vector(place)) @ Matrix.Rotation(math.radians(lean), 4, Vector((0, 0, 1)).cross(way)) @ o.matrix_world; bpy.context.view_layer.update(); tree = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
    side = way.cross(Vector((0, 0, 1))); near = min((h[3] for a in np.linspace(-.16, .16, 9) for b in np.linspace(-.16, .16, 9) if (h := tree.ray_cast(Vector(place) + Vector((0, 0, high + b)) + side * a - way * 3, way))[0]), default=3)
    return o, Vector(place) + Vector((0, 0, high)) - way * (3 - near + .20), way


FACE = 90                                                                        # they throw along +X; the poses fit the way the boulder has gone
a = frozen(rig, body, bpy.data.actions['Attack'], 28, (0, 0, 0), FACE, SIZE, 'a'); b = frozen(rig, body, bpy.data.actions['Attack'], 34, (1.2, 4.6, 0), FACE, SIZE, 'b')
v1, hit, way = struck((8.75, 4.55, 0), -90, 16, .98); s1, s2 = stone(), stone(); lay(s1, (4.6, .15, 2.35), 70); lay(s2, hit, 200)
touch = hit + way * .24; front = clods(touch, -way * .75 + Vector((0, 0, .35)), 38, .58, 1, 5)
v = [frozen(d_rig, d_body, acts['Idle'], 1, (9.3, -.1, 0), -90, 1, 'v0'), frozen(d_rig, d_body, acts['IdleShield'], 20, (9.9, 2.3, 0), -90, 1, 'v2')]
for o in (rig, body, d_rig, d_body): o.hide_render = True
bpy.ops.mesh.primitive_plane_add(size=60, location=(4, 0, 0)); g = bpy.context.object; m = bpy.data.materials.new('g'); m.use_nodes = True; t = m.node_tree; p = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); p.inputs['Roughness'].default_value = 1; c = t.nodes.new('ShaderNodeTexCoord')
def ground(path, scale): k = t.nodes.new('ShaderNodeMapping'); k.inputs['Scale'].default_value = (scale,) * 3; i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(path); t.links.new(c.outputs['Object'], k.inputs['Vector']); t.links.new(k.outputs[0], i.inputs['Vector']); return i
grass, soil = ground(grounds[0], .22), ground(grounds[1], .25); big = t.nodes.new('ShaderNodeTexNoise'); big.inputs['Scale'].default_value = .30; big.inputs['Detail'].default_value = 8; t.links.new(c.outputs['Object'], big.inputs['Vector']); r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .50, .62; t.links.new(big.outputs[0], r.inputs[0])
x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; t.links.new(r.outputs[0], x.inputs[0]); t.links.new(grass.outputs[0], x.inputs[6]); t.links.new(soil.outputs[0], x.inputs[7]); dim = t.nodes.new('ShaderNodeVectorMath'); dim.operation = 'SCALE'; dim.inputs['Scale'].default_value = .85; t.links.new(x.outputs[2], dim.inputs[0]); t.links.new(dim.outputs[0], p.inputs['Base Color']); g.data.materials.append(m)
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.angle = math.radians(30); look = Vector((4.6, 2.3, .8)); az, el = math.radians(14), math.radians(42); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); c.location = look + d * 23; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
s.render.resolution_x, s.render.resolution_y = 1920, 1080; bpy.context.view_layer.update(); s.render.filepath = os.path.join(out, 'scene.png'); bpy.ops.render.render(write_still=True)


def spot(q): k = world_to_camera_view(s, c, Vector(q)); return [k.x * 1920, (1 - k.y) * 1080]


tail = [spot((4.6 - i * .16, .15, 2.35 + .018 * i - .0045 * i * i)) for i in range(12)]; place = dict(hit=spot(hit), touch=spot(touch), foot=spot((8.6, 4.55, 0)), tail=tail, metre=math.dist(spot((8, 4.5, 0)), spot((9, 4.5, 0))))
only([v1, s2] + front, 'struck', 1920, 1080)
c.data.type = 'ORTHO'; az, el = math.radians(-66), math.radians(32); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); c.data.ortho_scale = 2.6 * SIZE        # for the sheet, at its scale: 200 pixels a metre of the rig
for o in front + [v1]: o.hide_render = True
turn = 90 - 66 - 90; way0 = Vector((math.cos(math.radians(0)), 0, 0)); v1, hit, way = struck((0, 0, 0), 180, 16, .98); s3 = stone(); lay(s3, hit, 200); touch = hit + way * .24; some = clods(touch, -way * .75 + Vector((0, 0, .35)), 38, .58, 1, 5); c.location = Vector((0, 0, .7)) + d * 9; only([v1, s3] + some, 'dwarf-struck', 520); bpy.context.view_layer.update()
k = world_to_camera_view(s, c, touch); place['sheet'] = [k.x * 520 - 260, (1 - k.y) * 520 - 260]


def cut(high, turn):
    """The boulder with its lower part under the ground, which lies at 0."""
    import bmesh
    o = stone(); lay(o, (0, 0, high), turn); bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True); bm.to_mesh(o.data); bm.free(); o.matrix_world = Matrix(); return o


def rim(across, n, size, seed):
    """Earth pushed up round it."""
    r = random.Random(seed); o = []
    for i in range(n): w = i / n * 6.283 + r.uniform(-.1, .1); o += clods((math.cos(w) * across, math.sin(w) * across, 0), (0, 0, 0), 1, .03, size * r.uniform(.5, 1.1), seed + i)
    return o


c.location = Vector((0, 0, 0)) + d * 9; c.data.ortho_scale = 1.3 * SIZE
only([cut(.02, 50)] + rim(.30, 44, .95, 40), 'stone-sunk', 260); only([cut(.20, 170)] + rim(.27, 20, .7, 90) + clods((0, 0, .1), (.4, 0, .5), 16, .45, .8, 12, .03), 'stone-miss', 260)
json.dump(place, open(os.path.join(out, 'where.json'), 'w'))
