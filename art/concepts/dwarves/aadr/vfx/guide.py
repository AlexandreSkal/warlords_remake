"""Guides for the fire of the Dragon: the real model with its mouth on the line of the fire, plain bodies and a plain jet (T581).

blender -b <dragon-clips.blend> -P guide.py -- <out dir>
Writes moment.png (portrait, one moment of the sheet), battle.png (game camera, 17 m wide), mouth.png (side of the head)
and the same three without the jet (*-bare.png). Prints the measures of the mouth.
"""
import math, os, sys
import bpy
from mathutils import Matrix, Quaternion, Vector as V

out = os.path.abspath(sys.argv[sys.argv.index('--') + 1]); os.makedirs(out, exist_ok=True)
FRAME = 25                                      # middle of the breath, 18 to 32
AIM = V((0, -8.0, .35))                         # range 4 cells = 8 m from the middle of the Dragon, at the belly of a dwarf
LIPS, SPREAD = .17, 3.0                         # metres: the jet at the lips, the burst on the ground (splash reaches 1.5 cells = 3 m around)

s = bpy.context.scene; rig = bpy.data.objects['Armature']; rig.animation_data.action = bpy.data.actions['Attack']; s.frame_set(FRAME)
pose = {b.name: b.matrix_basis.copy() for b in rig.pose.bones}; rig.animation_data.action = None
for n, m in pose.items(): rig.pose.bones[n].matrix_basis = m
body = max((o for o in bpy.data.objects if o.type == 'MESH' and o.find_armature() == rig), key=lambda o: len(o.data.vertices))
for o in bpy.data.objects:
    if o not in (body, rig): o.hide_render = True
low = {i for i, d in enumerate(body.data.attributes['jaw'].data) if d.value == 1}; co = [v.co for v in body.data.vertices]
tip_low = min(low, key=lambda i: co[i].y); tip_up = min((i for i in range(len(co)) if i not in low), key=lambda i: co[i].y)

def mouth():
    bpy.context.view_layer.update(); e = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh()
    a, b = (body.matrix_world @ m.vertices[i].co for i in (tip_up, tip_low)); e.to_mesh_clear()
    return a, b, rig.matrix_world @ rig.pose.bones['jaw'].head

def turn(name, q):
    b = rig.pose.bones[name]; at = b.matrix.translation.copy(); b.matrix = Matrix.Translation(at) @ q.to_matrix().to_4x4() @ Matrix.Translation(-at) @ b.matrix; bpy.context.view_layer.update()

def off():
    a, b, h = mouth(); return ((a + b) / 2 - h).rotation_difference(AIM - h)
a, b, h = mouth(); print(f'MEASURE clip: opens {(a - b).length * 100:.0f} cm, {math.degrees(off().angle):.0f} degrees off the line of the fire')
turn('neck_02', Quaternion().slerp(off(), .4))
for _ in range(6): turn('head', off())
a, b, h = mouth(); lips = (a + b) / 2; way = (AIM - h).normalized()
print(f'MEASURE put right: opens {(a - b).length * 100:.0f} cm, {math.degrees(off().angle):.1f} degrees off, lips {[round(x, 2) for x in lips]}, {math.degrees(math.asin(-way.z)):.0f} degrees down, {(AIM - lips).length:.1f} m to the target')

def mat(name, colour, glow=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = (*colour, 1); p.inputs['Roughness'].default_value = 1
    if glow: p.inputs['Emission Color'].default_value = (*colour, 1); p.inputs['Emission Strength'].default_value = glow
    return m
fire, earth, enemy, ours = mat('fire', (1, .3, .02), 1), mat('earth', (.13, .14, .08)), mat('enemy', (.35, .33, .3)), mat('ours', (.05, .12, .35))
def put(o, m): o.data.materials.clear(); o.data.materials.append(m); return o
bpy.ops.mesh.primitive_plane_add(size=80); ground = put(bpy.context.object, earth)
jet = []
def rod(p, q, r1, r2):
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=r1, radius2=r2, depth=(q - p).length, location=(p + q) / 2, rotation=(q - p).to_track_quat('Z', 'Y').to_euler()); jet.append(put(bpy.context.object, fire))
knee = lips.lerp(AIM, .62)
rod(h.lerp(lips, .35), knee, LIPS / 2 * .8, .24); rod(knee, AIM, .24, .75)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, AIM.y - .3, .25)); o = put(bpy.context.object, fire); o.scale = (SPREAD / 2, SPREAD / 2, .75); jet.append(o)
def man(x, y, m):
    bpy.ops.mesh.primitive_cylinder_add(radius=.3, depth=1.1, location=(x, y, .55)); a = put(bpy.context.object, m)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.2, location=(x, y, 1.25)); return [a, put(bpy.context.object, m)]
foes = [p for x, y in ((-.9, -7.2), (.4, -7.5), (1.3, -8.1), (-.2, -8.5), (-1.4, -8.6), (.9, -9.3), (-.7, -9.8), (2.5, -9.2), (-2.6, -9.6)) for p in man(x, y, enemy)]
friends = [p for x, y in ((4.2, -1.5), (5.2, -3.2), (-4.2, -1.2), (-5.2, .4), (3.6, -5.2)) for p in man(x, y, ours)]

w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .53, .56, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 2.4; sun.rotation_euler = (math.radians(42), 0, math.radians(35))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'
s.render.engine = 'BLENDER_EEVEE'; s.view_settings.view_transform = 'Standard'; s.eevee.taa_render_samples = 16; s.render.film_transparent = False

def shot(name, az, el, at, wide, size, people=True):
    az, el = math.radians(az), math.radians(el); d = V((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    cam.location = V(at) + d * 30; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); s.render.resolution_x, s.render.resolution_y = size
    cam.data.ortho_scale = wide * max(size) / size[0]
    for o in foes + friends: o.hide_render = not people
    ground.hide_render = name == 'mouth'
    for tail, hide in (('', False), ('-bare', True)):
        for o in jet: o.hide_render = hide
        s.render.filepath = f'{out}/{name}{tail}.png'; bpy.ops.render.render(write_still=True)

shot('moment', -14, 38, (0, -4.2, .9), 7.4, (1024, 1536))
shot('battle', 48, 38, (0, -3.5, 1.5), 17.5, (1672, 941))
shot('mouth', -90, 0, tuple(lips + V((0, .25, 0))), 1.7, (1536, 1024), False)
