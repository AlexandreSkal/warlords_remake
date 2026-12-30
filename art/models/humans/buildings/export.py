"""Write a Human building for Unreal, or as GLB files for the Hub (T607).

    blender -b --factory-startup --python-exit-code 1 -P export.py -- unreal <building> <level> <folder of work.py> <folder of textures.py> <WarlordsSpike/SourceArt>
    blender -b --factory-startup --python-exit-code 1 -P export.py -- glb <building> <level> <folder of work.py> <folder of textures.py> <out dir>

unreal: SourceArt/<Name> with SM_<Name>.fbx, its Site (level 1) or its Raise (higher levels) and building.json. The pictures are those of
all Human buildings, SourceArt/HumanBuildings, written once. glb: light (2048 px pictures) and body (every face, also the hidden ones, 4096 px),
and of level 1 the two stages, cut from the work at progress .30 and .56."""
import json
import math
import os
import shutil
import sys
from pathlib import Path

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[3] / "unreal/scripts/blender")]
import building_fbx as fbx
import work

PREFIX = getattr(work.textures, "PREFIX", "humans")  # the Orcs use this script with their own textures.py (T667)
PICTURES, SIDE = getattr(work.textures, "PICTURES", "HumanBuildings"), 7
DYE = getattr(work.textures, "DYE", None) or {"kind": SIDE, "worn": .11, "share": .46, "pure": .60}  # told by textures.py: usual brightness .11, colour (.026, .106, .360)


def unreal(which, level, src, tex, art):
    file = which if level == 1 else f"{which}-{level}"
    info = json.loads((src / f"{file}.json").read_text())
    name = info["name"] + (str(level) if level > 1 else "")
    out = art / name
    out.mkdir(parents=True, exist_ok=True)
    fbx.fresh()
    d = np.load(src / f"{file}-light.npz")
    t, mark = d["t"].astype(float), d["mark"].astype(float)
    paint = [bpy.data.materials.new(PICTURES)]
    fbx.write(str(out), f"SM_{name}", [fbx.to_object(f"SM_{name}", t, 1, paint, extra=(mark,)), *fbx.hulls(f"SM_{name}", info["hulls"], 1)])
    b = {"scale": 1, "triangles": len(t), "site": level == 1, "side": DYE | info.get("dye", {}), "flags": False, "pictures": PICTURES}
    kind = "Site" if level == 1 else "Raise"
    works, data = fbx.site(str(src / f"{file}-{'going-up' if level == 1 else 'upgrade'}.npz"), SIDE)
    mesh = f"SM_{name}{kind}"
    fbx.write(str(out), mesh, [fbx.to_object(mesh, works, 1, paint, extra=data), *fbx.hulls(mesh, info["hulls"], 1)])
    if level == 1:
        b.update(siteTriangles=len(works), move=info["move"])
    else:
        b["raise"] = {"triangles": len(works), "pictures": [PICTURES], "move": info["move"]}
    if info["lights"]:
        b["lights"] = [{**l, "position": fbx.faced(np.array(l["position"])).tolist()} for l in info["lights"]]
        b["fire"] = {"fire": .97}
    if info["smoke"]:
        x, y, z = info["smoke"]
        b["smoke"] = fbx.faced(np.array((x, y, z))).tolist()
        if info.get("smokeColour"):
            b["smokeColour"] = info["smokeColour"]
        puffs, phase = [], []
        for i in range(10):
            q = [np.array((x + a * .1, y, z + c * .1, 0, -1, 0, (a + 1) / 2, (c + 1) / 2)) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            puffs += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
            phase += [(i / 10, 0)] * 2
        fbx.write(str(out), f"SM_{name}Smoke", [fbx.to_object(f"SM_{name}Smoke", np.array(puffs), 1, paint, extra=(phase,))])
    (out / "building.json").write_text(json.dumps(b, indent=1))
    shared = art / PICTURES
    shared.mkdir(exist_ok=True)
    for k in ("color", "normal", "orm", "glow"):
        a, z = tex / f"{PREFIX}_{k}.png", shared / f"T_{PICTURES}_{k}.png"
        if not z.exists() or z.stat().st_mtime < a.stat().st_mtime:
            shutil.copy(a, f"{z}.{os.getpid()}")
            os.replace(f"{z}.{os.getpid()}", z)  # several exports run at once
    print("EXPORT", name, len(t), "triangles,", kind, len(works), "shapes", len(info["hulls"]), "of the side", int((mark[:, 0, 0] == SIDE).sum()), int((data[3][:, 0, 0] == SIDE).sum()))


def glb(which, level, src, tex, out):
    import designs
    import kit
    import show
    import textures
    file = which if level == 1 else f"{which}-{level}"
    out.mkdir(parents=True, exist_ok=True)
    d = np.load(src / f"{file}-light.npz")
    models = {"light": (d["t"], d["mark"], 2048)}
    b = designs.make(which, level)
    faces, team = [], []
    for p in b.pieces:
        if p.phase != "frame":
            mine = [g for h in p.faces for g in kit.on_picture(h, p.mat)]
            faces += mine
            team += [p.mat in textures.TEAM] * len(mine)
    models["body"] = (*work.triangles(faces, work.shade(faces, work.tree_of(faces)), team), 4096)
    if level == 1:
        w, crane = dict(np.load(src / f"{file}-going-up.npz")), work.saved_crane(json.loads((src / f"{file}.json").read_text()))
        for n, p in zip((1, 2), getattr(b, "moments", (.30, .56))):  # foundation, half built
            models[f"stage-{n}"] = (*show.moment(w, crane, p), 2048)
    for name, (t, mark, size) in models.items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        m = bpy.data.materials.new("Building")
        m.use_nodes = True
        n, l = m.node_tree.nodes, m.node_tree.links
        s = next(x for x in n if x.type == "BSDF_PRINCIPLED")
        img = {}
        for k in ("color", "normal", "orm", "glow"):
            i = bpy.data.images.load(str(tex / f"{PREFIX}_{k}.png"))
            i.scale(size, size)
            if k in ("normal", "orm"):
                i.colorspace_settings.name = "Non-Color"
            img[k] = n.new("ShaderNodeTexImage")
            img[k].image = i
        tone = n.new("ShaderNodeVertexColor"); tone.layer_name = "Tone"
        mix = n.new("ShaderNodeMix"); mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"; mix.inputs[0].default_value = 1
        l.new(img["color"].outputs[0], mix.inputs[6]); l.new(tone.outputs[0], mix.inputs[7]); l.new(mix.outputs[2], s.inputs["Base Color"])
        nm = n.new("ShaderNodeNormalMap"); l.new(img["normal"].outputs[0], nm.inputs["Color"]); l.new(nm.outputs[0], s.inputs["Normal"])
        o = n.new("ShaderNodeSeparateColor"); l.new(img["orm"].outputs[0], o.inputs[0])
        l.new(o.outputs[1], s.inputs["Roughness"]); l.new(o.outputs[2], s.inputs["Metallic"])
        l.new(img["glow"].outputs[0], s.inputs["Emission Color"]); s.inputs["Emission Strength"].default_value = 1
        me = bpy.data.meshes.new(b.name)
        k = len(t)
        me.from_pydata(t[..., :3].reshape(-1, 3).tolist(), [], np.arange(k * 3).reshape(-1, 3).tolist())
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", t[..., 6:8].reshape(-1).astype(np.float32))
        c = np.ones((k * 3, 4), np.float32)
        c[:, :3] = mark[..., 1].reshape(-1, 1)
        me.color_attributes.new("Tone", "FLOAT_COLOR", "CORNER").data.foreach_set("color", c.reshape(-1))
        me.normals_split_custom_set(t[..., 3:6].reshape(-1, 3).tolist())
        me.materials.append(m)
        ob = bpy.data.objects.new(b.name, me)
        bpy.context.scene.collection.objects.link(ob)
        bpy.ops.export_scene.gltf(filepath=str(out / f"{name}.glb"), export_image_format="JPEG", export_jpeg_quality=88, export_tangents=False)
        print("GLB", file, name, k, "triangles", (out / f"{name}.glb").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    kind, which, level, *paths = sys.argv[sys.argv.index("--") + 1:]
    {"unreal": unreal, "glb": glb}[kind](which, int(level), *map(Path, paths))
