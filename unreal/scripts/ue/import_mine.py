"""Make a mine from the files of blender/export_mine.py (T381).

  scripts/headless.sh "scripts/ue/import_mine.py OreMine"

The finished mine (three versions by distance), its return (one mesh whose pieces M_<Name>Site and M_<Name>TeamSite
put where the table T_<Name>Move says for the progress of the work), and BP_<Name>, a thin Blueprint of
RTSBuilding (C++). `fires` of the export become flames that show when the mine is whole. Safe to run again. `--look` only remakes the materials, `--meshes` leaves the pictures as they are.
A mine over the limits of content/art/building-standard.json is refused."""
import json
import os
import sys

import unreal

HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
sys.path.insert(0, HERE)
import matgraph  # noqa: E402

NAME = next(a for a in sys.argv[1:] if not a.startswith("-"))
ROOT = f"/Game/Warlords/{NAME}"
SRC = os.path.join(matgraph.source_dir(), NAME)
INFO = json.load(open(os.path.join(SRC, "building.json")))
LIMITS = json.load(open(os.path.join(HERE, "..", "..", "..", "content", "art", "building-standard.json")))["limits"]
VERSIONS = ((1.0, 1.0), (.5, .35), (.18, .12))  # share of the triangles, size on the screen
GLOWS = os.path.exists(os.path.join(SRC, f"T_{NAME}_glow.png"))  # stone does not
CLOTH = .42 / .62  # the colour of a side is bright; the grey paint of the picture is .62
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
meshes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
P, M = unreal.MaterialProperty, unreal

TURNED = "float3 Turned = {v} + 2 * (Q.w * cross(Q.xyz, {v}) + cross(Q.xyz, cross(Q.xyz, {v})));"
# The table is told in export_mine.py. L: the corner in the finished mine.
PLACE = f"""
int c = int(Column.x * {INFO["columns"]}), n = {INFO["steps"]};
float4 Middle = Places.Load(int3(c, 0, 0)), Hours = Places.Load(int3(c, 1, 0));
float at = saturate(P) * n; int i = min(int(at), n - 1); float k = at - i;
float4 Far = lerp(Places.Load(int3(c, 2 + i, 0)), Places.Load(int3(c, 3 + i, 0)), k);
float4 Qa = Places.Load(int3(c, 3 + n + i, 0)), Qb = Places.Load(int3(c, 4 + n + i, 0));
float Size = lerp(length(Qa), length(Qb), k);
float4 Q = normalize(lerp(Qa, Qb, k));
Turn = Q; Stage = Far.w;
if (P < Hours.x || P >= Hours.y || (P >= Hours.z && P < Hours.w)) return float3(0, 0, -20000);
float3 v = L - Middle.xyz;
{TURNED.format(v="v")}
return Turned * Size - v + Far.xyz;"""


def surface(path, textures, team, moves):
    """Colour times shade, normal, ORM and the glow if it has one; `team` takes the colour of the side, `moves` reads the table."""
    m = matgraph.material(path)
    m.set_editor_property("two_sided", True)  # as the approved model: broken walls are seen from inside
    m.set_editor_property("tangent_space_normal", not moves)
    g = matgraph.Graph(m)
    color, normal, orm = (g.tex(textures[f"T_{NAME}_{k}"], param=k) for k in ("color", "normal", "orm"))
    tone = g.node(M.MaterialExpressionVertexColor)
    shade = (tone, "R")
    if moves:
        progress = g.node(M.MaterialExpressionScalarParameter, parameter_name="progress", default_value=1.0,
                          use_custom_primitive_data=True, primitive_data_index=0)
        table = g.node(M.MaterialExpressionTextureObject, texture=textures[f"T_{NAME}Move"], sampler_type=M.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        place = g.hlsl(PLACE, {"L": (g.node(M.MaterialExpressionLocalPosition), ""), "P": (progress, ""), "Places": (table, ""),
                               "Column": (g.node(M.MaterialExpressionTextureCoordinate, coordinate_index=1), "")}, {"move": 3, "Turn": 4, "Stage": 1})
        world = g.node(M.MaterialExpressionTransform, transform_source_type=M.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,
                       transform_type=M.MaterialVectorCoordTransform.TRANSFORM_WORLD)
        g.link(place, "return", world, "")
        g.out(world, P.MP_WORLD_POSITION_OFFSET)
        turn, stage = g.node(M.MaterialExpressionVertexInterpolator), g.node(M.MaterialExpressionVertexInterpolator)
        g.link(place, "Turn", turn, "")
        g.link(place, "Stage", stage, "")
        local = g.node(M.MaterialExpressionTransform, transform_source_type=M.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT,
                       transform_type=M.MaterialVectorCoordTransform.TRANSFORM_LOCAL)
        g.link(normal, "RGB", local, "")
        turned = g.hlsl("float4 Q = normalize(Turn);" + TURNED.format(v="N") + " return Turned;", {"N": (local, ""), "Turn": (turn, "")}, {"n": 3})
        facing = g.node(M.MaterialExpressionTransform, transform_source_type=M.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,
                        transform_type=M.MaterialVectorCoordTransform.TRANSFORM_WORLD)
        g.link(turned, "", facing, "")
        g.out(facing, P.MP_NORMAL)
        shade = (g.hlsl("return S < 1 ? lerp(T.x, T.y, S) : lerp(T.y, T.z, saturate(S - 1));", {"T": (tone, ""), "S": (stage, "")}, {"shade": 1}), "")
    else:
        g.out(normal, P.MP_NORMAL, "RGB")
    paint = g.op(M.MaterialExpressionMultiply, color, shade[0], "RGB", shade[1])
    if team:
        side = g.vector("TeamColor", (0.3, 0.29, 0.28))  # RTSBuilding.cpp always gives it
        side.set_editor_property("use_custom_primitive_data", True)
        side.set_editor_property("primitive_data_index", 1)
        paint = g.op(M.MaterialExpressionMultiply, paint, g.op(M.MaterialExpressionMultiply, side, g.const(CLOTH)))
    elif GLOWS:
        fire = g.node(M.MaterialExpressionScalarParameter, parameter_name="fire", default_value=1.0, use_custom_primitive_data=True, primitive_data_index=4)
        shine = g.hlsl("return pow(G, float3(1, 1.6, 2)) * S * lerp(.02, 1, F) * (1 + .08 * sin(T * 1.7 + W.x * .03) + .05 * sin(T * 3.9 + W.y * .04));",
                       {"G": (g.tex(textures[f"T_{NAME}_glow"], param="glow"), "RGB"), "S": (g.scalar("glow strength", 0.85), ""), "F": (fire, ""),
                        "T": (g.node(M.MaterialExpressionTime), ""), "W": (g.node(M.MaterialExpressionLocalPosition), "")}, {"shine": 3})
        g.out(shine, P.MP_EMISSIVE_COLOR)
        # What glows takes no other light: the lamp and the sun would wash the orange out.
        paint = g.hlsl("return C * (1 - saturate(F * dot(G, float3(1, .5, 0))));", {"C": (paint, ""), "F": (fire, ""), "G": (g.tex(textures[f"T_{NAME}_glow"], param="glow"), "RGB")}, {"unlit": 3})
    if not team and INFO.get("dull"):  # crystals turn grey in a dry mine
        fire = g.node(M.MaterialExpressionScalarParameter, parameter_name="fire", default_value=1.0, use_custom_primitive_data=True, primitive_data_index=4)
        paint = g.hlsl(f"return lerp(dot(C, float3(.3, .6, .1)) * .45, C, max(F, 1 - ({INFO['dull']})));", {"C": (paint, ""), "F": (fire, "")}, {"alive": 3})
    g.out(paint, P.MP_BASE_COLOR)
    g.out(g.op(M.MaterialExpressionMultiply, shade[0], g.const(.5), shade[1]), P.MP_SPECULAR)
    for pin, prop in (("R", P.MP_AMBIENT_OCCLUSION), ("G", P.MP_ROUGHNESS), ("B", P.MP_METALLIC)):
        g.out(orm, prop, pin)
    matgraph.finish(m)
    return m


def flames(path):
    """Tongues of fire on upright cards that turn to the camera (T410): yellow at the foot, red and torn at the tip."""
    m = matgraph.material(path)
    m.set_editor_property("blend_mode", M.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("shading_model", M.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", True)
    g = matgraph.Graph(m)
    uv, hour, wide = (g.node(M.MaterialExpressionTextureCoordinate, coordinate_index=i) for i in range(3))
    time, local = g.node(M.MaterialExpressionTime), g.node(M.MaterialExpressionLocalPosition)
    progress = g.node(M.MaterialExpressionScalarParameter, parameter_name="progress", default_value=1.0, use_custom_primitive_data=True, primitive_data_index=0)
    move = g.hlsl("""
float2 size = float2(W.x, H.y) * 100, q = float2(UV.x - .5, 1 - UV.y);
float3 foot = L - float3(0, -q.x * size.x, q.y * size.y);
float3 right = mul(ResolvedView.ViewRight, (float3x3)DFHackToFloat(GetPrimitiveData(Parameters).WorldToLocal));
float grown = saturate((P - .945) / .04);  // the hours of the approved film
return foot + (normalize(float3(right.xy, 0)) * q.x * size.x + float3(0, 0, q.y * size.y * (.9 + .1 * sin(T * 5 + H.x * 40)))) * grown - L;""",
                  {"UV": (uv, ""), "H": (hour, ""), "W": (wide, ""), "T": (time, ""), "L": (local, ""), "P": (progress, "")}, {"move": 3})
    world = g.node(M.MaterialExpressionTransform, transform_source_type=M.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,
                   transform_type=M.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    g.link(move, "", world, "")
    g.out(world, P.MP_WORLD_POSITION_OFFSET)
    look = g.hlsl("""
struct Cloud {
    float at(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
    float soft(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f);
        return lerp(lerp(at(i), at(i + float2(1, 0)), f.x), lerp(at(i + float2(0, 1)), at(i + 1), f.x), f.y); }
} cloud;
float x = (UV.x - .5) * 2, t = 1 - UV.y;
float n = cloud.soft(float2(x * 1.3 + H.x * 57, t * 2.2 - T * 2.1)) * .65 + cloud.soft(float2(x * 3.1 + H.x * 91, t * 5 - T * 3.7)) * .35;
float body = .78 * pow(sin(3.1416 * min(1, .28 + .72 * t)), .9) * (1 - .25 * t) + .02;
float inside = 1 - abs(x + (n - .5) * 1.1 * t) / body;
Thick = smoothstep(0, .4, inside) * smoothstep(1.02, .6, t + (n - .5) * .7) * smoothstep(0, .06, t) * .92;
float heat = saturate(t * 1.05 + (.45 - inside) * .5);
return lerp(lerp(float3(1, .60, .14), float3(1, .24, .02), smoothstep(.05, .55, heat)), float3(.7, .06, .006), smoothstep(.55, 1, heat)) * S;""",
                  {"UV": (uv, ""), "H": (hour, ""), "T": (time, ""), "S": (g.scalar("fire strength", 1.6), "")}, {"look": 3, "Thick": 1})
    g.out(look, P.MP_EMISSIVE_COLOR, "return")
    g.out(look, P.MP_OPACITY, "Thick")
    matgraph.finish(m)
    return m


def materials(textures):
    return {(team, moves): surface(f"{ROOT}/M_{NAME}{'Team' if team else ''}{'Site' if moves else ''}", textures, team, moves)
            for team in (False, True) for moves in (False, True)}


def pictures():
    kinds = {"color": "color", "normal": "normal_gl", "orm": "mask", "glow": "color"}
    kinds = {k: kind for k, kind in kinds.items() if GLOWS or k != "glow"}
    sizes = {"color": 4096, "normal": 4096, "orm": 2048, "glow": 2048}
    out = matgraph.import_textures({f"T_{NAME}_{k}": (os.path.join(SRC, f"T_{NAME}_{k}.png"), kind) for k, kind in kinds.items()}, ROOT)
    for k, size in ((k, sizes[k]) for k in kinds):
        out[f"T_{NAME}_{k}"].set_editor_property("max_texture_size", size)
        eal.save_loaded_asset(out[f"T_{NAME}_{k}"])
    task = unreal.AssetImportTask()
    for key, value in dict(filename=os.path.join(SRC, f"T_{NAME}Move.exr"), destination_path=ROOT, automated=True, replace_existing=True, save=False).items():
        task.set_editor_property(key, value)
    tools.import_asset_tasks([task])
    table = eal.load_asset(f"{ROOT}/T_{NAME}Move")
    for key, value in dict(compression_settings=unreal.TextureCompressionSettings.TC_HDR, srgb=False, never_stream=True, filter=unreal.TextureFilter.TF_NEAREST,
                           mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS, power_of_two_mode=unreal.TexturePowerOfTwoSetting.NONE,
                           lod_group=unreal.TextureGroup.TEXTUREGROUP_COLOR_LOOKUP_TABLE).items():
        table.set_editor_property(key, value)
    eal.save_loaded_asset(table)
    size = table.blueprint_get_size_x(), table.blueprint_get_size_y()
    if size != (INFO["columns"], INFO["rows"]):
        raise RuntimeError(f"the table of places came as {size}, not {INFO['columns']} x {INFO['rows']}")


def read_mesh(name):
    task, ui = unreal.AssetImportTask(), unreal.FbxImportUI()
    for key, value in dict(import_mesh=True, import_as_skeletal=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH,
                           import_materials=False, import_textures=False, import_animations=False).items():
        ui.set_editor_property(key, value)
    data = ui.get_editor_property("static_mesh_import_data")
    for key, value in dict(combine_meshes=True, auto_generate_collision=True, generate_lightmap_u_vs=False, remove_degenerates=False,  # with this flag UCX_ shapes are read
                           normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,
                           vertex_color_import_option=unreal.VertexColorImportOption.REPLACE).items():
        data.set_editor_property(key, value)
    for key, value in dict(filename=os.path.join(SRC, name + ".fbx"), destination_path=ROOT, automated=True, replace_existing=True,
                           save=True, options=ui).items():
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


def blueprint(finished, site, fire):
    where = f"{ROOT}/BP_{NAME}"
    if eal.does_asset_exist(where):
        bp = eal.load_asset(where)
    else:
        factory = unreal.BlueprintFactory()
        factory.set_editor_property("parent_class", unreal.RTSBuilding)
        bp = tools.create_asset(f"BP_{NAME}", ROOT, unreal.Blueprint, factory)
    cdo = unreal.get_default_object(unreal.BlueprintEditorLibrary.generated_class(bp))
    lamps = [matgraph.struct(unreal.RTSBuildingLight, place=unreal.Vector(*light["position"]), candelas=8.0 * light["strength"], lit_from=light["from"])
             for light in INFO["lights"]]
    # build_seconds is for the whole way from empty ground; a mine begins at its ruin.
    for key, value in dict(finished=finished, site=site, smoke_puffs=fire, lights=lamps, build_seconds=INFO["returnSeconds"] / (1 - INFO["ruin"]), ruin=INFO["ruin"]).items():
        cdo.set_editor_property(key, value)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)


def load_pictures():
    return {k: eal.load_asset(f"{ROOT}/{k}") for k in [f"T_{NAME}_{k}" for k in ("color", "normal", "orm", "glow") if GLOWS or k != "glow"] + [f"T_{NAME}Move"]}


def build():
    if "--meshes" not in sys.argv:
        pictures()
    look = materials(load_pictures())
    finished, site = read_mesh(f"SM_{NAME}"), read_mesh(f"SM_{NAME}Site")
    options = unreal.StaticMeshReductionOptions()
    options.set_editor_property("auto_compute_lod_screen_size", False)
    options.set_editor_property("reduction_settings", [matgraph.struct(unreal.StaticMeshReductionSettings, percent_triangles=p, screen_size=s) for p, s in VERSIONS])
    meshes.set_lods(finished, options)
    for mesh, moves in ((finished, False), (site, True)):
        names = [str(one.get_editor_property("material_slot_name")) for one in mesh.get_editor_property("static_materials")]
        if sorted(n.split("_")[0] for n in names) != ["mine", "team"]:
            raise RuntimeError(f"{mesh.get_name()} has the materials {names}")
        for slot, name in enumerate(names):
            mesh.set_material(slot, look[name.startswith("team"), moves])
    # The shader moves the points: tell the engine how far. The finished places do not reach the pieces beside the mine.
    site.set_editor_property("positive_bounds_extension", unreal.Vector(350, 350, 250))
    site.set_editor_property("negative_bounds_extension", unreal.Vector(350, 350, 100))
    for mesh in (finished, site):
        eal.save_loaded_asset(mesh, only_if_is_dirty=False)
    count = [finished.get_num_triangles(i) for i in range(finished.get_num_lods())]
    used = {str(s.get_editor_property("material_interface").get_name()) for s in finished.get_editor_property("static_materials")}
    print(f"finished {count} triangles, materials {used}, return {site.get_num_triangles(0)}, size {finished.get_bounds().box_extent * 2}")
    if count[0] > LIMITS["triangles"] or len(count) < LIMITS["versions"] or len(used) > LIMITS["materials"]:
        raise RuntimeError(f"{NAME} stays out of the game: limits {LIMITS}")
    shapes = [meshes.get_convex_collision_count(mesh) for mesh in (finished, site)]
    if min(shapes) < 3:
        raise RuntimeError(f"units would walk through the walls: {shapes} simple shapes")
    if not 200 < finished.get_bounds().box_extent.x < 1500:
        raise RuntimeError("the model came in at a wrong scale")
    fire = None
    if INFO.get("fires"):
        fire = read_mesh(f"SM_{NAME}Fire")
        fire.set_material(0, flames(f"{ROOT}/M_{NAME}Fire"))
        for side in ("positive", "negative"):  # the shader turns the cards round
            fire.set_editor_property(f"{side}_bounds_extension", unreal.Vector(60, 60, 20))
        eal.save_loaded_asset(fire, only_if_is_dirty=False)
    blueprint(finished, site, fire)
    print(f"{NAME} ready")


if "--look" in sys.argv:
    materials(load_pictures())
    if INFO.get("fires"):
        flames(f"{ROOT}/M_{NAME}Fire")
else:
    build()
