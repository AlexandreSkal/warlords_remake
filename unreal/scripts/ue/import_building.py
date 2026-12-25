"""Make the Dwarf Citadel from the files of blender/export_fortress.py (T199, T356).

  scripts/headless.sh scripts/ue/import_building.py

The finished house (three versions by distance), the building site (one mesh
whose pieces M_CitadelSite and M_CitadelWorks move by the progress of the work),
the smoke, and BP_Citadel, a thin Blueprint of RTSBuilding (C++). Safe to run again.
`--look` only remakes the materials, `--meshes` leaves the pictures as they are.
A building over the limits of content/art/building-standard.json is refused."""
import json
import os
import sys

import unreal

HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
sys.path.insert(0, HERE)
import matgraph  # noqa: E402

NAME, ROOT, SHARED = "Citadel", "/Game/Warlords/Citadel", "/Game/Warlords/Buildings"
SRC = os.path.join(matgraph.source_dir(), NAME)
INFO = json.load(open(os.path.join(SRC, "building.json")))
LIMITS = json.load(open(os.path.join(HERE, "..", "..", "..", "content", "art", "building-standard.json")))["limits"]
SCREENS = [1.0, 0.35, 0.12]
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
meshes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
P = unreal.MaterialProperty
M = unreal

(FU0, FV0), (FU1, FV1) = INFO["flame"]
FLAME = f"float2({FU0:.6f}, {1 - FV1:.6f})", f"float2({FU1 - FU0:.6f}, {FV1 - FV0:.6f})"
# The tongues of fire lean and jump, more at their tips.
SWAY = f"""
float2 q = (UV - {FLAME[0]}) / {FLAME[1]};
float3 Move = 0;
if (all(q > -0.01) && all(q < 1.01)) {{
  float h = saturate(1 - q.y); h *= h;
  float b = T * 9 + dot(L, float3(.021, .017, 0));
  Move = h * float3(3 * sin(b) + 1.5 * sin(b * 2.3), 2 * cos(b * .8), 6 * sin(b * 1.4));
}}"""
C, SCALE = INFO["crane"], INFO["scale"]
xyz = lambda v: "float3({:.3f}, {:.3f}, {:.3f})".format(*v)
# Same rules as art/models/dwarves/citadel/fortress/going_up.py, Works.at(): metres of the art, whose front (-Y) is +X here.
SITE = SWAY + f"""
#define EASE(x) (saturate(x) * saturate(x) * (3 - 2 * saturate(x)))
float3 B = float3(-L.y, -L.x, L.z) / {100 * SCALE:.4f}, A = B;
if (P < Hours.x || P >= Hours.y) return float3(0, 0, -20000);
int k = round(Kind * 8);
float c = frac((P - {C["stage1"]:.4f}) / {C["cycle"]:.4f} + {C["atStage"]:.4f} + 8);
if (k == 5 && (c < .02 || c >= .69)) return float3(0, 0, -20000);
B += float3(Path, More.x) * (1 - EASE((P - Hours.x) / max(More.y, .0001)));
float put = P < .30 ? lerp(1.2, 2.2, saturate((P - .08) / .22)) : P < .56 ? lerp(2.2, 4.75, (P - .30) / .26) : lerp(4.75, 6, saturate((P - .56) / .19));
float over = put + 1.1;
float lift = c < .38 ? over * saturate((c - .05) / .33) : c < .54 ? over : c < .62 ? lerp(over, put, (c - .54) / .08) : c < .70 ? put : c < .76 ? lerp(put, over, (c - .70) / .06) : c < .88 ? over : over * (1 - (c - .88) / .12);
float turn = {C["pick"]:.5f} * (1 - EASE((c - .38) / .16) + EASE((c - .76) / .12));
if (k == 1) {{
  float a = lift / 2.5; float3 w = {xyz(C["wheel"])}, D = B - w;
  B = w + float3(D.x * cos(a) - D.z * sin(a), D.y, D.x * sin(a) + D.z * cos(a));
}}
if (k == 4 || k == 5 || (k == 3 && A.z < {C["tip"][2] / 2:.3f})) B.z += lift;
if (k >= 2) {{
  float3 m = {xyz(C["mast"])}, D = B - m;
  B = m + float3(D.x * cos(turn) - D.y * sin(turn), D.x * sin(turn) + D.y * cos(turn), D.z);
}}
float3 O = B - A;
return Move + float3(-O.y, -O.x, O.z) * {100 * SCALE:.4f};"""


# The cloth of the banners, by its place in the picture, takes the colour of the side (T284) and keeps folds and anvil.
(BU0, BV0), (BU1, BV1) = INFO["banner"]
DYE = f"""
if (any(UV < float2({BU0:.6f}, {1 - BV1:.6f})) || any(UV > float2({BU1:.6f}, {1 - BV0:.6f}))) return Paint;
float light = dot(Paint, float3(0.3, 0.59, 0.11)), blue = (Paint.b - max(Paint.r, Paint.g)) / (Paint.b + 0.0001);
float worn = light / 0.106;  // 1 is the usual brightness of that cloth
return lerp(Paint, (lerp(dot(Team, float3(0.3, 0.59, 0.11)), Team, 0.75) * 0.22 + 0.006) * min(worn, 1.6), smoothstep(0.10, 0.30, blue));"""


def surface(path, textures, code, inputs, name=NAME):
    """Colour times tone, normal, ORM, glow that flickers, and a move of the points."""
    m = matgraph.material(path)
    m.set_editor_property("two_sided", inputs)  # an unfinished dome is seen from inside
    g = matgraph.Graph(m)
    tone = g.node(M.MaterialExpressionVertexColor)
    color, normal, orm = (g.tex(textures[f"T_{name}_{k}"], param=k) for k in ("color", "normal", "orm"))
    own = name == NAME
    team = g.vector("TeamColor", (0.05, 0.15, 0.8))  # RTSBuilding.cpp always gives it
    team.set_editor_property("use_custom_primitive_data", True)
    team.set_editor_property("primitive_data_index", 1)
    dyed = g.hlsl(DYE, {"Paint": (color, "RGB"), "Team": (team, ""),
                        "UV": (g.node(M.MaterialExpressionTextureCoordinate), "")}, {"return": 3}) if own else color
    g.out(g.op(M.MaterialExpressionMultiply, dyed, tone), P.MP_BASE_COLOR)
    g.out(normal, P.MP_NORMAL, "RGB")
    for pin, prop in (("R", P.MP_AMBIENT_OCCLUSION), ("G", P.MP_ROUGHNESS), ("B", P.MP_METALLIC)):
        g.out(orm, prop, pin)
    time = g.node(M.MaterialExpressionTime)
    place = g.node(M.MaterialExpressionWorldPosition)
    if own:
        glow = g.tex(textures[f"T_{name}_glow"], param="glow")
        shine = g.hlsl("return G * S * (1 + .10 * sin(T * 7 + dot(W, .004)) + .06 * sin(T * 16.1 + dot(W, .007)));",
                       {"G": (glow, "RGB"), "S": (g.scalar("glow strength", 1.5), ""), "T": (time, ""), "W": (place, "")}, {"shine": 3})
        g.out(shine, P.MP_EMISSIVE_COLOR)
    uv = [g.node(M.MaterialExpressionTextureCoordinate, coordinate_index=i) for i in range(4)]
    given = {"UV": (uv[0], ""), "L": (g.node(M.MaterialExpressionLocalPosition), ""), "T": (time, "")}
    if inputs:
        progress = g.node(M.MaterialExpressionScalarParameter, parameter_name="progress", default_value=1.0,
                          use_custom_primitive_data=True, primitive_data_index=0)
        given.update({"Hours": (uv[1], ""), "Path": (uv[2], ""), "More": (uv[3], ""), "Kind": (tone, "A"), "P": (progress, "")})
    move = g.hlsl(code, given, {"move": 3})
    world = g.node(M.MaterialExpressionTransform, transform_source_type=M.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,
                   transform_type=M.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    g.link(move, "", world, "")
    g.out(world, P.MP_WORLD_POSITION_OFFSET)
    matgraph.finish(m)
    return m


def smoke(path):
    """Puffs that face the camera, rise from the chimney, grow and fade."""
    m = matgraph.material(path)
    m.set_editor_property("blend_mode", M.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("shading_model", M.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", True)
    g = matgraph.Graph(m)
    time, local = g.node(M.MaterialExpressionTime), g.node(M.MaterialExpressionLocalPosition)
    uv, phase = (g.node(M.MaterialExpressionTextureCoordinate, coordinate_index=i) for i in (0, 1))
    x, y, z = INFO["smoke"]
    age = "float a = frac(T * .11 + F.x);"
    move = g.hlsl(age + f"""
float3 centre = float3({x * 100:.1f}, {-y * 100:.1f}, {z * 100:.1f});
float3 at = centre + float3(70 * a * a + 12 * sin(F.x * 40 + T * .6) * a, 25 * a, 260 * a);
float size = 26 + 95 * a; float2 q = UV - .5;
float3 right = mul(ResolvedView.ViewRight, (float3x3)DFHackToFloat(GetPrimitiveData(Parameters).WorldToLocal)), up = mul(ResolvedView.ViewUp, (float3x3)DFHackToFloat(GetPrimitiveData(Parameters).WorldToLocal));
return at + (right * q.x - up * q.y) * size - L;""",
                  {"UV": (uv, ""), "F": (phase, ""), "T": (time, ""), "L": (local, "")}, {"move": 3})
    world = g.node(M.MaterialExpressionTransform, transform_source_type=M.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,
                   transform_type=M.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    g.link(move, "", world, "")
    g.out(world, P.MP_WORLD_POSITION_OFFSET)
    thick = g.hlsl(age + """
float2 q = (UV - .5) * 2, s = UV * 3 + F.x * 17 + float2(0, T * .12);
float n = .5 + .25 * sin(s.x * 4.1 + sin(s.y * 5.3 + F.x * 9)) + .25 * sin(s.y * 6.7 + sin(s.x * 7.9));
return saturate(1 - dot(q, q)) * saturate(.35 + n) * saturate(a * 6) * (1 - a) * .6;""",
                   {"UV": (uv, ""), "F": (phase, ""), "T": (time, "")}, {"thick": 1})
    g.out(thick, P.MP_OPACITY)
    g.out(g.vector("smoke", (.24, .23, .22)), P.MP_EMISSIVE_COLOR)
    matgraph.finish(m)
    return m


def read_mesh(name, walls=False):
    """walls: also take the simple shapes named UCX_ (Interchange reads them only with this flag)."""
    task, ui = unreal.AssetImportTask(), unreal.FbxImportUI()
    for key, value in dict(import_mesh=True, import_as_skeletal=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH,
                           import_materials=False, import_textures=False, import_animations=False).items():
        ui.set_editor_property(key, value)
    data = ui.get_editor_property("static_mesh_import_data")
    for key, value in dict(combine_meshes=True, auto_generate_collision=walls, generate_lightmap_u_vs=False, remove_degenerates=False,
                           normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS_AND_TANGENTS,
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
    for key, value in dict(use_full_precision_u_vs=True, remove_degenerates=False, recompute_normals=False, recompute_tangents=False,
                           generate_lightmap_u_vs=False).items():
        build.set_editor_property(key, value)
    meshes.set_lod_build_settings(mesh, 0, build)
    return mesh


def blueprint(finished, site, puffs):
    where = f"{ROOT}/BP_{NAME}"
    if eal.does_asset_exist(where):
        bp = eal.load_asset(where)
    else:
        factory = unreal.BlueprintFactory()
        factory.set_editor_property("parent_class", unreal.RTSBuilding)
        bp = tools.create_asset(f"BP_{NAME}", ROOT, unreal.Blueprint, factory)
    cdo = unreal.get_default_object(unreal.BlueprintEditorLibrary.generated_class(bp))
    lamps = [matgraph.struct(unreal.RTSBuildingLight, place=unreal.Vector(p[0] * 100, -p[1] * 100, p[2] * 100),
                             candelas=8.0 * light["strength"], lit_from=INFO["fire"][light["kind"]])
             for light in INFO["lights"] for p in [light["position"]]]
    for key, value in dict(finished=finished, site=site, smoke_puffs=puffs, lights=lamps, build_seconds=30.0).items():
        cdo.set_editor_property(key, value)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)


def materials(textures):
    return (surface(f"{ROOT}/M_{NAME}", textures, SWAY + "\nreturn Move;", False),
            surface(f"{ROOT}/M_{NAME}Site", textures, SITE, True),
            surface(f"{ROOT}/M_{NAME}Works", textures, SITE.replace(SWAY, "float3 Move = 0;"), True, f"{NAME}Works"))


FILES = {f"T_{who}_{k}": size for who, sizes in ((NAME, (4096, 4096, 2048, 2048)), (f"{NAME}Works", (2048, 2048, 1024)))
         for k, size in zip(("color", "normal", "orm", "glow"), sizes)}


def build():
    kinds = {"color": "color", "normal": "normal_gl", "orm": "mask", "glow": "color"}
    known = "--meshes" in sys.argv
    textures = {k: eal.load_asset(f"{ROOT}/{k}") for k in FILES} if known else matgraph.import_textures({k: (os.path.join(SRC, f"{k}.png"), kinds[k.rsplit("_", 1)[1]]) for k in FILES}, ROOT)
    for key, size in FILES.items() if not known else ():
        textures[key].set_editor_property("max_texture_size", size)
        eal.save_loaded_asset(textures[key])
    house, site_house, works = materials(textures)
    puff = smoke(f"{SHARED}/M_ChimneySmoke")
    finished = read_mesh(f"SM_{NAME}", walls=True)
    options = unreal.StaticMeshReductionOptions()
    options.set_editor_property("auto_compute_lod_screen_size", False)
    options.set_editor_property("reduction_settings", [matgraph.struct(unreal.StaticMeshReductionSettings, percent_triangles=p, screen_size=s)
                                                       for p, s in zip((1.0, .5, .18), SCREENS)])
    meshes.set_lods(finished, options)
    site, puffs = read_mesh(f"SM_{NAME}Site", walls=True), read_mesh(f"SM_{NAME}Smoke")
    for mesh, use in ((finished, (house,)), (site, (site_house, works)), (puffs, (puff,))):
        slots = mesh.get_editor_property("static_materials")
        names = [str(one.get_editor_property("material_slot_name")) for one in slots]
        if len(use) > 1 and not any(n.endswith("Works") for n in names):
            raise RuntimeError(f"{mesh.get_name()} lost the material of the works: {names}")
        for slot, name in enumerate(names):
            mesh.set_material(slot, use[-1] if name.endswith("Works") else use[0])
    # the shader moves the points: tell the engine how far
    puffs.set_editor_property("positive_bounds_extension", unreal.Vector(150, 150, 350))
    puffs.set_editor_property("negative_bounds_extension", unreal.Vector(150, 150, 50))
    site.set_editor_property("positive_bounds_extension", unreal.Vector(150, 150, 300))
    for mesh in (finished, site, puffs):
        eal.save_loaded_asset(mesh, only_if_is_dirty=False)
    count = [finished.get_num_triangles(i) for i in range(finished.get_num_lods())]
    used = {str(s.get_editor_property("material_interface").get_name()) for s in finished.get_editor_property("static_materials")}
    print(f"finished {count} triangles, materials {used}, site {site.get_num_triangles(0)}, size {finished.get_bounds().box_extent * 2}")
    if count[0] > LIMITS["triangles"] or len(count) < LIMITS["versions"] or len(used) > LIMITS["materials"]:
        raise RuntimeError(f"{NAME} stays out of the game: limits {LIMITS}")
    shapes = [meshes.get_convex_collision_count(mesh) for mesh in (finished, site)]
    if min(shapes) < 4:
        raise RuntimeError(f"units would walk through the walls: {shapes} simple shapes")
    blueprint(finished, site, puffs)
    for old in (f"{ROOT}/SM_{NAME}_1", f"{ROOT}/SM_{NAME}_2"):  # the far versions are made here since T356
        if eal.does_asset_exist(old):
            eal.delete_asset(old)
    print(f"{NAME} ready")


if "--look" in sys.argv:
    materials({k: eal.load_asset(f"{ROOT}/{k}") for k in FILES})
else:
    build()
