"""Pictures of a finished building (T607).

    blender -b --factory-startup --python-exit-code 1 -P show.py -- <light.npz> <folder of the pictures> <out dir> [view …]
    blender … -P show.py -- <going-up.npz or upgrade.npz> <folder of the pictures> <out dir> [view:]progress …   (pictures at-<progress>.png)

Views: game (the camera of the match), front, back (38 degrees), eye, body-front, body-left, body-back, body-right."""
import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(len(sys.path), str(Path(__file__).resolve().parent))
import textures

PREFIX = getattr(textures, "PREFIX", "humans")  # the Orcs use these scripts with their own textures.py (T667)
BLUE = (.026, .106, .360)
VIEWS = {"game": (38, 0, 1400, 1000), "front": (38, -28, 1000, 1000), "back": (38, 152, 1000, 1000), "eye": (6, -28, 1000, 1000),
         "body-front": (0, 0, 1000, 1000), "body-left": (0, 90, 1000, 1000), "body-back": (0, 180, 1000, 1000), "body-right": (0, -90, 1000, 1000)}
PLAIN = getattr(textures, "PLAIN", 0)              # sides as large as this on an empty background, instead of the grey one
if PLAIN:
    VIEWS.update({k: (*v[:2], PLAIN, PLAIN) for k, v in VIEWS.items() if k.startswith("body")})
VIEWS.update({"sheet-front": (14, 0, 1400, 1400), "sheet-corner": (32, -40, 1400, 1400), "sheet-back": (32, 140, 1400, 1400), "sheet-other": (32, 40, 1400, 1400)})  # empty background
FRAME = None                                        # x, y and metres seen by every side: frame=x,y,metres among the views
FIGURE = None                                       # someone to measure by: figure=<glb>,<metres high>,x,y among the views; not in the sides


def options(views):
    global FRAME, FIGURE
    for v in [v for v in views if "=" in v]:
        views.remove(v)
        k, v = v.split("=", 1)
        if k == "turn":                             # the building stands turned on its plot: its straight sides turn with it (T684)
            VIEWS.update({n: (t, a + float(v), *size) for n, (t, a, *size) in VIEWS.items() if n.startswith(("body", "sheet"))})
        elif k == "camera":                         # how far the camera of the match goes round a building that is not turned: 45 (T689)
            VIEWS.update({n: (t, a + float(v), *size) for n, (t, a, *size) in VIEWS.items() if n in ("game", "front", "back", "eye")})
        elif k == "frame":
            FRAME = tuple(map(float, v.split(",")))
        else:
            v = v.split(",")
            FIGURE = v[0], *map(float, v[1:])
    return views


def figure():
    """The figure in the scene; the objects to hide in the pictures of the sides."""
    if not FIGURE:
        return []
    file, high, x, y = FIGURE
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=file)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    skin = [o for o in new if o.type == "MESH" and len(o.data.vertices) > 200]
    graph = bpy.context.evaluated_depsgraph_get()
    z = np.array([(o.matrix_world @ v.co)[:] for o in skin for v in o.evaluated_get(graph).data.vertices])
    from mathutils import Matrix
    k = high / np.ptp(z[:, 2])
    move = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(-20), 4, "Z") @ Matrix.Scale(k, 4) @ Matrix.Translation((-z[:, 0].mean(), -z[:, 1].mean(), -z[:, 2].min()))
    for o in new:
        if o.parent is None:
            o.matrix_world = move @ o.matrix_world
        if o.type == "MESH" and o not in skin:
            o.hide_render = True
    return skin


def picture(path, colour):
    img = bpy.data.images.load(str(path), check_existing=True)
    if not colour:
        img.colorspace_settings.name = "Non-Color"
    return img


def material(tex):
    m = bpy.data.materials.new("Building")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    img = {}
    for k in ("color", "normal", "orm", "glow"):
        img[k] = n.new("ShaderNodeTexImage")
        img[k].image = picture(tex / f"{PREFIX}_{k}.png", k in ("color", "glow"))
    a = n.new("ShaderNodeAttribute"); a.attribute_name = "mark"
    s = n.new("ShaderNodeSeparateColor"); l.new(a.outputs["Color"], s.inputs[0])
    grey = n.new("ShaderNodeRGBToBW"); l.new(img["color"].outputs[0], grey.inputs[0])
    k = n.new("ShaderNodeMath"); k.operation = "DIVIDE"; k.inputs[1].default_value = getattr(textures, "DYE", {}).get("worn", .11); l.new(grey.outputs[0], k.inputs[0])
    dye = n.new("ShaderNodeVectorMath"); dye.operation = "SCALE"; dye.inputs[0].default_value = BLUE; l.new(k.outputs[0], dye.inputs["Scale"])
    mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"
    part = n.new("ShaderNodeSeparateColor"); l.new(img["color"].outputs[0], part.inputs[0])  # only what is blue on the picture takes the colour of the side
    more = n.new("ShaderNodeMath"); more.operation = "SUBTRACT"; l.new(part.outputs[2], more.inputs[0]); l.new(part.outputs[0], more.inputs[1])
    only = n.new("ShaderNodeMapRange"); only.inputs[1].default_value, only.inputs[2].default_value = .015, .06; l.new(more.outputs[0], only.inputs[0])
    if hasattr(textures, "DYE"):                    # as the material of the match does it: by the share of blue
        a1, a2, share = (n.new("ShaderNodeMath") for _ in range(3))
        share.operation = "DIVIDE"
        l.new(part.outputs[0], a1.inputs[0]); l.new(part.outputs[1], a1.inputs[1]); l.new(a1.outputs[0], a2.inputs[0]); l.new(part.outputs[2], a2.inputs[1])
        l.new(part.outputs[2], share.inputs[0]); l.new(a2.outputs[0], share.inputs[1]); l.new(share.outputs[0], only.inputs[0])
        only.inputs[1].default_value, only.inputs[2].default_value = textures.DYE["share"], textures.DYE["pure"]
    both = n.new("ShaderNodeMath"); both.operation = "MULTIPLY"; l.new(s.outputs[0], both.inputs[0]); l.new(only.outputs[0], both.inputs[1])
    l.new(both.outputs[0], mix.inputs[0]); l.new(img["color"].outputs[0], mix.inputs[6]); l.new(dye.outputs[0], mix.inputs[7])
    tone = n.new("ShaderNodeVectorMath"); tone.operation = "SCALE"
    l.new(mix.outputs[2], tone.inputs[0]); l.new(s.outputs[1], tone.inputs["Scale"]); l.new(tone.outputs[0], b.inputs["Base Color"])
    nm = n.new("ShaderNodeNormalMap"); l.new(img["normal"].outputs[0], nm.inputs["Color"]); l.new(nm.outputs[0], b.inputs["Normal"])
    o = n.new("ShaderNodeSeparateColor"); l.new(img["orm"].outputs[0], o.inputs[0])
    l.new(o.outputs[1], b.inputs["Roughness"]); l.new(o.outputs[2], b.inputs["Metallic"])
    l.new(img["glow"].outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 2.0
    return m


def mesh(t, mark, mat):
    n = len(t)
    me = bpy.data.meshes.new("Building")
    me.from_pydata(t[..., :3].reshape(-1, 3).tolist(), [], np.arange(n * 3).reshape(-1, 3).tolist())
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", t[..., 6:8].reshape(-1).astype(np.float32))
    col = np.ones((n * 3, 4), np.float32)
    col[:, 0], col[:, 1] = mark[..., 0].reshape(-1) > 6, mark[..., 1].reshape(-1)
    me.color_attributes.new("mark", "FLOAT_COLOR", "CORNER").data.foreach_set("color", col.reshape(-1))
    me.normals_split_custom_set(t[..., 3:6].reshape(-1, 3).tolist())
    me.materials.append(mat)
    ob = bpy.data.objects.new("Building", me)
    bpy.context.collection.objects.link(ob)
    return ob


def stage(light=3.2):
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    try:
        sc.render.engine = "BLENDER_EEVEE"
    except TypeError:
        sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 24
    sc.view_settings.view_transform = "AgX"
    sc.world = sc.world or bpy.data.worlds.new("W")
    sc.world.use_nodes = True
    bg = next(x for x in sc.world.node_tree.nodes if x.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = (.62, .72, .85, 1), .75
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy, sun.data.angle, sun.data.color = light, .03, (1, .93, .82)
    sun.rotation_euler = (math.radians(48), 0, math.radians(-38))
    bpy.context.collection.objects.link(sun)
    return sc


def ground(colour=(.075, .10, .035)):
    me = bpy.data.meshes.new("Ground")
    me.from_pydata([(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new("Ground"); m.use_nodes = True
    next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*colour, 1)
    me.materials.append(m)
    ob = bpy.data.objects.new("Ground", me)
    bpy.context.collection.objects.link(ob)
    return ob


def camera(sc, low, high, tilt, turn, w, h, close=1.0, flat=False):
    c, size = (low + high) / 2, high - low
    e, a = math.radians(tilt), math.radians(turn)
    back = np.array((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    right = np.array((math.cos(a), math.sin(a), 0))
    up = np.cross(back, right)
    pts = np.array([[x, y, z] for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])]) - c
    wide = max(np.ptp(pts @ right), np.ptp(pts @ up) * w / h) * 1.08 / close
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    bpy.context.collection.objects.link(cam)
    fov = math.radians(30)
    cam.data.angle = fov
    far = wide / 2 / math.tan(fov / 2) + (0 if flat else abs(pts @ back).max() * .5)
    if flat and FRAME:
        c, wide = np.array((FRAME[0], FRAME[1], FRAME[2] * .47)), FRAME[2] * w / max(h, w)
    if flat:
        cam.data.type, cam.data.ortho_scale = "ORTHO", wide * max(1, h / w)
    from mathutils import Matrix
    cam.matrix_world = Matrix(np.vstack([np.column_stack([right, up, back, c + back * far]), (0, 0, 0, 1)]).tolist())
    cam.data.clip_end = 2000
    sc.camera, sc.render.resolution_x, sc.render.resolution_y = cam, w, h
    return cam


def moment(d, crane, p):
    """The triangles of the work at progress p, as t and mark."""
    import work
    co, there, _ = work.position(d, crane, p)
    first = np.concatenate([[0], np.cumsum(d["size"])[:-1]])
    f = np.flatnonzero(there)
    tri = np.concatenate([np.stack([first[g], first[g] + i, first[g] + i + 1], 1) for i in range(1, int(d["size"].max()) - 1) for g in [f[d["size"][f] > i + 1]]])
    t = np.concatenate([co, d["no"], d["uv"]], 1)[tri]
    team = np.repeat(d["team"], d["size"])
    return t, np.stack([team[tri] * 7.0, d["tone"][tri]], 2)


def work_pictures(a):
    import json
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import work
    file, tex, out = Path(a[0]), Path(a[1]), Path(a[2])
    a[3:] = options(a[3:])
    out.mkdir(parents=True, exist_ok=True)
    d = dict(np.load(file))
    crane = work.saved_crane(json.loads(Path(str(file).replace("-going-up.npz", ".json").replace("-upgrade.npz", ".json")).read_text()))
    sc, mat = stage(), material(tex)
    floor, who = ground(), figure()
    low, high = moment(d, crane, .9)[0][..., :3].reshape(-1, 3), None
    low, high = low.min(0), low.max(0)
    if PLAIN:                                       # the crane and its load too
        for p in {v.split(":")[-1] for v in a[3:]}:
            q = moment(d, crane, float(p))[0][..., :3].reshape(-1, 3)
            low, high = np.minimum(low, q.min(0)), np.maximum(high, q.max(0))
    high[2] = max(high[2], crane.HEAD)
    for v in a[3:]:
        view, p = v.split(":") if ":" in v else ("game", v)
        ob = mesh(*moment(d, crane, float(p)), mat)
        body = view.startswith(("body", "sheet"))
        for o in who:
            o.hide_render = body
        floor.hide_render, sc.render.film_transparent = body, bool(body and (PLAIN or 'sheet' in view))
        camera(sc, low, high, *VIEWS[view], close=1.0 if body else .84, flat=view.startswith("body"))
        sc.render.filepath = str(out / f"at-{p}{'' if view == 'game' else '-' + view}.png")
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(ob)


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    if not a[0].endswith("-light.npz"):
        return work_pictures(a)
    d, tex, out = np.load(a[0]), Path(a[1]), Path(a[2])
    a[3:] = options(a[3:])
    out.mkdir(parents=True, exist_ok=True)
    sc = stage()
    mesh(d["t"], d["mark"], material(tex))
    floor, who = ground(), figure()
    p = d["t"][..., :3].reshape(-1, 3)
    for v in a[3:] or ["game", "front", "back", "eye"]:
        tilt, turn, w, h = VIEWS[v]
        body = v.startswith(("body", "sheet"))
        for o in who:
            o.hide_render = body
        floor.hide_render = body
        sc.render.film_transparent = bool(body and (PLAIN or 'sheet' in v))
        camera(sc, p.min(0), p.max(0), tilt, turn, w, h, flat=v.startswith("body"))
        sc.render.filepath = str(out / f"{v}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
