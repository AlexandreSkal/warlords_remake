"""Make a building from the files in SourceArt/<Name>: the Dwarf Citadel of
blender/export_fortress.py (T199, T356), or another one, as the Dwarven Tower of
blender/export_tower.py (T380) or the Armory of blender/export_armory.py (T402).

  scripts/headless.sh "scripts/ue/import_building.py [Name]"     Citadel when no name is given

The finished house (three versions by distance), the building site (one mesh
whose pieces M_<Name>Site moves by the progress of the work), the smoke, and
BP_<Name>, a thin Blueprint of RTSBuilding (C++). The match finds it by that name:
the one in content/balance without spaces. Safe to run again.
What a building has is in its building.json: `move` is the shader code of its
work (without it, the rules of the Citadel, `SITE`), `side` how it takes the
colour of its side (`also`: more kinds that do, as sheets in the crane; without it, `banner`), `smoke` (`smokeColour`: not the grey of a chimney), `lights`, and `flags`, false
when it needs no stand-in flags to tell whose it is. `site` is false for a higher
level that only has its finished look, as Citadel3Wbc2 (T419). `raise` is the work
that turns the level below into this one (T436): SM_<Name>Raise, whose materials are
named after the buildings whose pictures they show; import those buildings first. Pictures `glow` and those
of the works (`T_<Name>Works_*`) are only for a building that has them.
`--look` only remakes the materials, `--meshes` leaves the pictures as they are,
`--raise` only brings in that work for a building that is here already, `--rubble` only SM_<Name>Rubble, what is left of
it when it is destroyed (blender/make_rubble.py, T452).
`pictures`: the name of a folder of SourceArt whose pictures several buildings share (T607, HumanBuildings); they come in
once, and again with `--pictures`.
A building over the limits of content/art/building-standard.json is refused."""
import json
import os
import re
import sys

import unreal

HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
sys.path.insert(0, HERE)
import matgraph  # noqa: E402

NAME = next((a for a in sys.argv[1:] if not a.startswith("--")), "Citadel")
ROOT, SHARED = f"/Game/Warlords/{NAME}", "/Game/Warlords/Buildings"
SRC = os.path.join(matgraph.source_dir(), NAME)
INFO = json.load(open(os.path.join(SRC, "building.json")))
PICTURES = INFO.get("pictures", NAME)  # whose colours, normals and so on it shows
PICTURE_ROOT, PICTURE_SRC = f"/Game/Warlords/{PICTURES}", os.path.join(matgraph.source_dir(), PICTURES)
LIMITS = json.load(open(os.path.join(HERE, "..", "..", "..", "content", "art", "building-standard.json")))["limits"]
SCREENS = [1.0, 0.35, 0.12]
WHEEL = 2.3  # m from the middle of the wheel of a crane to its end
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
meshes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
P = unreal.MaterialProperty
M = unreal



def sway():
    """The tongues of fire lean and jump, more at their tips."""
    if "flame" not in INFO:
        return "float3 Move = 0;"
    (u0, v0), (u1, v1) = INFO["flame"]
    low, wide = f"float2({u0:.6f}, {1 - v1:.6f})", f"float2({u1 - u0:.6f}, {v1 - v0:.6f})"
    return f"""
float2 q = (UV - {low}) / {wide};
float3 Move = 0;
if (all(q > -0.01) && all(q < 1.01)) {{
  float h = saturate(1 - q.y); h *= h;
  float b = T * 9 + dot(L, float3(.021, .017, 0));
  Move = h * float3(3 * sin(b) + 1.5 * sin(b * 2.3), 2 * cos(b * .8), 6 * sin(b * 1.4));
}}"""


SCALE = INFO["scale"]
SWAY = sway()


def own_site(move):
    """The movement a building brings along: it works in metres of the art, whose front (-Y) is +X here."""
    code = "\n".join(move)
    crane = re.search(r"if \(k >= (\d) && k <= (\d)\)", code)
    (wx, wy), (mx, my) = (map(float, re.search(rf"float3 {one} = float3\(([-\d.]+), ([-\d.]+)", code).groups()) for one in "wm")
    tread = WHEEL if wx > mx else -WHEEL
    corners = [(-my * 100, -mx * 100), (-wy * 100, -(wx + tread) * 100)]  # its mast and the far end of its wheel, in cm of the mesh
    shut = " || ".join(f"(Free.{side} > 0 && {max(sign * at[axis] for at in corners):.1f} > Free.{side})"
                       for side, axis, sign in (("x", 0, 1), ("y", 0, -1), ("z", 1, 1), ("w", 1, -1)))
    # Beside a neighbour a crane that does not fit whole stays away (T585); what else stands there is cut in surface().
    kind = "int k = int(round(Kind));"
    if code.count(kind) != 1:
        raise RuntimeError("the work does not say which pieces are of the crane")
    code = code.replace(kind, f"{kind}\nif (k >= {crane[1]} && k <= {crane[2]} && ({shut})) return GONE;").replace("GONE", "float3(0, 0, -20000)")
    return SWAY + f"""
float3 A = float3(-L.y, -L.x, L.z) / {100 * SCALE:.4f};
float Kind = Mark.x;
{code}
float3 O = B - A;
return Move + float3(-O.y, -O.x, O.z) * {100 * SCALE:.4f};"""


def citadel_site():
    """Same rules as art/models/dwarves/citadel/fortress/going_up.py, Works.at(): metres of the art, whose front (-Y) is +X here."""
    C = INFO["crane"]
    xyz = lambda v: "float3({:.3f}, {:.3f}, {:.3f})".format(*v)
    return SWAY + f"""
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


HAS_SITE = INFO.get("site", True)
SITE = "" if not HAS_SITE else own_site(INFO["move"]) if "move" in INFO else citadel_site()


def dye():
    """What is blue on the picture takes the colour of the side (T284) and keeps folds, anvil and rivets: the
    cloth of the banners by its place in the picture, or, with `side`, the pieces marked with its kind."""
    if "side" in INFO:
        side = INFO["side"]
        where, worn, share = f"if ({' && '.join(f'abs(Mark.x - {k}) > 0.5' for k in (side['kind'], *side.get('also', ())))}) return Paint;", side["worn"], side["share"]
        pure = side["pure"]
    else:
        (u0, v0), (u1, v1) = INFO["banner"]
        where, worn, share = f"if (any(UV < float2({u0:.6f}, {1 - v1:.6f})) || any(UV > float2({u1:.6f}, {1 - v0:.6f}))) return Paint;", 0.106, 0.22
        pure = 0.75
    return f"""
{where}
float light = dot(Paint, float3(0.3, 0.59, 0.11)), blue = (Paint.b - max(Paint.r, Paint.g)) / (Paint.b + 0.0001);
float worn = light / {worn};  // 1 is the usual brightness of that cloth
return lerp(Paint, (lerp(dot(Team, float3(0.3, 0.59, 0.11)), Team, {pure}) * {share} + 0.006) * min(worn, 1.6), smoothstep(0.10, 0.30, blue));"""


DYE = dye()
MARK = {False: 1, True: 4} if "side" in INFO else None  # the pair (kind, shade) of a finished house and of a site


def surface(path, textures, code, inputs, name=PICTURES, own=None):
    """Colour times tone, normal, ORM, glow that flickers, and a move of the points. own: what is of the side takes its colour."""
    m = matgraph.material(path)
    m.set_editor_property("two_sided", inputs)  # an unfinished dome is seen from inside
    m.set_editor_property("blend_mode", M.BlendMode.BLEND_MASKED if inputs else M.BlendMode.BLEND_OPAQUE)
    g = matgraph.Graph(m)
    tone = g.node(M.MaterialExpressionVertexColor)
    mark = g.node(M.MaterialExpressionTextureCoordinate, coordinate_index=MARK[inputs]) if MARK else None
    color, normal, orm = (g.tex(textures[f"T_{name}_{k}"], param=k) for k in ("color", "normal", "orm"))
    own = name == PICTURES if own is None else own
    team = g.vector("TeamColor", (0.05, 0.15, 0.8))  # RTSBuilding.cpp always gives it
    team.set_editor_property("use_custom_primitive_data", True)
    team.set_editor_property("primitive_data_index", 1)
    given = {"Paint": (color, "RGB"), "Team": (team, ""), "UV": (g.node(M.MaterialExpressionTextureCoordinate), "")}
    if mark:
        given["Mark"] = (mark, "")
    dyed = g.hlsl(DYE, given, {"return": 3}) if own else color
    shade = g.hlsl("return Mark.yyy;", {"Mark": (mark, "")}, {"shade": 3}) if mark else tone
    g.out(g.op(M.MaterialExpressionMultiply, dyed, shade), P.MP_BASE_COLOR)
    g.out(normal, P.MP_NORMAL, "RGB")
    for pin, prop in (("R", P.MP_AMBIENT_OCCLUSION), ("G", P.MP_ROUGHNESS), ("B", P.MP_METALLIC)):
        g.out(orm, prop, pin)
    time = g.node(M.MaterialExpressionTime)
    place = g.node(M.MaterialExpressionWorldPosition)
    if f"T_{name}_glow" in textures:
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
        free = g.node(M.MaterialExpressionVectorParameter, parameter_name="free", default_value=unreal.LinearColor(0, 0, 0, 0),
                      use_custom_primitive_data=True, primitive_data_index=5)  # RTSBuilding::SetFree
        free4 = g.op(M.MaterialExpressionAppendVector, free, free, "", "A")
        given["Free"] = (free4, "")
        here = g.node(M.MaterialExpressionLocalPosition)
        g.out(g.hlsl("float4 far = float4(L.x, -L.x, L.y, -L.y); return any(Free > 0 && far > Free) ? 0 : 1;", {"L": (here, ""), "Free": (free4, "")}, {"seen": 1}),
              P.MP_OPACITY_MASK)
        if mark:  # its kind is there
            del given["Kind"]
            given["Mark"] = (mark, "")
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
    g.out(g.vector("smoke", tuple(INFO.get("smokeColour", (.24, .23, .22)))), P.MP_EMISSIVE_COLOR)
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


def raising():
    """The work from the level below, or None: one mesh, with a material for each building whose pictures it shows."""
    if "raise" not in INFO:
        return None
    mesh = read_mesh(f"SM_{NAME}Raise", walls=True)
    names = [str(one.get_editor_property("material_slot_name")) for one in mesh.get_editor_property("static_materials")]
    if sorted(names) != sorted(INFO["raise"]["pictures"]):
        raise RuntimeError(f"{mesh.get_name()} has the materials {names}")
    for slot, who in enumerate(names):
        pictures = {f"T_{who}_{k}": eal.load_asset(f"/Game/Warlords/{who}/T_{who}_{k}") for k in ("color", "normal", "orm")}
        if None in pictures.values():
            raise RuntimeError(f"import {who} first: {NAME} is raised from it")
        mesh.set_material(slot, surface(f"{ROOT}/M_{NAME}Raise_{who}", pictures, own_site(INFO["raise"]["move"]), True, who, True))
    # The crane swings and pieces come from beside their places.
    mesh.set_editor_property("positive_bounds_extension", unreal.Vector(300, 300, 300))
    mesh.set_editor_property("negative_bounds_extension", unreal.Vector(300, 300, 0))
    if meshes.get_convex_collision_count(mesh) < 4:
        raise RuntimeError("the mouse would not find it during the work")
    eal.save_loaded_asset(mesh, only_if_is_dirty=False)
    print(f"raise {mesh.get_num_triangles(0)} triangles, materials {names}")
    return mesh


def rubble():
    """Its broken walls, in the look of the finished house; None when blender/make_rubble.py has not made them."""
    if not os.path.exists(os.path.join(SRC, f"SM_{NAME}Rubble.fbx")):
        return None
    mesh = read_mesh(f"SM_{NAME}Rubble")
    for slot in range(len(mesh.get_editor_property("static_materials"))):
        mesh.set_material(slot, eal.load_asset(f"{ROOT}/M_{NAME}"))
    eal.save_loaded_asset(mesh, only_if_is_dirty=False)
    whole = eal.load_asset(f"{ROOT}/SM_{NAME}").get_bounding_box()
    box = mesh.get_bounding_box()
    print(f"rubble {mesh.get_num_triangles(0)} triangles, {box.min} to {box.max}; whole {whole.min} to {whole.max}")
    if mesh.get_num_triangles(0) > LIMITS["triangles"]:
        raise RuntimeError(f"too heavy: limits {LIMITS}")
    return mesh


def set_mesh(field, mesh):
    bp = eal.load_asset(f"{ROOT}/BP_{NAME}")
    unreal.get_default_object(unreal.BlueprintEditorLibrary.generated_class(bp)).set_editor_property(field, mesh)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)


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
             for light in INFO.get("lights", ()) for p in [light["position"]]]
    for key, value in dict(finished=finished, site=site, smoke_puffs=puffs, lights=lamps, build_seconds=30.0, stand_in_flags=INFO.get("flags", True)).items():
        cdo.set_editor_property(key, value)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)


def materials(textures):
    house = surface(f"{ROOT}/M_{NAME}", textures, SWAY + "\nreturn Move;", False)
    if not HAS_SITE:
        return (house,)
    site = surface(f"{ROOT}/M_{NAME}Site", textures, SITE, True)
    if f"T_{NAME}Works_color" not in FILES:
        return house, site
    return house, site, surface(f"{ROOT}/M_{NAME}Works", textures, SITE.replace(SWAY, "float3 Move = 0;"), True, f"{NAME}Works")


FILES = {f"T_{who}_{k}": size for who, sizes in ((PICTURES, (4096, 4096, 2048, 2048)), (f"{NAME}Works", (2048, 2048, 1024)))
         for k, size in zip(("color", "normal", "orm", "glow"), sizes) if os.path.exists(os.path.join(PICTURE_SRC, f"T_{who}_{k}.png"))}


def build():
    kinds = {"color": "color", "normal": "normal_gl", "orm": "mask", "glow": "color"}
    known = "--meshes" in sys.argv or PICTURES != NAME and "--pictures" not in sys.argv and all(eal.does_asset_exist(f"{PICTURE_ROOT}/{k}") for k in FILES)
    textures = {k: eal.load_asset(f"{PICTURE_ROOT}/{k}") for k in FILES} if known else matgraph.import_textures({k: (os.path.join(PICTURE_SRC, f"{k}.png"), kinds[k.rsplit("_", 1)[1]]) for k in FILES}, PICTURE_ROOT)
    for key, size in FILES.items() if not known else ():
        textures[key].set_editor_property("max_texture_size", size)
        eal.save_loaded_asset(textures[key])
    house, *on_site = materials(textures)
    finished = read_mesh(f"SM_{NAME}", walls=True)
    options = unreal.StaticMeshReductionOptions()
    options.set_editor_property("auto_compute_lod_screen_size", False)
    options.set_editor_property("reduction_settings", [matgraph.struct(unreal.StaticMeshReductionSettings, percent_triangles=p, screen_size=s)
                                                       for p, s in zip((1.0, .5, .18), SCREENS)])
    meshes.set_lods(finished, options)
    site, puffs = read_mesh(f"SM_{NAME}Site", walls=True) if HAS_SITE else None, None
    made = [(finished, (house,))] + ([(site, on_site)] if site else [])
    if "smoke" in INFO:
        puffs = read_mesh(f"SM_{NAME}Smoke")
        made.append((puffs, (smoke(f"{SHARED}/M_ChimneySmoke" if PICTURES == NAME else f"{ROOT}/M_{NAME}Smoke"),)))
    for mesh, use in made:
        slots = mesh.get_editor_property("static_materials")
        names = [str(one.get_editor_property("material_slot_name")) for one in slots]
        if len(use) > 1 and not any(n.endswith("Works") for n in names):
            raise RuntimeError(f"{mesh.get_name()} lost the material of the works: {names}")
        for slot, name in enumerate(names):
            mesh.set_material(slot, use[-1] if name.endswith("Works") else use[0])
    # the shader moves the points: tell the engine how far
    if puffs:
        puffs.set_editor_property("positive_bounds_extension", unreal.Vector(150, 150, 350))
        puffs.set_editor_property("negative_bounds_extension", unreal.Vector(150, 150, 50))
    if site:
        site.set_editor_property("positive_bounds_extension", unreal.Vector(150, 150, 300))
    for mesh, _ in made:
        eal.save_loaded_asset(mesh, only_if_is_dirty=False)
    count = [finished.get_num_triangles(i) for i in range(finished.get_num_lods())]
    used = {str(s.get_editor_property("material_interface").get_name()) for s in finished.get_editor_property("static_materials")}
    print(f"finished {count} triangles, materials {used}, site {site.get_num_triangles(0) if site else None}, size {finished.get_bounds().box_extent * 2}")
    if count[0] > LIMITS["triangles"] or len(count) < LIMITS["versions"] or len(used) > LIMITS["materials"]:
        raise RuntimeError(f"{NAME} stays out of the game: limits {LIMITS}")
    shapes = [meshes.get_convex_collision_count(mesh) for mesh, _ in made if mesh != puffs]
    if min(shapes) < 4:
        raise RuntimeError(f"units would walk through the walls: {shapes} simple shapes")
    blueprint(finished, site, puffs)
    set_mesh("from_below", raising())
    set_mesh("rubble", rubble())
    for old in (f"{ROOT}/SM_{NAME}_1", f"{ROOT}/SM_{NAME}_2"):  # the far versions are made here since T356
        if eal.does_asset_exist(old):
            eal.delete_asset(old)
    print(f"{NAME} ready")


if "--look" in sys.argv:
    materials({k: eal.load_asset(f"{PICTURE_ROOT}/{k}") for k in FILES})
    raising()
elif "--raise" in sys.argv:
    set_mesh("from_below", raising())
    print(f"{NAME} ready")
elif "--rubble" in sys.argv:
    set_mesh("rubble", rubble())
    print(f"{NAME} ready")
else:
    build()
