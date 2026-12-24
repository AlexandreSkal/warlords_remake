"""Turn the downloaded test buildings into one FBX each for Unreal (T143).

    blender -b --factory-startup --python-exit-code 1 \
        -P scripts/blender/test_buildings.py -- <SourceArt/TestBuildings>

Writes ue/House1..4.fbx and ue/Castle.fbx (four round towers, walls, a gate
and house 3 as the hall) in centimetres, origin at the ground centre, and
the textures as ue/textures/T_<material>_<map>.*. Material names are the
key between the FBX slots and the textures.
"""
import glob
import math
import os
import re
import shutil
import sys

import bpy
from mathutils import Matrix, Vector

SRC = os.path.abspath(sys.argv[-1])
OUT = os.path.join(SRC, "ue")
TEX = os.path.join(OUT, "textures")
# Blender Internal materials lost their texture link in current Blender.
HOUSE_TEX = {
    "Brick": "GreyBricks.jpg", "GreyBricks": "GreyBricks.jpg", "GreyBrick2": "GreyBricks2.jpg",
    "GreyStone2": "GreyStone2.jpg", "LogEdgeWeathered": "TreeLogEdgeWeathered.jpg",
    "Plaster": "PlasterLarge.jpg", "RoofTiles": "RoofTiles.jpg", "RoofTiles3": "RoofTiles.jpg",
    "RustedMetal": "Rusted Metal.jpg", "Stone": "Stone.jpg", "Wood": "Wood.jpg",
    "WindowBlue1": "WindowBlue1", "WindowBlue2": "WindowsBlue2.jpg",
    "DoorType1_1": "DoorType1_1.jpg", "DoorType1_2": "DoorType1_2.jpg",
}


def base(name):
    return re.sub(r"\.\d+$", "", name)


def save_textures():
    for mat in {base(m.name) for m in bpy.data.materials} & set(HOUSE_TEX):
        path = os.path.join(TEX, f"T_{mat}_diff.png")
        img = next((i for i in bpy.data.images if base(i.name) == HOUSE_TEX[mat] and i.size[0]), None)
        if img is None:
            raise RuntimeError(f"no image for {mat}")
        if not os.path.exists(path):
            img.file_format = "PNG"
            img.save(filepath=path)


def join(name, objects):
    """Join copies of the objects into one mesh, origin at the ground centre."""
    parts = []
    for o, world in objects:
        # evaluated mesh: the houses still carry modifiers
        mesh = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        mesh.transform(world)
        if world.determinant() < 0:
            mesh.flip_normals()
        active = mesh.uv_layers.active
        for layer in [u.name for u in mesh.uv_layers if active and u.name != active.name]:
            mesh.uv_layers.remove(mesh.uv_layers[layer])
        if mesh.uv_layers:
            mesh.uv_layers[0].name = "UVMap"
        for i, m in enumerate(mesh.materials):
            if m:  # the evaluated mesh points at read-only material copies
                mesh.materials[i] = bpy.data.materials.get(base(m.name)) or m.original
        part = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(part)
        parts.append(part)
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    whole = bpy.context.view_layer.objects.active
    corners = [Vector(c) for c in whole.bound_box]
    centre = [(min(c[i] for c in corners) + max(c[i] for c in corners)) / 2 for i in (0, 1)]
    whole.data.transform(Matrix.Translation((-centre[0], -centre[1], 0)))
    whole.name = name
    return whole


def export(obj):
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 0.01
    obj.data.transform(Matrix.Scale(100, 4))
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, f"{obj.name}.fbx"), use_selection=True,
                             object_types={"MESH"}, apply_scale_options="FBX_SCALE_NONE",
                             mesh_smooth_type="FACE", axis_forward="-Y", axis_up="Z")
    obj.data.transform(Matrix.Scale(0.01, 4))
    bpy.context.view_layer.update()
    print(f"[buildings] {obj.name}: {[round(d, 1) for d in obj.dimensions]} m, "
          f"{len(obj.data.polygons)} faces, slots {[m.name for m in obj.data.materials if m]}")


def house(i):
    blend = glob.glob(os.path.join(SRC, "houses", str(i), "**", "*.blend"), recursive=True)[0]
    bpy.ops.wm.open_mainfile(filepath=blend, use_scripts=False)
    bpy.context.view_layer.update()
    save_textures()
    meshes = [(o, o.matrix_world.copy()) for o in bpy.context.scene.objects if o.type == "MESH"]
    return join(f"House{i}", meshes)


def castle():
    hall_file = os.path.join(OUT, "_hall.blend")
    hall = house(3)
    bpy.data.libraries.write(hall_file, {hall}, fake_user=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(SRC, "fort", "fort.gltf"))
    with bpy.data.libraries.load(hall_file) as (src, dst):
        dst.objects = list(src.objects)
    hall = dst.objects[0]
    bpy.context.scene.collection.objects.link(hall)
    os.remove(hall_file)
    bpy.context.view_layer.update()

    def piece(name, x, y, turn):
        o = bpy.data.objects["modular_fort_01_" + name]
        c = [o.matrix_world @ Vector(v) for v in o.bound_box]
        centre = Vector((min(v.x for v in c) + max(v.x for v in c), min(v.y for v in c) + max(v.y for v in c), 0)) / 2
        return o, Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Translation(-centre) @ o.matrix_world

    r, quarter = 13.5, 3.7
    parts = [piece("tower_round", x, y, 0) for x in (-r, r) for y in (-r, r)]
    parts += [piece("wall_thin_straight_01", r, 0, 0), piece("wall_thin_straight_01", -r, 0, 180),
              piece("wall_thin_straight_01", 0, r, 90),
              piece("wall_thin_gate_01", -quarter, -r, -90), piece("wall_thin_straight_04", quarter, -r, -90),
              (hall, Matrix.Translation((0, 2, 0)))]
    whole = join("Castle", parts)
    for m in whole.data.materials:
        m.name = re.sub(r"modular_fort_01_(\w+)_1$", r"Fort_\1", m.name)
    for part in ("wall", "trim", "plaster"):
        for kind in ("diff", "nor_gl"):
            shutil.copy(os.path.join(SRC, "fort", "textures", f"modular_fort_01_{part}_{kind}_1k.jpg"),
                        os.path.join(TEX, f"T_Fort_{part}_{kind}.jpg"))
    return whole


os.makedirs(TEX, exist_ok=True)
for n in (1, 2, 3, 4):
    export(house(n))
export(castle())
