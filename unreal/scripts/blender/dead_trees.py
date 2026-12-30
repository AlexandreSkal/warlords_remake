"""Bare trees for the dead forest and the burning land of L_Terrains (T663).
  blender -b --python dead_trees.py -- <out-dir>
Grown by a few rules: a crooked trunk that forks, limbs that sag and claw up
again, twigs at their ends. Writes Dead_A..E.fbx, bark laid round the wood.
"""
import math
import os
import sys

import bpy
import numpy as np

out = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out, exist_ok=True)
# name: seed, height of the trunk (m), its radius, limbs, how far it leans, how much limbs rise
TREES = {"Dead_A": (4, 7.4, 0.34, 9, 0.10, 0.55), "Dead_B": (12, 6.4, 0.40, 10, 0.22, 0.30), "Dead_C": (23, 5.0, 0.30, 7, 0.50, 0.40),
         "Dead_D": (31, 4.2, 0.46, 4, 0.15, 0.60), "Dead_E": (47, 1.5, 0.07, 6, 0.40, 0.75)}
# per order of branch: rings along it, sides, how crooked
ORDERS = ((11, 9, 0.16), (8, 6, 0.30), (5, 4, 0.38), (3, 3, 0.40))


def unit(v):
    return v / max(np.linalg.norm(v), 1e-6)


class Tree:
    def __init__(self, seed):
        self.rng, self.verts, self.faces, self.uvs = np.random.default_rng(seed), [], [], []

    def tube(self, points, radii, sides):
        first, along = len(self.verts), 0.0
        side = unit(np.cross(points[1] - points[0], (0.3, 1.0, 0.2)))
        ridge = self.rng.uniform(0.82, 1.18, sides)  # old wood is not round
        for k, (p, r) in enumerate(zip(points, radii)):
            ahead = unit(points[min(k + 1, len(points) - 1)] - points[max(k - 1, 0)])
            side = unit(side - ahead * side.dot(ahead))
            other = np.cross(ahead, side)
            along += np.linalg.norm(p - points[max(k - 1, 0)])
            for s in range(sides):
                a = math.tau * s / sides
                self.verts.append(p + (side * math.cos(a) + other * math.sin(a)) * r * ridge[s])
            if k:
                for s in range(sides):
                    a, b = first + (k - 1) * sides, first + k * sides
                    n = (s + 1) % sides
                    self.faces.append((a + s, a + n, b + n, b + s))
                    before = along - np.linalg.norm(p - points[k - 1])
                    wide = 1 if sides > 4 else 0.4
                    self.uvs.append([(s / sides * wide, before / 2), ((s + 1) / sides * wide, before / 2), ((s + 1) / sides * wide, along / 2), (s / sides * wide, along / 2)])
        tip = len(self.verts)
        self.verts.append(points[-1] + unit(points[-1] - points[-2]) * radii[-1])
        last = tip - sides
        for s in range(sides):
            self.faces.append((last + s, last + (s + 1) % sides, tip))
            self.uvs.append([(0, 0), (0.1, 0), (0.05, 0.1)])

    def grow(self, order, start, ahead, long, radius, rise, limbs):
        rings, sides, crook = ORDERS[order]
        points, radii, p, d = [np.array(start)], [radius * (1.55 if order == 0 else 1.0)], np.array(start, float), unit(np.array(ahead, float))
        for k in range(1, rings):
            t = k / (rings - 1)
            pull = (0, 0, 0.10) if order == 0 else (0, 0, rise * (t - 0.35) * 0.8)  # limbs sag first, then claw up
            d = unit(d + self.rng.normal(0, crook, 3) + pull)
            p = p + d * long / (rings - 1)
            points.append(p.copy())
            radii.append(radius * (1 - 0.80 * t ** 0.9))
        self.tube(points, radii, sides)
        if order == len(ORDERS) - 1:
            return
        count = limbs if order == 0 else int(self.rng.integers(4, 7)) if order == 1 else int(self.rng.integers(2, 5))
        for c in range(count):
            t = (0.36 if order == 0 else 0.22) + (0.64 if order == 0 else 0.74) * (c + self.rng.uniform(0.1, 0.9)) / count
            at = t * (rings - 1)
            i = min(int(at), rings - 2)
            foot = points[i] * (1 - at + i) + points[i + 1] * (at - i)
            axis = unit(points[i + 1] - points[i])
            a = c * 2.39996 + self.rng.uniform(-0.5, 0.5)
            side = unit(np.cross(axis, (0.2, 1.0, 0.1)))
            out_ = side * math.cos(a) + np.cross(axis, side) * math.sin(a)
            way = unit(out_ + axis * self.rng.uniform(0.25, 0.8))
            thick = radius * (1 - 0.80 * t ** 0.9)
            self.grow(order + 1, foot, way, long * self.rng.uniform(0.42, 0.62) * (1.15 - 0.45 * t), thick * self.rng.uniform(0.48, 0.66), rise, 0)

    def roots(self, radius):
        for k in range(5):
            a = k * math.tau / 5 + self.rng.uniform(-0.4, 0.4)
            d = np.array((math.cos(a), math.sin(a), 0))
            long = radius * self.rng.uniform(3.2, 5.0)
            points = [np.array((0, 0, radius * 1.5)) + d * radius * 0.5, d * long * 0.45 + (0, 0, radius * 0.35), d * long + (0, 0, -radius * 0.6)]
            self.tube(points, [radius * 0.62, radius * 0.36, radius * 0.12], 5)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system, bpy.context.scene.unit_settings.scale_length = "METRIC", 0.01
bark = bpy.data.materials.new("bark")
for name, (seed, tall, radius, limbs, lean, rise) in TREES.items():
    t = Tree(seed)
    t.grow(0, (0, 0, -0.15), (lean, lean * 0.4, 1), tall, radius, rise, limbs)
    if radius > 0.2:
        t.roots(radius)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v * 100) for v in t.verts], [], t.faces)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array([c for f in t.uvs for c in f]).ravel())
    me.materials.append(bark)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, f"{name}.fbx"), use_selection=True, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_NONE", mesh_smooth_type="FACE", bake_anim=False)
    me.calc_loop_triangles()
    print(f"INFO {name}: {len(me.loop_triangles)} triangles, {[round(v / 100, 1) for v in o.dimensions]} m")
