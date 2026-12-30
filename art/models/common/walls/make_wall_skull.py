"""The skulls of the bone wall (T692), from the ogre skull of the Totem (T691, a model of Tripo): no credits of their own.

    blender -b --factory-startup --python-exit-code 1 -P make_wall_skull.py -- <skull-tripo.glb> <out dir>

Its long chin is drawn in, the embers in the eyes go out, the mouth opens and gets long fangs. Writes skull-wall.glb (the detail, with
its picture; one of 14,000 triangles, one of 900 for the small ones) and look-*.png into <out dir>, and wall_skull.npz beside this file: the light twins `big`, `small` and `whole`.
1 = its height, chin at 0, face to -Y, the middle of the head at x 0; the back of `big` is left out, it lies in the wall.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

SRC, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
OUT, HERE = Path(OUT), Path(__file__).resolve().parent
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
scene = bpy.context.scene
high = next(o for o in bpy.data.objects if o.type == "MESH")
high.data.transform(high.matrix_world)
high.parent, high.matrix_world = None, Matrix()


def only(*objects):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[-1]


def places(o):
    a = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


def put(o, a):
    o.data.vertices.foreach_set("co", a.astype(np.float32).ravel())
    o.data.update()


def fewer(o, share):
    m = o.modifiers.new("d", "DECIMATE")
    m.ratio = share
    only(o)
    bpy.ops.object.modifier_apply(modifier="d")


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


# ---------------------------------------------------------------- upright, the face to -Y
a = places(high)
top, tip = a[:, 2].max(), a[:, 2].min()
chin, crown = a[a[:, 2] < tip + .04 * (top - tip)].mean(0), a[a[:, 2] > top - .3 * (top - tip)].mean(0)
turn = round((-math.pi / 2 - math.atan2(*(chin - crown)[[1, 0]])) / (math.pi / 2)) * math.pi / 2
c, s = math.cos(turn), math.sin(turn)
a = np.stack([a[:, 0] * c - a[:, 1] * s, a[:, 0] * s + a[:, 1] * c, a[:, 2]], 1)
a = (a - (0, 0, tip)) / (top - tip)
a[:, 0] -= (a[:, 0].min() + a[:, 0].max()) / 2
put(high, a)
fewer(high, min(1, 60000 / tris(high)))

# ---------------------------------------------------------------- mouth, chin
TEETH, BITE, GAP = .30, .372, .075          # under the lower teeth, between the rows, how far the mouth opens
a = places(high)
z = a[:, 2].copy()
front = a[:, 1].min()
under = np.clip((BITE - z) / .012, 0, 1)
a[:, 2] -= GAP * under
low = z < TEETH
a[low, 2] = TEETH - GAP - (TEETH - z[low]) * .16
a[low, 0] *= 1 + np.clip((TEETH - z[low]) / TEETH, 0, 1) * .5
put(high, a)
WHOLE = high.data.copy()                     # its skin before the mouth is opened: the light twins start from it
bm = bmesh.new()
bm.from_mesh(high.data)
# Between the teeth the skin goes; at the cheeks it is only drawn longer.
torn = [f for f in bm.faces if max(v.co.z for v in f.verts) - min(v.co.z for v in f.verts) > GAP * .45 and BITE - GAP - .03 < f.calc_center_median().z < BITE + .03
        and abs(f.calc_center_median().x) < .115 and f.calc_center_median().y < front + .26]
bmesh.ops.delete(bm, geom=torn, context="FACES")
bm.to_mesh(high.data)
bm.free()
mat = high.data.materials[0]
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
old = bsdf.inputs["Base Color"].links[0].from_socket
for name in ("Emission Color", "Metallic"):
    for link in list(bsdf.inputs[name].links):
        nt.links.remove(link)
bsdf.inputs["Metallic"].default_value = 0

# ---------------------------------------------------------------- the picture: the embers go out, stains like those of the concept
im = next(n for n in nt.nodes if n.type == "TEX_IMAGE" and n.outputs[0].links and any(l.to_node == bsdf or l.to_socket.name.startswith(("Color", "A", "B", "Base")) for l in n.outputs[0].links) and n.image.colorspace_settings.name == "sRGB").image
w, h = im.size
p = np.empty(w * h * 4, np.float32)
im.pixels.foreach_get(p)
p = p.reshape(h, w, 4)
r, g, b = p[..., 0], p[..., 1], p[..., 2]
red = np.clip((r - 1.9 * np.maximum(g, b) - .02) / .12, 0, 1)[..., None]
grey = p[..., :3].mean(-1, keepdims=True)
pale = np.clip((p[..., :3] * .82 + grey * .18) * 1.16, 0, 1)      # paler and less yellow, as on the approved sheet
luma = grey / max(float(np.quantile(grey[grey > .05], .6)), .01)
pale = pale * np.clip(.45 + .55 * luma, .35, 1.1) ** 1.3 * np.array((1, .975, .93))
p[..., :3] = pale * (1 - red) + np.array((.045, .03, .022)) * red
im.pixels.foreach_set(p.ravel())
im.update()
im.pack()


def fang(x, z, length, r, up):
    """A long tooth: a bent cone of 5 rings."""
    y = a[(np.abs(a[:, 0] - x) < .02) & (np.abs(a[:, 2] - z) < .02)][:, 1].min() + r * .55
    b, rings = bmesh.new(), []
    for i in range(7):
        k = i / 6
        q = Vector((x * (1 + .10 * k), y - .018 * math.sin(k * math.pi), z + (length if up else -length) * k))
        rings.append([b.verts.new(q + Vector((math.cos(t) * r * (1 - k ** 1.6 * .93), math.sin(t) * r * (1 - k ** 1.6 * .93), 0))) for t in np.arange(12) * math.tau / 12])
    for one, two in zip(rings, rings[1:]):
        for i in range(12):
            b.faces.new((one[i], one[(i + 1) % 12], two[(i + 1) % 12], two[i]))
    b.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    return mesh("fang", b, IVORY)


def mesh(name, b, m):
    me = bpy.data.meshes.new(name)
    b.to_mesh(me)
    b.free()
    me.materials.append(m)
    me.uv_layers.new(name=high.data.uv_layers[0].name)
    for q in me.polygons:
        q.use_smooth = True
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


def plain(name, colour, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value, n.inputs["Roughness"].default_value = colour, rough
    return m


IVORY, DARK = plain("fang", (.55, .43, .27, 1), .5), plain("mouth", (.012, .007, .005, 1), .95)
a = places(high)
parts = [fang(s * .088, BITE + .035, .15, .020, False) for s in (-1, 1)] + [fang(s * .062, BITE - GAP - .035, .085, .015, True) for s in (-1, 1)]
b = bmesh.new()
bmesh.ops.create_uvsphere(b, u_segments=20, v_segments=10, radius=1)
teeth = a[(np.abs(a[:, 0]) < .03) & (np.abs(a[:, 2] - BITE - .02) < .015)][:, 1].min()
bmesh.ops.transform(b, matrix=Matrix.Translation((0, teeth + .125, BITE - GAP / 2)) @ Matrix.Diagonal((.112, .105, .085, 1)), verts=b.verts)
parts.append(mesh("mouth", b, DARK))
only(*parts, high)
bpy.ops.object.join()
a = places(high)
lo, tall = a[:, 2].min(), np.ptp(a[:, 2])
a = (a - (0, 0, lo)) / tall
put(high, a)
WHOLE.transform(Matrix.Scale(1 / tall, 4) @ Matrix.Translation((0, 0, -lo)))
high.name = "skull-wall"
print("HIGH", tris(high), a.min(0).round(3), a.max(0).round(3), flush=True)
for name, most in (("skull-wall", 60000), ("skull-big", 14000), ("skull-small", 900)):
    o = high.copy()
    o.data = high.data.copy()
    o.name = name
    scene.collection.objects.link(o)
    if most < tris(o):
        fewer(o, most / tris(o))
    only(o)
    bpy.ops.export_scene.gltf(filepath=str(OUT / f"{name}.glb"), use_selection=True, export_format="GLB", export_image_format="JPEG", export_image_quality=92)
    bpy.data.objects.remove(o)

# ---------------------------------------------------------------- the light twins: a closed skin, then few faces
BACK = -.08                                  # `big` ends here, in the wall


def twin(name, voxel, count, cut):
    o = high.copy()
    o.data = WHOLE.copy()
    scene.collection.objects.link(o)
    m = o.modifiers.new("r", "REMESH")
    m.mode, m.voxel_size = "VOXEL", voxel
    only(o)
    bpy.ops.object.modifier_apply(modifier="r")
    b = bmesh.new()
    b.from_mesh(o.data)
    if cut is not None:
        bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, cut, 0), plane_no=(0, 1, 0), clear_outer=True)
    seen, best = set(), []                   # the skin, not what lies inside it
    for v in b.verts:
        if v in seen:
            continue
        todo, isle = [v], [v]
        seen.add(v)
        while todo:
            for e in todo.pop().link_edges:
                for u in e.verts:
                    if u not in seen:
                        seen.add(u)
                        todo.append(u)
                        isle.append(u)
        best = max(best, isle, key=len)
    keep = set(best)
    bmesh.ops.delete(b, geom=[v for v in b.verts if v not in keep], context="VERTS")
    b.to_mesh(o.data)
    b.free()
    fewer(o, count / tris(o))
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.triangulate(b, faces=b.faces)
    v, f = np.array([q.co[:] for q in b.verts]), np.array([[q.index for q in t.verts] for t in b.faces])
    b.free()
    print("TWIN", name, len(f), v.min(0).round(2), v.max(0).round(2), flush=True)
    o.hide_render = True
    return v, f, o


bv, bf, bo = twin("big", .018, 236, BACK)
wv, wf, wo = twin("whole", .02, 300, None)
wo.hide_viewport = True
sv, sf, so = twin("small", .035, 30, None)
np.savez_compressed(HERE / "wall_skull.npz", big_v=bv, big_f=bf, small_v=sv, small_f=sf, whole_v=wv, whole_f=wf)

# ---------------------------------------------------------------- to look at
world = scene.world = bpy.data.worlds.new("w")
world.use_nodes = True
eye, sun = bpy.data.objects.new("eye", bpy.data.cameras.new("eye")), bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
for o in (eye, sun):
    scene.collection.objects.link(o)
scene.camera, eye.data.type, eye.data.ortho_scale, sun.data.energy = eye, "ORTHO", 1.25, 3
scene.render.engine, scene.cycles.samples, scene.view_settings.view_transform = "CYCLES", 8, "Standard"
scene.render.resolution_x = scene.render.resolution_y = 500
for o in (bo, so):
    o.data.materials.clear()
    o.data.materials.append(IVORY)
for name, o in (("high", high), ("big", bo), ("small", so)):
    for q in (high, bo, so):
        q.hide_render = q != o
    for i, (t, up) in enumerate(((0, 0), (45, 30))):
        t, up = math.radians(t), math.radians(up)
        d = Vector((math.sin(t) * math.cos(up), -math.cos(t) * math.cos(up), math.sin(up)))
        eye.location, eye.rotation_euler = Vector((0, 0, .5)) + d * 5, d.to_track_quat("Z", "Y").to_euler()
        sun.rotation_euler = (d + Vector((-.6, 0, .7))).to_track_quat("Z", "Y").to_euler()
        scene.render.filepath = str(OUT / f"look-{name}-{i}.png")
        bpy.ops.render.render(write_still=True)
