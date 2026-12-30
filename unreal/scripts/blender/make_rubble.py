"""What is left of a destroyed building (T452): its own walls, broken. The finished house of SourceArt/<Name> is cut into
uneven pieces; those at its foot stay as a ragged ring of walls, some of the others lie in a heap on and among them. Same pictures, colours and marks as the house, so it needs no material of its own.

  blender -b --factory-startup --python-exit-code 1 -P scripts/blender/make_rubble.py -- WarlordsSpike/SourceArt/<Name> [picture.png] [--no-rods]

--no-rods leaves out the thin things, as weapon racks and studs: made as thick as a wall they look like lumps (Workshop).
Then scripts/headless.sh "scripts/ue/import_building.py <Name> --rubble"."""
import json
import math
import os
import random
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index("--") + 1:]
NO_RODS = "--no-rods" in args
args = [a for a in args if a != "--no-rods"]
SRC, NAME = args[0].rstrip("/"), os.path.basename(args[0].rstrip("/"))
INFO = os.path.join(SRC, "building.json")
PICTURES = json.load(open(INFO)).get("pictures", NAME) if os.path.exists(INFO) else NAME  # those it shares with others (T607)
MOST = 7000        # triangles
PIECES = 95        # cuts of the whole house
THICK = .035       # of a wall, as a share of the width
rnd = random.Random(NAME)
CLOCK = time.time()

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.scale_length = 0.01  # as building_fbx.py wrote it
bpy.ops.import_scene.fbx(filepath=os.path.join(SRC, f"SM_{NAME}.fbx"), use_custom_normals=True)
for o in list(bpy.data.objects):
    if o.name.startswith("UCX_") or o.type != "MESH":
        bpy.data.objects.remove(o)
house = [o for o in bpy.data.objects]
bpy.ops.object.select_all(action="DESELECT")
for o in house:
    o.select_set(True)
bpy.context.view_layer.objects.active = house[0]
if len(house) > 1:
    bpy.ops.object.join()
house = bpy.context.view_layer.objects.active
OUT = house.matrix_world.copy()
unit = max(abs(house.dimensions.x), abs(house.dimensions.y))
# From here on the house is 10 units wide.
GROW = 10 / unit
house.data.transform(Matrix.Scale(GROW, 4) @ OUT)
house.matrix_world = Matrix()


def without_rods(me):
    """Takes out what hangs together and is thinner than a third of a unit in two directions."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002)
    seen, out = set(), []
    for first in bm.verts:
        if first in seen:
            continue
        seen.add(first)
        part = [first]
        for v in part:
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in seen:
                    seen.add(w)
                    part.append(w)
        c = np.array([v.co for v in part])
        c = c - c.mean(0)
        along = c @ np.linalg.svd(c, full_matrices=False)[2].T
        if np.sort(np.ptp(along, axis=0))[1] < .33:
            out += part
    bmesh.ops.delete(bm, geom=out, context="VERTS")
    bm.to_mesh(me)
    bm.free()


if NO_RODS:
    without_rods(house.data)
co = np.array([v.co for v in house.data.vertices])
lo, hi = co.min(0), co.max(0)
print("house", lo / GROW, hi / GROW, len(house.data.polygons), [u.name for u in house.data.uv_layers])
high = hi[2]
middle = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0))

# Seeds lie on the surface, more of them low, where the ruin is seen; flat cells break into flat pieces.
print(f"read {time.time() - CLOCK:.0f} s", flush=True)
points = []
areas = np.array([p.area for p in house.data.polygons])
centres = np.array([p.center for p in house.data.polygons])
REACH = np.array([max((house.data.vertices[v].co - p.center).length for v in p.vertices) for p in house.data.polygons])
near = areas * np.where(centres[:, 2] < .3 * high, 2.2, 1)
picks = np.random.default_rng(len(NAME) * 7 + 3).choice(len(areas), size=2000, p=near / near.sum())
for i in picks:
    p = Vector(centres[i])
    if all((p - q).length > .75 for q in points):
        points.append(p)
    if len(points) >= PIECES:
        break


def ragged(p):
    """How high the walls still stand on this side."""
    a = math.atan2(p.y - middle.y, p.x - middle.x)
    return high * (.13 + .07 * math.sin(a * 2 + 1) + .05 * math.sin(a * 5 + 2.3)) + rnd.uniform(-.2, .3)


def cell(i):
    """The piece of the house nearest to one seed, a thick wall."""
    bm = bmesh.new()
    bm.from_mesh(house.data)
    p = points[i]
    bm.faces.ensure_lookup_table()
    far = np.linalg.norm(centres - np.array(p), axis=1) - REACH > 2.6
    bmesh.ops.delete(bm, geom=[bm.faces[k] for k in np.nonzero(far)[0]], context="FACES")  # most of the house: the cuts are quick then
    for q in sorted((q for q in points if q is not p), key=lambda q: (q - p).length)[:22]:
        tilt = Vector((rnd.uniform(-.12, .12), rnd.uniform(-.12, .12), rnd.uniform(-.12, .12)))
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(p + q) / 2, plane_no=(q - p).normalized() + tilt, clear_outer=True)
        if not bm.faces:
            break
    if len(bm.faces) < 1 or sum(f.calc_area() for f in bm.faces) < .15:
        bm.free()
        return None
    me = bpy.data.meshes.new(f"piece{i}")
    bm.to_mesh(me)
    bm.free()
    for m in house.data.materials:
        me.materials.append(m)
    o = bpy.data.objects.new(f"piece{i}", me)
    scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    weld = o.modifiers.new("weld", "WELD")
    weld.merge_threshold = .004
    thin = o.modifiers.new("thin", "DECIMATE")
    thin.decimate_type = "DISSOLVE"
    thin.angle_limit = math.radians(9)
    thin.delimit = {"UV", "MATERIAL"}
    thick = o.modifiers.new("thick", "SOLIDIFY")
    thick.thickness = 10 * THICK * rnd.uniform(.8, 1.3)
    thick.offset = -1
    bpy.ops.object.convert(target="MESH")
    o.select_set(False)
    bpy.ops.object.select_all(action="DESELECT")
    return o


print(f"seeds {time.time() - CLOCK:.0f} s", flush=True)
stay, fall = [], []
for i, p in enumerate(points):
    keep = p.z < ragged(p)
    if not keep and rnd.random() > (.75 if p.z < .5 * high else .45):
        continue  # it broke to dust
    o = cell(i)
    if o:
        (stay if keep else fall).append(o)
print(f"cut {time.time() - CLOCK:.0f} s", flush=True)


class Heap:
    """How high the heap is over the plot, in small squares. A piece laid down rests on the highest thing under it."""
    CELL, HALF = .12, 6.0

    def __init__(self):
        n = int(2 * self.HALF / self.CELL)
        self.top = np.zeros((n, n))

    def spots(self, o):
        """Squares under a piece and how high its lower and upper sides are there."""
        me = o.data
        me.calc_loop_triangles()
        v = np.array([x.co for x in me.vertices])
        t = v[np.array([x.vertices for x in me.loop_triangles])]
        w = np.random.default_rng(1).dirichlet((1, 1, 1), 24)
        p = np.concatenate([np.einsum("kc,tcx->ktx", w, t).reshape(-1, 3), v])
        k = np.clip(((p[:, :2] - np.array(middle[:2]) + self.HALF) / self.CELL).astype(int), 0, len(self.top) - 1)
        low, up = np.full_like(self.top, np.inf), np.full_like(self.top, -np.inf)
        np.minimum.at(low, (k[:, 0], k[:, 1]), p[:, 2])
        np.maximum.at(up, (k[:, 0], k[:, 1]), p[:, 2])
        on = np.isfinite(low)
        return on, low, up

    def lay(self, o, sink, most):
        on, low, up = self.spots(o)
        # Not on the very highest point: its edges dig in, and no gap is seen under it.
        dz = np.quantile((self.top - low)[on], .75) - sink
        if (up[on] + dz).max() > most:
            return False
        o.data.transform(Matrix.Translation((0, 0, dz)))
        self.top[on] = np.maximum(self.top[on], up[on] + dz)
        return True

    def stand(self, o):
        on, _, up = self.spots(o)
        self.top[on] = np.maximum(self.top[on], up[on])


def lie(o, scale, at, tilt):
    """Flat on its broad side, more or less, with its middle at `at`."""
    v = np.array([x.co for x in o.data.vertices])
    c = v.mean(0)
    _, _, axes = np.linalg.svd(v - c, full_matrices=False)
    if np.linalg.det(axes) < 0:
        axes[2] *= -1
    turn = Matrix.Rotation(rnd.uniform(-tilt, tilt), 4, "X") @ Matrix.Rotation(rnd.uniform(-tilt, tilt), 4, "Y") @ Matrix.Rotation(rnd.uniform(0, 6.28), 4, "Z")
    o.data.transform(Matrix.Translation((*at, 0)) @ turn @ Matrix.Scale(scale, 4) @ Matrix(axes.tolist()).to_4x4() @ Matrix.Translation(Vector(-c)))


heap_map = Heap()
for o in stay:
    heap_map.stand(o)
sources, kept = fall + stay, []
size = lambda o: max(o.dimensions)
for o in sorted(fall, key=size, reverse=True):
    v = np.array([x.co for x in o.data.vertices]).mean(0)
    grown = min(1, 2.5 / size(o))  # a dome does not stay whole
    lie(o, grown, (middle.x + (v[0] - middle.x) * rnd.uniform(.35, .95), middle.y + (v[1] - middle.y) * rnd.uniform(.35, .95)), .45)
    if not heap_map.lay(o, .15, min(.36 * high, 3.4)):
        bpy.data.objects.remove(o)
        continue
    kept.append(o)
for k in range(60):  # crumbs: small copies of pieces
    o = rnd.choice([o for o in kept + stay]).copy()
    o.data = o.data.copy()
    scene.collection.objects.link(o)
    a, r = rnd.uniform(0, 2 * math.pi), math.sqrt(rnd.uniform(.05, 1)) * 5.3
    lie(o, rnd.uniform(.3, .8) / size(o), (middle.x + math.cos(a) * r, middle.y + math.sin(a) * r), .9)
    if heap_map.lay(o, .06, 99):
        kept.append(o)
    else:
        bpy.data.objects.remove(o)
print(f"laid {time.time() - CLOCK:.0f} s", flush=True)
every = stay + kept
bpy.ops.object.select_all(action="DESELECT")
for o in every:
    o.select_set(True)
bpy.context.view_layer.objects.active = every[0]
bpy.ops.object.join()
heap = bpy.context.object
heap.name = f"SM_{NAME}Rubble"
tri = heap.modifiers.new("tri", "TRIANGULATE")
bpy.ops.object.convert(target="MESH")
n = len(heap.data.polygons)
if n > MOST:
    thin = heap.modifiers.new("thin", "DECIMATE")
    thin.ratio = MOST / n
    bpy.ops.object.convert(target="MESH")
heap.data.transform(Matrix.Scale(1 / GROW, 4))
scene.unit_settings.scale_length = 0.01
co = np.array([v.co for v in heap.data.vertices])
print(f"{NAME}: {len(stay)} pieces stand, {len(kept)} fell, {n} triangles before, {len(heap.data.polygons)} now, {co.min(0)} to {co.max(0)}")

if len(args) > 1:  # a look at it, with its own colours
    m = bpy.data.materials.new("look")
    m.use_nodes = True
    shader = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    t = m.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.abspath(os.path.join(os.path.dirname(SRC), PICTURES, f"T_{PICTURES}_color.png")))
    m.node_tree.links.new(t.outputs[0], shader.inputs["Base Color"])
    keep = list(heap.data.materials)
    heap.data.materials.clear()
    heap.data.materials.append(m)
    size = co.max(0) - co.min(0)
    c = Vector((co.max(0) + co.min(0)) / 2)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.clip_end = 1e6
    way = Vector((1, -.9, 1.25)).normalized()
    cam.location = c + way * float(max(size)) * 1.9
    cam.rotation_euler = way.to_track_quat("Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 4
    sun.rotation_euler = (.7, .3, .4)
    scene.collection.objects.link(sun)
    bpy.ops.mesh.primitive_plane_add(size=float(max(size)) * 4, location=(c.x, c.y, 0))
    bpy.context.object.name = "ground"
    scene.world = bpy.data.worlds.new("w")
    scene.render.engine = "CYCLES"
    scene.render.threads_mode, scene.render.threads = "FIXED", 8
    scene.cycles.samples = 6
    scene.render.resolution_x, scene.render.resolution_y = 880, 640
    scene.render.filepath = os.path.abspath(args[1])
    bpy.ops.render.render(write_still=True)
    heap.data.materials.clear()
    for k in keep:
        heap.data.materials.append(k)
bpy.ops.object.select_all(action="DESELECT")
heap.select_set(True)
bpy.context.view_layer.objects.active = heap
bpy.ops.export_scene.fbx(filepath=os.path.join(SRC, f"SM_{NAME}Rubble.fbx"), use_selection=True, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE",
                         mesh_smooth_type="FACE", use_tspace=True, colors_type="LINEAR", path_mode="STRIP", bake_anim=False)
