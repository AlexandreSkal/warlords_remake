"""Make the pieces of the walls from the files of blender/export_walls.py (T592).

  scripts/headless.sh "scripts/ue/import_walls.py"

/Game/Warlords/Walls/SM_<Stone|Wood|Bone><Piece>, three versions by distance, one material for each wall and one for its
building site. The game puts the pieces together: Game/Buildings/WarWallLook.cpp. Custom data of a piece: 0 the progress
of the work, 1 to 3 the colour of its side, as a model of RTSBuilding. Safe to run again; `--look` only remakes the
materials; `Bone` (or another wall) brings in only that one. Too heavy for content/art/building-standard.json, and nothing of it is saved for the game."""
import glob
import json
import os
import sys

import unreal

HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
sys.path.insert(0, HERE)
import matgraph  # noqa: E402

ROOT = "/Game/Warlords/Walls"
SRC = os.path.join(matgraph.source_dir(), "Walls")
LIMITS = json.load(open(os.path.join(HERE, "..", "..", "..", "content", "art", "building-standard.json")))["limits"]
VERSIONS = ((1.0, 1.0), (.5, .2), (.22, .07))  # share of the triangles, size on the screen
FALL, DROP = .035, 120  # how long a part comes down, a share of the work, and from how high, cm of the art
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
meshes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
P, M = unreal.MaterialProperty, unreal

# What is blue on the picture takes the colour of the side and keeps its wear. `worn` is the usual brightness of that paint.
DYE = """
float light = dot(Paint, float3(0.3, 0.59, 0.11)), blue = (Paint.b - max(Paint.r, Paint.g)) / (Paint.b + 0.0001);
return lerp(Paint, (lerp(dot(Team, float3(0.3, 0.59, 0.11)), Team, 0.55) * 0.75 + 0.01) * min(light / 0.10, 1.6), smoothstep(0.30, 0.50, blue));"""
WORK = f"""
if (P < Hours.x || P >= Hours.y) return float3(0, 0, -20000);
float up = 1 - saturate((P - Hours.x) / {FALL});
return float3(0, 0, {DROP} * up * up);"""


def surface(wall, moves):
    m = matgraph.material(f"{ROOT}/M_{wall}Wall{'Site' if moves else ''}")
    m.set_editor_property("two_sided", moves)  # half a wall is seen from inside
    g = matgraph.Graph(m)
    color, normal, orm = (g.tex(eal.load_asset(f"{ROOT}/T_{wall}_{k}"), param=k) for k in ("color", "normal", "orm"))
    team = g.vector("TeamColor", (0.05, 0.15, 0.8))
    team.set_editor_property("use_custom_primitive_data", True)
    team.set_editor_property("primitive_data_index", 1)
    hours, tone = (g.node(M.MaterialExpressionTextureCoordinate, coordinate_index=i) for i in (1, 2))
    g.out(g.hlsl(f"float3 seen; {{ {DYE.replace('return', 'seen =')} }} return seen * Tone.x;", {"Paint": (color, "RGB"), "Team": (team, ""), "Tone": (tone, "")}, {"paint": 3}), P.MP_BASE_COLOR)
    g.out(normal, P.MP_NORMAL, "RGB")
    for pin, prop in (("R", P.MP_AMBIENT_OCCLUSION), ("G", P.MP_ROUGHNESS), ("B", P.MP_METALLIC)):
        g.out(orm, prop, pin)
    if moves:
        progress = g.node(M.MaterialExpressionScalarParameter, parameter_name="progress", default_value=1.0, use_custom_primitive_data=True, primitive_data_index=0)
        place = g.hlsl(WORK, {"P": (progress, ""), "Hours": (hours, "")}, {"move": 3})
        world = g.node(M.MaterialExpressionTransform, transform_source_type=M.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,
                       transform_type=M.MaterialVectorCoordTransform.TRANSFORM_WORLD)
        g.link(place, "", world, "")
        g.out(world, P.MP_WORLD_POSITION_OFFSET)
    matgraph.finish(m)
    return m


def read_mesh(name):
    task, ui = unreal.AssetImportTask(), unreal.FbxImportUI()
    for key, value in dict(import_mesh=True, import_as_skeletal=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH,
                           import_materials=False, import_textures=False, import_animations=False).items():
        ui.set_editor_property(key, value)
    data = ui.get_editor_property("static_mesh_import_data")
    for key, value in dict(combine_meshes=True, auto_generate_collision=False, generate_lightmap_u_vs=False, remove_degenerates=False,
                           normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():
        data.set_editor_property(key, value)
    for key, value in dict(filename=os.path.join(SRC, name + ".fbx"), destination_path=ROOT, automated=True, replace_existing=True,
                           save=False, options=ui).items():
        task.set_editor_property(key, value)
    tools.import_asset_tasks([task])
    mesh = eal.load_asset(f"{ROOT}/{name}")
    if not isinstance(mesh, unreal.StaticMesh):
        raise RuntimeError(f"{name} did not import; the folder has {eal.list_assets(ROOT)}")
    build = meshes.get_lod_build_settings(mesh, 0)
    for key, value in dict(use_full_precision_u_vs=True, remove_degenerates=False, recompute_normals=False, recompute_tangents=True,
                           use_mikk_t_space=True, generate_lightmap_u_vs=False).items():
        build.set_editor_property(key, value)
    meshes.set_lod_build_settings(mesh, 0, build)
    return mesh


def bring(name, look):
    mesh = read_mesh(name)
    site = name.endswith("Site")
    if not site and "Rubble" not in name and "Fire" not in name:
        options = unreal.StaticMeshReductionOptions()
        options.set_editor_property("auto_compute_lod_screen_size", False)
        options.set_editor_property("reduction_settings", [matgraph.struct(unreal.StaticMeshReductionSettings, percent_triangles=p, screen_size=s) for p, s in VERSIONS])
        meshes.set_lods(mesh, options)
    for slot in range(len(mesh.get_editor_property("static_materials"))):
        mesh.set_material(slot, look)
    if site:
        mesh.set_editor_property("positive_bounds_extension", unreal.Vector(0, 0, DROP))
    # The mouse finds the wall itself: a shape round it would hide who stands behind its merlons.
    mesh.get_editor_property("body_setup").set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    count = [mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())]
    if count[0] > LIMITS["triangles"]:
        raise RuntimeError(f"{name} stays out of the game: {count[0]} triangles, limits {LIMITS}")
    box = mesh.get_bounding_box()
    print(f"{name} {count} triangles, {[round(v) for v in box.min.to_tuple()]} to {[round(v) for v in box.max.to_tuple()]}")
    eal.save_loaded_asset(mesh, only_if_is_dirty=False)


WALLS = [w for w in ("Stone", "Wood", "Bone") if w in sys.argv] or [w for w in ("Stone", "Wood", "Bone") if os.path.exists(os.path.join(SRC, f"T_{w}_color.png"))]
if "--look" not in sys.argv:
    files = {f"T_{wall}_{k}": (os.path.join(SRC, f"T_{wall}_{k}.png"), kind) for wall in WALLS
             for k, kind in {"color": "color", "normal": "normal_gl", "orm": "mask"}.items()}
    for name, picture in matgraph.import_textures(files, ROOT).items():
        picture.set_editor_property("max_texture_size", 2048 if name.endswith("orm") else 4096)
        eal.save_loaded_asset(picture)
looks = {(wall, moves): surface(wall, moves) for wall in WALLS for moves in (False, True)}
if "--look" not in sys.argv:
    flames = eal.load_asset("/Game/Warlords/OreMine2/M_OreMine2Fire")  # its cards are told the same way
    if not flames:
        raise RuntimeError("import OreMine2 first: the brazier burns with its fire")
    for path in sorted(glob.glob(os.path.join(SRC, "SM_*.fbx"))):
        name = os.path.basename(path)[:-4]
        wall = next((w for w in WALLS if name.startswith(f"SM_{w}")), None)
        if not wall:
            continue
        bring(name, flames if name.endswith("Fire") else looks[wall, name.endswith("Site")])
print("Walls ready")
