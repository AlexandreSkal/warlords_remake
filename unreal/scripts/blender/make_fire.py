"""Real fire for the effects (T536), simulated by Blender and seen from the side as a camera would: what glows is hidden by
the soot in front of it. Two scenes: `jet`, one whole breath from the mouth to its last flames, and `lick`, flames that
climb from a body. pack_fire.py makes the sheets of content/effects/ of them.

  blender -b --factory-startup --python-exit-code 1 -P scripts/blender/make_fire.py -- <empty dir> <jet|lick> <seed> [cells]

Blender does not promise the same flames again, so the sheets are in git."""
import glob
import json
import math
import os
import random
import sys

import bpy
import numpy as np
import openvdb

OUT, SCENE, SEED = os.path.abspath(sys.argv[sys.argv.index("--") + 1]), *sys.argv[sys.argv.index("--") + 2:][:2]
SEED = int(SEED)
CELLS = int(sys.argv[sys.argv.index("--") + 4]) if len(sys.argv) > sys.argv.index("--") + 4 else 256
JET = SCENE == "jet"
T = json.loads(os.environ.get('FIRE_TRY', '{}'))
FRAMES = T.get('frames', 44 if JET else 100)
SIZE = (8.0, 4.0, 4.0) if JET else (2.0, 2.0, 4.0)
random.seed(SEED)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.frame_start, scene.frame_end, scene.render.fps = 1, FRAMES, 30
bpy.ops.mesh.primitive_cube_add(size=1)
room = bpy.context.object
room.scale = SIZE
bpy.ops.object.transform_apply(scale=True)
room.modifiers.new("fluid", "FLUID").fluid_type = "DOMAIN"
s = room.modifiers[0].domain_settings
s.domain_type, s.resolution_max, s.use_adaptive_domain = "GAS", CELLS, False
s.cache_directory, s.cache_type, s.cache_data_format = OUT, "ALL", "OPENVDB"
s.cache_frame_start, s.cache_frame_end = 1, FRAMES
s.use_adaptive_timesteps, s.cfl_condition, s.timesteps_max = True, 3, 6
s.vorticity, s.flame_vorticity, s.flame_smoke = (0.25, 0.9, 1.2) if JET else (0.15, 0.6, 0.6)
s.burning_rate = T.get('burn', 0.1 if JET else 0.28)
s.flame_max_temp, s.flame_ignition = 2.4, 1.2
s.alpha, s.beta = 0.1, T.get('beta', 0.5 if JET else 4.0)
clouds = bpy.data.textures.new("clouds", "CLOUDS")
clouds.noise_scale = 0.3


def source(radius, at, speed, fuel, on, offset):
    """Fuel that flows in at `at`; `on` are (frame, yes) marks."""
    bpy.ops.mesh.primitive_ico_sphere_add(radius=radius, subdivisions=3, location=at)
    blob = bpy.context.object
    blob.modifiers.new("fluid", "FLUID").fluid_type = "FLOW"
    w = blob.modifiers[0].flow_settings
    w.flow_type, w.flow_behavior, w.surface_distance = "FIRE", "INFLOW", 0.3
    w.fuel_amount, w.use_initial_velocity = fuel, True
    w.use_texture, w.noise_texture, w.texture_size, w.texture_offset = True, clouds, 0.35, offset
    for frame, yes in on:
        w.use_inflow = yes
        w.keyframe_insert("use_inflow", frame=frame)
    return w, speed


if JET:
    w, speed = source(T.get('r', 0.13), (-3.7, 0, 0), None, T.get('fuel', 1.6), [(1, True), (19, False)], SEED * 3.1)
    # The head shakes and the lungs push unevenly: that breaks the jet into rolls.
    for frame in range(1, 20):
        push = T.get('push', 110) * (1 + 0.22 * math.sin(frame * 1.9 + SEED)) * (0.75 if frame < 3 else 1)
        w.velocity_coord = (push, T.get('shake', 18) * math.sin(frame * 1.3 + SEED * 2) + random.uniform(-1.5, 1.5), T.get('shake', 9) * math.cos(frame * 1.7 + SEED) + random.uniform(-1.5, 1.5))
        w.keyframe_insert("velocity_coord", frame=frame)
        w.texture_offset = SEED * 3.1 + frame * 0.4
        w.keyframe_insert("texture_offset", frame=frame)
else:
    for i in range(16):  # patches of a body that burn, each with a rhythm of its own
        turn = i * 2.4 + SEED
        r = 0.42 * math.sqrt((i + 0.5) / 16)
        w, _ = source(random.uniform(0.07, 0.12), (r * math.cos(turn), r * math.sin(turn), -1.8 + random.uniform(0, 0.25)), None, random.uniform(0.8, 1.3), [(1, True)], SEED * 5.3 + i)
        for frame in range(1, FRAMES, 5):
            w.velocity_coord = (random.uniform(-0.7, 0.7), random.uniform(-0.7, 0.7), random.uniform(0.6, 2.2))
            w.keyframe_insert("velocity_coord", frame=frame)
            w.fuel_amount = random.uniform(0.35, 1.4)
            w.keyframe_insert("fuel_amount", frame=frame)
            w.texture_offset = SEED * 5.3 + i + frame * 0.13
            w.keyframe_insert("texture_offset", frame=frame)
bpy.context.view_layer.objects.active = room
room.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "fire.blend"))  # a bake needs a saved file
bpy.ops.fluid.bake_all()

shape = tuple(round(CELLS * v / max(SIZE)) for v in SIZE)


def cells(path, name):
    whole = np.zeros(shape, np.float32)
    if name in [g.name for g in openvdb.readAllGridMetadata(path)]:
        openvdb.read(path, name).copyToArray(whole)
    return whole


# Along the line of sight (y): light of the flame, dimmed by the soot before it; its mean heat; what it all covers.
LIGHT, HEAT, COVER = [], [], []
for path in sorted(glob.glob(os.path.join(OUT, "data", "*.vdb"))):
    flame, soot, heat = (cells(path, n) for n in ("flame", "density", "temperature"))
    step = 1 / shape[1]
    before = np.cumsum(soot, 1) - soot
    through = np.exp(-6.0 * step * before)
    glow = flame * through
    light = glow.sum(1) * step
    LIGHT.append(light)
    HEAT.append((glow * heat).sum(1) * step / (light + 1e-6))
    COVER.append(1 - np.exp(-6.0 * step * soot.sum(1)))
np.savez_compressed(os.path.join(OUT, "flat.npz"), light=np.array(LIGHT), heat=np.array(HEAT), cover=np.array(COVER))
print("FIRE", len(LIGHT), np.max(LIGHT), np.max(HEAT))
