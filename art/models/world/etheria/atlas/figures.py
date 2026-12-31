"""Photograph the castles and landmarks that stand on the map, without ground, by the camera and light of render.py (T716).

    blender -b --python figures.py -- <out folder> [--only siria,tower] [--ppu 160] [--samples 64]

Every figure is a PNG with its own shadow. `figures.json` beside them says, in units of the world picture, how large each picture is and where
in it the foot of the figure stands. The game draws them over the tiles, so that they can stay readable from afar.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).parent))
from render import Nodes, aim, light, put  # noqa: E402

ART = Path.home() / "Projects/warlords-media/art"
SOURCE = Path.home() / "Projects/warlords/unreal/WarlordsSpike/SourceArt"
# name: how wide on the map, then the pieces: file, place (x, y), turn in degrees, share of the width
FIGURES = {
    "castle-humans": (3.4, [("humans/palace/model/level-5", 0, 0, 28, 1)]),
    "castle-orcs": (3.4, [("orcs/orchold/model/level-5", 0, 0, 28, 1)]),
    "castle-dwarves": (3.4, [("dwarves/citadel-wbc2/model/level-5", 0, 0, 28, 1)]),
    "castle-high-elves": (3.2, [("high-elves/white-tower/model/level-5", 0, 0, 28, 1)]),
    "village": (1.7, [("humans/market/model/body", -0.36, -0.12, 25, 0.42), ("humans/stable/model/body", 0.30, 0.22, -50, 0.44),
                      ("humans/smithy/model/body", 0.22, -0.36, 60, 0.34), ("humans/human-tower/model/body", -0.10, 0.34, 10, 0.17)]),
    "tower": (0.75, [("humans/human-tower/model/body", 0, 0, 25, 1)]),
    "ruin": (1.5, [("Palace5/SM_Palace5Rubble.fbx", 0, 0, 25, 1)]),
    "mine": (1.35, [("common/gold-mine/model/body", 0, 0, 20, 1)]),
    # Small villages of a race from the buildings of its base; the numbers are those of details.py.
    "village-orcs-1": (1.7, [("orcs/orc-tower/model/body", -0.02, 0.30, 15, 0.20), ("orcs/hovel/model/body", -0.34, 0.06, 40, 0.27), ("orcs/hovel/model/body", 0.30, 0.10, -35, 0.27),
                             ("orcs/hovel/model/body", -0.10, -0.28, 100, 0.27), ("orcs/beast-pit/model/body", 0.28, -0.30, 20, 0.36)]),
    "village-orcs-2": (1.6, [("orcs/totem/model/body", 0.0, 0.04, 20, 0.24), ("orcs/shamans-hut/model/body", -0.32, 0.22, 35, 0.36), ("orcs/hovel/model/body", 0.33, 0.20, -40, 0.28),
                             ("orcs/hovel/model/body", -0.28, -0.26, 70, 0.28), ("orcs/hovel/model/body", 0.24, -0.30, 160, 0.28)]),
    "village-orcs-3": (1.6, [("orcs/goblin-tower/model/body", 0.30, 0.28, 15, 0.20), ("orcs/battleyard/model/body", -0.18, 0.14, 30, 0.46), ("orcs/hovel/model/body", 0.28, -0.12, -30, 0.28),
                             ("orcs/hovel/model/body", -0.16, -0.34, 80, 0.28)]),
    "totem": (1.4, [("orcs/totem/model/body", 0.0, 0.10, 20, 0.40), ("orcs/hovel/model/body", -0.34, -0.18, 40, 0.36),
                    ("orcs/hovel/model/body", 0.36, -0.12, -40, 0.32)]),
}


def newest(folder):
    found = sorted((ART / folder).glob("v*/*.glb"))
    if not found:
        raise SystemExit(f"no model in {ART / folder}")
    return found[-1]


def painted(folder, name):
    """The one material of the buildings of the game, whose pictures lie beside the FBX."""
    m = Nodes(name)
    pictures = {}
    for part in ("color", "orm", "normal", "glow"):
        path = folder / f"T_{name}_{part}.png"
        if path.exists():
            image = bpy.data.images.load(str(path), check_existing=True)
            if part in ("orm", "normal"):
                image.colorspace_settings.name = "Non-Color"
            pictures[part] = m.add("TexImage", settings={"image": image})
    m.feed(m.shader, {"Base_Color": pictures["color"], "Roughness": 0.85})
    return m.material


def piece(source):
    before = set(bpy.data.objects)
    if source.endswith(".fbx"):
        path = SOURCE / source
        bpy.ops.import_scene.fbx(filepath=str(path))
        about = json.loads((path.parent / "building.json").read_text())
        name = about.get("pictures", path.parent.name)
        material = painted(SOURCE / name, name)
        for thing in set(bpy.data.objects) - before:
            if thing.type == "MESH":
                thing.data.materials.clear()
                thing.data.materials.append(material)
    else:
        bpy.ops.import_scene.gltf(filepath=str(newest(source)))
    return [thing for thing in bpy.data.objects if thing not in before]


def bounds(things):
    corners = [thing.matrix_world @ Vector(corner) for thing in things if thing.type == "MESH" for corner in thing.bound_box]
    return [min(c[i] for c in corners) for i in range(3)], [max(c[i] for c in corners) for i in range(3)]


def build(wide, pieces):
    top = 0.0
    for source, x, y, turn, share in pieces:
        things = piece(source)
        bpy.context.view_layer.update()
        low, high = bounds(things)
        size = wide * share / max(high[0] - low[0], high[1] - low[1])
        middle = Vector(((low[0] + high[0]) / 2, (low[1] + high[1]) / 2, low[2]))
        move = Matrix.Translation((x * wide, y * wide, 0)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Scale(size, 4) @ Matrix.Translation(-middle)
        for thing in things:
            if thing.parent is None:
                thing.matrix_world = move @ thing.matrix_world
        top = max(top, (high[2] - low[2]) * size)
    return top


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--only")
    parser.add_argument("--ppu", type=float, default=160)
    parser.add_argument("--samples", type=int, default=64)
    options = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    out = options.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    table = out / "figures.json"
    about = json.loads(table.read_text()) if table.exists() else {}
    for name in options.only.split(",") if options.only else FIGURES:
        wide, pieces = FIGURES[name]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        top = build(wide, pieces)
        bpy.ops.mesh.primitive_plane_add(size=wide * 8)
        bpy.context.object.is_shadow_catcher = True
        light(scene)
        scene.camera = put("camera", bpy.data.cameras.new("camera"))
        scene.render.engine = "CYCLES"
        scene.render.film_transparent = True
        scene.cycles.samples, scene.cycles.use_denoising = options.samples, True
        scene.view_settings.look, scene.view_settings.exposure = "AgX - Medium High Contrast", 0.45
        left, right = wide * 0.72, wide * 0.72 + top * 1.0        # the shadow falls to the east
        up, down = top * math.cos(math.radians(48)) + wide * 0.62, wide * 0.62 + top * 0.35
        foot = 100 * math.sin(math.radians(48))
        aim(scene, (-left, foot - up, right, foot + down), options.ppu)
        scene.render.image_settings.color_mode = "RGBA"
        scene.render.filepath = str(out / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        about[name] = {"wide": round(left + right, 4), "high": round(up + down, 4), "foot": [round(left / (left + right), 4), round(up / (up + down), 4)]}
        table.write_text(json.dumps(about, indent=1) + "\n")
        print("FIGURE", name, about[name])


if __name__ == "__main__":
    main()
