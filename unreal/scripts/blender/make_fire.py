"""Real fire for the effects (T536), simulated by Blender and seen from the side as a camera would: what glows is hidden by
the soot in front of it. Three scenes: `jet`, a thin stream that never ends, as it leaves a mouth; `billow`, a ball of fire
that boils and turns to smoke, as where the jet strikes (T586); `lick`, flames that climb from a body. pack_fire.py makes
the sheets of content/effects/ of them.

  blender -b --factory-startup --python-exit-code 1 -P scripts/blender/make_fire.py -- <empty dir> <jet|billow|lick> <seed> [cells]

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
JET, BILLOW = SCENE == "jet", SCENE == "billow"
T = json.loads(os.environ.get('FIRE_TRY', '{}'))
FRAMES = T.get('frames', 60 if JET else 34 if BILLOW else 100)
SIZE = (4.0, 1.2, 1.2) if JET else (3.2, 3.2, 3.2) if BILLOW else (2.0, 2.0, 4.0)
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
s.vorticity, s.flame_vorticity, s.flame_smoke = T.get('swirl', (0.3, 0.8, 0.5) if JET else (0.35, 1.0, 1.6) if BILLOW else (0.15, 0.6, 0.6))
s.burning_rate = T.get('burn', 0.07 if JET else 0.1 if BILLOW else 0.28)
s.flame_max_temp, s.flame_ignition = 2.4, 1.2
s.alpha, s.beta = 0.1, T.get('beta', 0.0 if JET else 1.5 if BILLOW else 4.0)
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
    clouds.noise_scale = 0.12
    w, _ = source(T.get('r', 0.05), (-1.93, 0, 0), None, T.get('fuel', 1.5), [(1, True)], SEED * 3.1)
    # Lungs push unevenly and the throat trembles: that tears the edge of the jet into tongues.
    for frame in range(1, FRAMES + 1):
        shake = T.get('shake', 3.0)
        w.velocity_coord = (T.get('push', 60) * random.uniform(0.8, 1.15), random.uniform(-shake, shake), random.uniform(-shake, shake))
        w.keyframe_insert("velocity_coord", frame=frame)
        w.texture_offset = SEED * 3.1 + frame * 0.7
        w.keyframe_insert("texture_offset", frame=frame)
elif BILLOW:
    # Lumps of fuel all round one place that fly apart and swell into each other.
    lumps = T.get('lumps', 15)
    for i in range(lumps):
        up = 1 - 2 * (i + 0.5) / lumps
        turn = i * 2.4 + SEED + random.uniform(-0.3, 0.3)
        way = (math.cos(turn) * math.sqrt(1 - up * up), math.sin(turn) * math.sqrt(1 - up * up), up)
        far = random.uniform(0.12, 0.3)
        w, _ = source(random.uniform(0.11, 0.2), tuple(far * v for v in way), None, random.uniform(1.0, 1.8), [(1, True), (random.randint(3, 8), False)], SEED * 5.3 + i)
        w.velocity_coord = tuple(T.get('burst', 9.0) * random.uniform(0.5, 1.4) * v for v in way)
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


def seen(a):
    """Turned so that the second axis runs along the line of sight of the game camera, 38 degrees down (BILLOW only)."""
    if not BILLOW:
        return a
    n = a.shape[1]
    down = math.radians(38)
    y, z = (v - (n - 1) / 2 for v in np.meshgrid(np.arange(n), np.arange(n), indexing="ij"))  # y goes away from the eye, z up
    fy, fz = (v + (n - 1) / 2 for v in (y * math.cos(down) + z * math.sin(down), -y * math.sin(down) + z * math.cos(down)))
    iy, iz = (np.clip(np.floor(v).astype(int), 0, n - 2) for v in (fy, fz))
    ty, tz = np.clip(fy - iy, 0, 1).astype(np.float32), np.clip(fz - iz, 0, 1).astype(np.float32)
    return (a[:, iy, iz] * (1 - ty) + a[:, iy + 1, iz] * ty) * (1 - tz) + (a[:, iy, iz + 1] * (1 - ty) + a[:, iy + 1, iz + 1] * ty) * tz


# Along the line of sight (y): light of the flame, dimmed by the soot before it; its mean heat; what it all covers.
# Thick fire hides itself too: only its skin is seen, with dark creases, and that gives it volume (T586).
SELF = T.get('self', 5.0 if JET else 9.0 if BILLOW else 0.0)
LIGHT, HEAT, COVER, DEPTH = [], [], [], []
for path in sorted(glob.glob(os.path.join(OUT, "data", "*.vdb"))):
    flame, soot, heat = (seen(cells(path, n)) for n in ("flame", "density", "temperature"))
    step = SIZE[1] / 4 / shape[1] if SELF else 1 / shape[1]
    thick = 6.0 * soot + SELF * 4 * flame if SELF else 6.0 * soot
    before = np.cumsum(thick, 1) - thick
    through = np.exp(-step * before)
    glow = flame * through
    light = glow.sum(1) * step
    LIGHT.append(light)
    HEAT.append((glow * heat).sum(1) * step / (light + 1e-6))
    COVER.append(1 - np.exp(-step * thick.sum(1)))
    DEPTH.append((through > 0.6).sum(1) / shape[1])
np.savez_compressed(os.path.join(OUT, "flat.npz"), light=np.array(LIGHT), heat=np.array(HEAT), cover=np.array(COVER), depth=np.array(DEPTH))
print("FIRE", len(LIGHT), np.max(LIGHT), np.max(HEAT))
