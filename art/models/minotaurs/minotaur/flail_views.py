"""The Minotaur's flail from four sides (T296). The image generator refused it.

    blender -b --factory-startup -P flail_views.py -- <output folder> [size] [samples]

Sizes in cm, measured on concept/option-a (Minotaur 2.10 m). It hangs straight
on Z: grip on top, five links, ball. Front is -Y; his left side is +X.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector, noise

GRIP_R, GRIP_LEN = 4.9, 42
LINK_W, LINK_H, ROD = 12.0, 16.4, 1.75    # outer width, outer height, rod radius
PITCH = LINK_H - 4 * ROD                   # links pulled tight
BALL_R, STUD_R, STUD_LEN = 14.8, 3.0, 5.0


def material(name, dark, light, rough, metal, grain=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, link = m.node_tree.nodes, m.node_tree.links
    shader = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
    where = n.new('ShaderNodeTexCoord').outputs['Object']
    if grain:
        scale = n.new('ShaderNodeMapping')
        scale.inputs['Scale'].default_value = grain
        link.new(where, scale.inputs[0])
        where = scale.outputs[0]
    clouds = n.new('ShaderNodeTexNoise')
    clouds.inputs['Scale'].default_value = 0.16
    clouds.inputs['Detail'].default_value = 5
    link.new(where, clouds.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.35, 0.7
    ramp.color_ramp.elements[0].color = (*dark, 1)
    ramp.color_ramp.elements[1].color = (*light, 1)
    link.new(clouds.outputs[0], ramp.inputs[0])
    link.new(ramp.outputs[0], shader.inputs['Base Color'])
    shader.inputs['Roughness'].default_value = rough
    shader.inputs['Metallic'].default_value = metal
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.25
    bump.inputs['Distance'].default_value = 0.6
    link.new(clouds.outputs[0], bump.inputs['Height'])
    link.new(bump.outputs[0], shader.inputs['Normal'])
    return m


def finish(obj, mat):
    obj.data.materials.append(mat)
    for face in getattr(obj.data, 'polygons', []):
        face.use_smooth = True
    return obj


def lathe(name, profile, mat, at=(0, 0, 0), direction=(0, 0, 1)):
    """Solid of revolution from (radius, height) points."""
    steps, verts, faces = 64, [], []
    for r, h in profile:
        verts += [(r * math.cos(2 * math.pi * i / steps), r * math.sin(2 * math.pi * i / steps), h)
                  for i in range(steps)]
    for k in range(len(profile) - 1):
        for i in range(steps):
            j = (i + 1) % steps
            faces.append((k * steps + i, k * steps + j, (k + 1) * steps + j, (k + 1) * steps + i))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = at
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(direction))
    return finish(obj, mat)


def link(z, turned, mat, width=LINK_W, height=LINK_H):
    """Oval ring of round rod with its centre at height z."""
    r, straight = width / 2 - ROD, (height - width) / 2
    points = []
    for i in range(48):
        a = 2 * math.pi * i / 48
        points.append((r * math.cos(a), 0, r * math.sin(a) + math.copysign(straight, math.sin(a) or 1)))
    curve = bpy.data.curves.new('link', 'CURVE')
    curve.dimensions, curve.bevel_depth, curve.bevel_resolution = '3D', ROD, 8
    line = curve.splines.new('POLY')
    line.points.add(len(points) - 1)
    for p, co in zip(line.points, points):
        p.co = (*co, 1)
    line.use_cyclic_u, line.use_smooth = True, True
    obj = bpy.data.objects.new('link', curve)
    bpy.context.collection.objects.link(obj)
    obj.location.z = z
    obj.rotation_euler.z = math.pi / 2 if turned else 0
    curve.materials.append(mat)
    return obj


def build():
    bronze = material('bronze', (0.042, 0.022, 0.011), (0.150, 0.084, 0.040), 0.5, 0.45)
    worn = material('worn bronze', (0.110, 0.060, 0.028), (0.26, 0.155, 0.075), 0.45, 0.45)
    wood = material('wood', (0.030, 0.014, 0.007), (0.170, 0.088, 0.040), 0.8, 0, (3.0, 3.0, 0.22))

    # Grip: a plain round stick, a little thicker at the ends, bronze cap below.
    r = GRIP_R
    lathe('grip', [(0, GRIP_LEN), (r - 0.8, GRIP_LEN), (r + 0.1, GRIP_LEN - 0.9), (r + 0.3, GRIP_LEN - 3),
                   (r - 0.3, GRIP_LEN - 10), (r - 0.4, 20), (r, 6), (r, 0)], wood)
    lathe('cap', [(r, 7), (r + 0.5, 6.9), (r + 0.8, 6.5), (r + 0.8, 5.4), (r + 0.5, 5), (r + 0.5, 0.6),
                  (r - 0.3, -0.6), (0, -0.8)], bronze)
    # The ring under the cap is a turned link half sunk in it; the chain follows.
    z = -0.6
    link(z, True, bronze, 11, 13)
    z += -13 / 2 + 2 * ROD - LINK_H / 2
    for i in range(5):
        link(z - i * PITCH, i % 2 == 1, bronze)
    z += -4 * PITCH - LINK_H / 2 + 2 * ROD       # inner bottom of the last link
    ring_centre = z + 2 * ROD - 13 / 2
    link(ring_centre, True, bronze, 11, 13)
    centre = ring_centre - 1 - BALL_R
    lathe('collar', [(6.6, -1.2), (6.9, 0.2), (6.2, 1.1), (0, 1.3)], bronze, (0, 0, centre + BALL_R - 1.4))

    bpy.ops.mesh.primitive_uv_sphere_add(segments=192, ring_count=96, radius=BALL_R, location=(0, 0, centre))
    ball = bpy.context.object
    for v in ball.data.vertices:                 # hammered by hand, never deeper than 4 mm
        v.co *= 1 + 0.024 * (noise.noise(v.co * 0.17) - 0.25 * abs(noise.noise(v.co * 0.4)))
    finish(ball, bronze)
    s = math.sqrt(0.5)
    studs = [(0, -1, 0), (0, 1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, -1)]
    studs += [(x * s, y * s, up * s) for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)) for up in (1, -1)]
    for d in studs:
        lathe('stud', [(STUD_R + 0.5, -0.6), (STUD_R + 0.4, 0.3), (STUD_R, 0.7), (STUD_R * 0.5, STUD_LEN - 1.1),
                       (STUD_R * 0.28, STUD_LEN - 0.3), (0, STUD_LEN)], worn,
              Vector((0, 0, centre)) + Vector(d) * (BALL_R - 0.3), d)
    return GRIP_LEN, centre - BALL_R - STUD_LEN + 0.3


def main():
    args = sys.argv[sys.argv.index('--') + 1:]
    out = Path(args[0])
    size, samples = int(args[1]) if len(args) > 1 else 2048, int(args[2]) if len(args) > 2 else 96
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    top, bottom = build()
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples, scene.cycles.use_denoising = samples, True
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.film_transparent = True
    scene.view_settings.view_transform = 'Standard'
    world = scene.world = bpy.data.worlds.new('even light')
    world.use_nodes = True
    sky = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
    sky.inputs[0].default_value, sky.inputs[1].default_value = (1, 1, 1, 1), 0.6

    camera = bpy.data.objects.new('camera', bpy.data.cameras.new('camera'))
    camera.data.type, camera.data.ortho_scale = 'ORTHO', (top - bottom) / 0.9
    camera.data.clip_end = 2000
    lamp = bpy.data.objects.new('lamp', bpy.data.lights.new('lamp', 'SUN'))
    lamp.data.energy, lamp.data.angle = 3.2, 1.0
    for obj in (camera, lamp):
        scene.collection.objects.link(obj)
    scene.camera = camera
    middle = (top + bottom) / 2
    # The soft lamp turns with the camera, so the light is the same in every view.
    for name, yaw in (('front', 0), ('left', 90), ('back', 180), ('right', 270)):
        a = math.radians(yaw)
        camera.location = (300 * math.sin(a), -300 * math.cos(a), middle)
        camera.rotation_euler = (math.pi / 2, 0, a)
        lamp.rotation_euler = (math.radians(50), 0, a - 0.35)
        scene.render.filepath = str(out / f'{name}.png')
        bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main()
