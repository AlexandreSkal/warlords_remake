"""The beast skull of the Orcs, from the ox skull of the Minotaur staff (no Tripo run of its own).

blender -b --factory-startup -P make_skull.py -- <staff-high.glb> <out dir>
Writes skull.npz (triangles, for kit.py) beside this file and skull.png (its picture) into <out dir>.
The staff, the black horns with their gold rings and the embers in the eyes are left behind: the head is cut
off, closed, its brain case raised, its mouth opened, and it gets long teeth and two ivory horns.
"""
import math
import pathlib
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

SRC, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
HERE = pathlib.Path(__file__).parent
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
src = next(o for o in bpy.data.objects if o.type == "MESH")
src.data.transform(src.matrix_world)
src.matrix_world = Matrix()
scene = bpy.context.scene


def only(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def apply(o, kind, **kw):
    m = o.modifiers.new("m", kind)
    for k, v in kw.items():
        setattr(m, k, v)
    only(o)
    bpy.ops.object.modifier_apply(modifier="m")


bm = bmesh.new()
bm.from_mesh(src.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
gone = []
for v in bm.verts:
    x, y, z = v.co
    horn = abs(y) > .0335 and z > .375
    staff = z < .268 or (z < .325 and x < .020)
    if horn or staff:
        gone.append(v)
bmesh.ops.delete(bm, geom=gone, context="VERTS")
bm.verts.ensure_lookup_table()
# the biggest island is the head
seen, best = set(), []
for v in bm.verts:
    if v in seen:
        continue
    todo, isle = [v], []
    seen.add(v)
    while todo:
        w = todo.pop()
        isle.append(w)
        for e in w.link_edges:
            u = e.other_vert(w)
            if u not in seen:
                seen.add(u)
                todo.append(u)
    if len(isle) > len(best):
        best = isle
keep = set(best)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in keep], context="VERTS")
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
bmesh.ops.triangulate(bm, faces=bm.faces)
# face to -Y, metres from brow to teeth = 1, brain case raised and rounded above the eyes
for v in bm.verts:
    x, y, z = v.co
    p = Vector((y, -x, z - .36)) / .155
    if p.z > .08:
        k = p.z - .08
        p.z = .08 + k * 1.30
        r = 1 + .42 * math.sin(min(1, k / .45) * math.pi * .8)
        p.x *= r
        p.y = (p.y - .05) * (1 + .18 * min(1, k / .3)) + .05
    v.co = p
me = bpy.data.meshes.new("head")
bm.to_mesh(me)
head = bpy.data.objects.new("head", me)
scene.collection.objects.link(head)
bpy.data.objects.remove(src)
apply(head, "REMESH", mode="VOXEL", voxel_size=.012)


def cone(points, name):
    """A tapered tube through (place, radius) points."""
    b, rings = bmesh.new(), []
    for i, (c, r) in enumerate(points):
        a, d = Vector(points[max(0, i - 1)][0]), Vector(points[min(len(points) - 1, i + 1)][0])
        q = (d - a).to_track_quat("Z", "Y").to_matrix()
        rings.append([b.verts.new(Vector(c) + q @ Vector((math.cos(t) * r, math.sin(t) * r, 0))) for t in [k * math.tau / 14 for k in range(14)]])
    for a, c in zip(rings, rings[1:]):
        for k in range(14):
            b.faces.new((a[k], a[(k + 1) % 14], c[(k + 1) % 14], c[k]))
    b.faces.new(rings[0][::-1])
    b.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    m = bpy.data.meshes.new(name)
    b.to_mesh(m)
    o = bpy.data.objects.new(name, m)
    scene.collection.objects.link(o)
    return o


def join(kind, o):
    """Take a solid away, or lay it into the head: the remesh after it makes one skin of both."""
    if kind == "DIFFERENCE":
        apply(head, "BOOLEAN", operation=kind, object=o, solver="MANIFOLD")
        bpy.data.objects.remove(o)
        return
    only(head)
    o.select_set(True)
    bpy.ops.object.join()


co = np.array([v.co for v in head.data.vertices])
print("HEAD", co.min(0).round(2), co.max(0).round(2))
low = co[co[:, 2] < np.quantile(co[:, 2], .03)].mean(0)      # tip of the muzzle
print("MUZZLE", low.round(2))
mz = Vector((0, low[1], low[2]))


def hollow(place, half, tilt=0, turn=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1)
    o = bpy.context.object
    o.data.transform(Matrix.Translation(place) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(tilt, 4, "X") @ Matrix.Diagonal((*half, 1)))
    join("DIFFERENCE", o)


hollow(mz + Vector((0, -.05, .19)), (.10, .15, .125), -.35)          # the open mouth
for e in (-1, 1):
    hollow(Vector((e * .215, -.17, .13)), (.105, .16, .125), 0, e * .5)      # eyes that look forward
    hollow(Vector((e * .04, -.36, .02)), (.022, .09, .05), -.3)              # nose
for e in (-1, 1):
    join("UNION", cone([((e * .20, .02, -.02), .115), ((e * .42, -.02, -.07), .105), ((e * .62, -.04, -.02), .088), ((e * .76, -.05, .14), .062), ((e * .80, -.05, .32), .03), ((e * .78, -.05, .42), .006)], "horn"))
    for k in (0, 1):
        x = e * (.032 + .055 * k)
        join("UNION", cone([((x, mz.y + .02, mz.z - .03), .026), ((x * .9, mz.y - .04, mz.z + .10), .02), ((x * .8, mz.y - .05, mz.z + .18), .004)], "tooth"))
        join("UNION", cone([((x * .9, mz.y + .06, mz.z + .36), .026), ((x * .9, mz.y - .01, mz.z + .27), .018), ((x * .9, mz.y - .03, mz.z + .21), .004)], "tooth"))
apply(head, "REMESH", mode="VOXEL", voxel_size=.010)
only(head)
bpy.ops.object.shade_smooth()

lowo = head.copy()
lowo.data = head.data.copy()
scene.collection.objects.link(lowo)
n = sum(len(p.vertices) - 2 for p in lowo.data.polygons)
apply(lowo, "DECIMATE", ratio=760 / n, use_symmetry=True, symmetry_axis="X")
apply(lowo, "TRIANGULATE")
only(lowo)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.012)
bpy.ops.object.mode_set(mode="OBJECT")

# the picture: old bone, dark in every hollow
mat = bpy.data.materials.new("bone")
mat.use_nodes = True
t = mat.node_tree
t.nodes.clear()
N, L = t.nodes.new, t.links.new
out, em, ao = N("ShaderNodeOutputMaterial"), N("ShaderNodeEmission"), N("ShaderNodeAmbientOcclusion")
ao.inputs["Distance"].default_value = .30
ramp, noise, stain, mix, geo = N("ShaderNodeValToRGB"), N("ShaderNodeTexNoise"), N("ShaderNodeValToRGB"), N("ShaderNodeMix"), N("ShaderNodeNewGeometry")
mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
r = ramp.color_ramp
r.elements[0].position, r.elements[0].color = .22, (.012, .008, .006, 1)
r.elements[1].position, r.elements[1].color = .92, (1, 1, 1, 1)
r.elements.new(.52).color = (.34, .22, .13, 1)
noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 5, 9
s = stain.color_ramp
s.elements[0].position, s.elements[0].color = .36, (.36, .21, .10, 1)
s.elements[1].position, s.elements[1].color = .56, (.66, .55, .39, 1)
L(geo.outputs["Position"], noise.inputs["Vector"])
L(noise.outputs["Fac"], stain.inputs["Fac"])
L(ao.outputs["AO"], ramp.inputs["Fac"])
col = [i for i in mix.inputs if i.type == "RGBA"]
mix.inputs[0].default_value = 1
L(stain.outputs["Color"], col[0])
L(ramp.outputs["Color"], col[1])
L([o for o in mix.outputs if o.type == "RGBA"][0], em.inputs["Color"])
L(em.outputs[0], out.inputs[0])
head.data.materials.clear()
head.data.materials.append(mat)
img = bpy.data.images.new("skull", 1024, 1024)
lm = bpy.data.materials.new("low")
lm.use_nodes = True
node = lm.node_tree.nodes.new("ShaderNodeTexImage")
node.image = img
lm.node_tree.nodes.active = node
lowo.data.materials.clear()
lowo.data.materials.append(lm)
scene.render.engine = "CYCLES"
scene.cycles.samples = 24
bpy.ops.object.select_all(action="DESELECT")
head.select_set(True)
lowo.select_set(True)
bpy.context.view_layer.objects.active = lowo
bpy.ops.object.bake(type="EMIT", use_selected_to_active=True, cage_extrusion=.05, max_ray_distance=.12, margin=16)
# a second picture with the brow burnt: soot that runs out in the cracks
mask, m2, soot = N("ShaderNodeVectorMath"), N("ShaderNodeMath"), N("ShaderNodeMix")
off, size = N("ShaderNodeVectorMath"), N("ShaderNodeVectorMath")
off.operation, size.operation, mask.operation = "SUBTRACT", "DIVIDE", "LENGTH"
off.inputs[1].default_value, size.inputs[1].default_value = (-.03, -.20, .38), (.15, .34, .27)
rough = N("ShaderNodeTexNoise"); rough.inputs["Scale"].default_value, rough.inputs["Detail"].default_value = 9, 12
L(geo.outputs["Position"], rough.inputs["Vector"]); L(geo.outputs["Position"], off.inputs[0]); L(off.outputs[0], size.inputs[0]); L(size.outputs[0], mask.inputs[0])
m2.operation = "ADD"; L(mask.outputs["Value"], m2.inputs[0]); L(rough.outputs["Fac"], m2.inputs[1])
edge = N("ShaderNodeMapRange"); edge.inputs[1].default_value, edge.inputs[2].default_value = 1.30, 1.55; L(m2.outputs[0], edge.inputs[0])
soot.data_type, soot.blend_type = "RGBA", "MULTIPLY"; soot.inputs[0].default_value = 1
black = N("ShaderNodeMix"); black.data_type = "RGBA"; L(edge.outputs[0], black.inputs[0])
c3 = [i for i in black.inputs if i.type == "RGBA"]; c3[0].default_value, c3[1].default_value = (.03, .025, .022, 1), (1, 1, 1, 1)
c4 = [i for i in soot.inputs if i.type == "RGBA"]
img.filepath_raw, img.file_format = str(pathlib.Path(OUT) / "skull.png"), "PNG"
img.save()
L([o for o in mix.outputs if o.type == "RGBA"][0], c4[0]); L([o for o in black.outputs if o.type == "RGBA"][0], c4[1])
L([o for o in soot.outputs if o.type == "RGBA"][0], em.inputs["Color"])
bpy.ops.object.bake(type="EMIT", use_selected_to_active=True, cage_extrusion=.05, max_ray_distance=.12, margin=16)
img.filepath_raw = str(pathlib.Path(OUT) / "burntskull.png")
img.save()

d = lowo.data
uv = d.uv_layers.active.data
nor = d.corner_normals
tri = np.array([[(*d.vertices[d.loops[i].vertex_index].co, *nor[i].vector, *uv[i].uv) for i in p.loop_indices] for p in d.polygons], np.float32)
t = np.clip((tri[..., 2] - .22) / .52, 0, 1)        # the few triangles leave the crown square: it is drawn in to a round brain case
mid = tri[..., 1][t > 0].mean()
tri[..., 0] *= 1 - .52 * t ** 2.2
tri[..., 1] = mid + (tri[..., 1] - mid) * (1 - .30 * t ** 2.2)
np.savez_compressed(HERE / "skull.npz", t=tri)
print("SKULL", len(tri), "triangles", tri[..., :3].reshape(-1, 3).min(0).round(2), tri[..., :3].reshape(-1, 3).max(0).round(2))

lowo.data.materials[0].node_tree.nodes.active = node
head.hide_render = True
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.color_type, scene.display.shading.light = "TEXTURE", "STUDIO"
scene.render.resolution_x = scene.render.resolution_y = 600
c = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
c.data.type, c.data.ortho_scale = "ORTHO", 2.0
scene.collection.objects.link(c)
scene.camera = c
for name, v in (("front", (0, -1, 0)), ("eye", (-.6, -1, .4)), ("side", (-1, 0, 0))):
    v = Vector(v).normalized()
    c.location, c.rotation_euler = v * 5, (-v).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(pathlib.Path(OUT) / f"look-{name}.png")
    bpy.ops.render.render(write_still=True)
