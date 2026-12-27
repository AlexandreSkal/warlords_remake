"""Burning gas for the breath of the Dragon (T525): a ball of fuel bursts and burns out, simulated by Blender and flattened
along the line of sight. Two seeds, then pack_flames.py makes content/effects/flames.png of them; about a minute each.

  blender -b --factory-startup --python-exit-code 1 -P scripts/blender/make_flames.py -- <empty dir> <seed>
  python3 scripts/blender/pack_flames.py ../content/effects/flames.png <dir 1>/flat.npz <dir 2>/flat.npz     # seeds 1 and 2

Blender does not promise the same flames again, so the picture is in git. Then scripts/headless.sh scripts/ue/make_effects.py."""
import glob
import math
import os
import random
import sys

import bpy
import numpy as np
import openvdb

OUT, SEED = os.path.abspath(sys.argv[-2]), int(sys.argv[-1])
GRID, FRAMES, BLOBS = 96, 44, 26

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.frame_start, scene.frame_end, scene.render.fps = 1, FRAMES, 24
bpy.ops.mesh.primitive_cube_add(size=4)
room = bpy.context.object
room.modifiers.new("fluid", "FLUID").fluid_type = "DOMAIN"
s = room.modifiers[0].domain_settings
s.domain_type, s.resolution_max, s.use_adaptive_domain = "GAS", GRID, False
s.cache_directory, s.cache_type, s.cache_data_format = OUT, "ALL", "OPENVDB"
s.cache_frame_start, s.cache_frame_end = 1, FRAMES
s.vorticity, s.burning_rate, s.flame_smoke, s.flame_vorticity = 0.12, 0.12, 1, 0.8
s.flame_max_temp, s.flame_ignition, s.alpha, s.beta = 2, 1.2, 0.2, 0.25
s.use_adaptive_timesteps, s.cfl_condition, s.timesteps_max = True, 2, 8
clouds = bpy.data.textures.new("clouds", "CLOUDS")
clouds.noise_scale = 0.25
random.seed(SEED)
for i in range(BLOBS):  # evenly on a ball, each flies outwards at its own speed
    z, turn = 1 - 2 * (i + 0.5) / BLOBS, i * 2.39996 + SEED
    r = math.sqrt(1 - z * z)
    out = (r * math.cos(turn), r * math.sin(turn), z)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(0.12, 0.24), subdivisions=3, location=[0.38 * c for c in out])
    blob = bpy.context.object
    blob.modifiers.new("fluid", "FLUID").fluid_type = "FLOW"
    w = blob.modifiers[0].flow_settings
    w.flow_type, w.flow_behavior, w.surface_distance = "FIRE", "INFLOW", 0.5
    w.fuel_amount, w.use_initial_velocity = random.uniform(0.9, 1.5), True
    fast = 6.5 * random.uniform(0.45, 1.25)
    w.velocity_coord = [fast * c + random.uniform(-0.8, 0.8) for c in out]
    w.use_texture, w.noise_texture, w.texture_size, w.texture_offset = True, clouds, 0.5, SEED * 3.1 + i
    w.use_inflow = True
    w.keyframe_insert("use_inflow", frame=1)
    w.use_inflow = False
    w.keyframe_insert("use_inflow", frame=random.randint(4, 9))
bpy.context.view_layer.objects.active = room
room.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "flames.blend"))  # a bake needs a saved file
bpy.ops.fluid.bake_all()


def flat(path, name):
    if name not in [g.name for g in openvdb.readAllGridMetadata(path)]:
        return np.zeros((GRID, GRID), np.float32)
    cells = np.zeros((GRID,) * 3, np.float32)
    openvdb.read(path, name).copyToArray(cells)
    return cells.sum(1) / GRID


files = sorted(glob.glob(os.path.join(OUT, "data", "*.vdb")))
np.savez(os.path.join(OUT, "flat.npz"), F=np.array([flat(f, "flame") for f in files]), D=np.array([flat(f, "density") for f in files]))
print("FLAMES", len(files))
