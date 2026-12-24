"""Write the Dwarf Citadel for Unreal (T199).

    blender -b --factory-startup -P export_citadel.py -- <pictures of paint.py> <WarlordsSpike/SourceArt/Citadel>

SM_Citadel.fbx, SM_Citadel_1.fbx and _2.fbx are the finished house for three
distances. SM_CitadelSite.fbx holds every piece of the building site; what it does
at which moment is in its texture coordinates, read by M_BuildingSite:
  1 start, end   2 path x, y   3 path z, duration (metres, share of the work)
  tone alpha     what kind of piece it is (KINDS / 8)
SM_CitadelSmoke.fbx: the puffs over the chimney. building.json: lights and sizes.
"""
import json, os, shutil, sys
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "art", "models", "dwarves", "citadel"))
import shape, works

tex, out = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(out, exist_ok=True)
KINDS = {None: 8, "brick": 8, "dome": 1, "wheel": 2, "load": 3, "rope": 4}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.scale_length = 0.01
mat = bpy.data.materials.new("Citadel")


def write(name, objects):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects: o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, name + ".fbx"), use_selection=True, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE",
                             mesh_smooth_type="FACE", use_tspace=True, colors_type="LINEAR", path_mode="STRIP", bake_anim=False)
    for o in objects: bpy.data.objects.remove(o)


def mesh(q, name, alpha=None, extra=()):
    for i in range(0, len(q.co), 4):  # Unreal draws one side only: the side its normals point to
        a, b, c, d = q.co[i:i + 4]
        if np.dot(np.cross(c - a, d - b), sum(q.no[i:i + 4])) < 0:
            for part in (q.co, q.no, q.uv, q.tone): part[i:i + 4] = part[i:i + 4][::-1]
    q.co = [c * 100 for c in q.co]; o = shape.to_object(q, name, bpy); o.data.materials.append(mat); n = len(q.co)
    layer = o.data.color_attributes["Tone"]; tone = np.ones((n, 4), np.float32); tone[:, :3] = np.clip(q.tone, 0, 1)
    if alpha is not None: tone[:, 3] = alpha
    layer.data.foreach_set("color", tone.ravel())
    for i, uv in enumerate(extra):
        uv = np.array(uv, np.float32); uv[:, 1] = 1 - uv[:, 1]  # Unreal turns v round
        o.data.uv_layers.new(name=f"Data{i + 1}").data.foreach_set("uv", uv.ravel())
    return o


def hulls(name):
    """Simple shapes that units walk round."""
    made = []
    for i, part in enumerate(("body", "tower-1", "tower1", "porch")):
        n = 12; co = [tuple(shape.wall(part, 360 * k / n, h) * 100) for h in (0, shape.WALL_TOP[part]) for k in range(n)]
        me = bpy.data.meshes.new("hull"); me.from_pydata(co, [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)])
        o = bpy.data.objects.new(f"UCX_{name}_{i:02d}", me); bpy.context.scene.collection.objects.link(o); made.append(o)
    return made


triangles = []
for level in (0, 1, 2):
    name = "SM_Citadel" + (f"_{level}" if level else ""); q = shape.finished(level); triangles.append(len(q.co) // 2); write(name, [mesh(q, name)] + (hulls(name) if level == 0 else []))
q = shape.Quads(); alpha, hours, path, more = [], [], [], []
for k in works.everything():
    n = len(k.q.co); d = k.path[0]; kind = "dome" if len(k.path) > 2 else k.kind
    q.join(k.q); alpha += [KINDS[kind] / 8] * n; hours += [(k.start, min(k.end, 2))] * n; path += [(d[0], d[1])] * n; more += [(d[2], k.dur)] * n
site = len(q.co) // 2; write("SM_CitadelSite", [mesh(q, "SM_CitadelSite", alpha, (hours, path, more))] + hulls("SM_CitadelSite"))
q = shape.Quads(); x, y = shape.polar(128, 2.35); top = shape.ROOF_Z + 1.9; phase = []
for i in range(10): q.add([(x - .1, y, top - .1), (x + .1, y, top - .1), (x + .1, y, top + .1), (x - .1, y, top + .1)], [(0, 0), (1, 0), (1, 1), (0, 1)]); phase += [(i / 10, 0)] * 4
write("SM_CitadelSmoke", [mesh(q, "SM_CitadelSmoke", None, (phase,))])
for kind in ("color", "normal", "orm", "glow"): shutil.copy(os.path.join(tex, f"citadel_{kind}.png"), os.path.join(out, f"T_Citadel_{kind}.png"))
flame = [shape.at("flame", 0, 0), shape.at("flame", 1, 1)]
info = {"triangles": triangles, "siteTriangles": site, "crane": {"wheel": works.WHEEL.tolist(), "tip": works.TIP.tolist()}, "smoke": [float(x), float(y), top], "flame": flame,
        "fire": {k: v for k, v in (("torch", .93), ("window", .81))},
        "lights": [{"kind": n, "position": [round(float(c), 3) for c in p], "strength": s} for n, p, s in shape.lights()]}
json.dump(info, open(os.path.join(out, "building.json"), "w"), indent=1); print("EXPORT", json.dumps({"triangles": triangles, "site": site, "flame": flame}))
