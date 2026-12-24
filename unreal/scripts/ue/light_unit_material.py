"""The one material of all light units (T177), and the colours a look may
change in it and in the ground (T200)."""
import unreal

import matgraph

MASTER = "/Game/Warlords/Units/M_LightUnit"
LOOK = "/Game/Warlords/Look/MPC_Look"
# Name: value that changes nothing. Looks give others (unreal/looks/looks.json).
#   *Tint         rgb multiplies the colour, a is the saturation
#   UnitShade     r tones whites down, g darkens folds, b least roughness
#   GroundShade   r more bare earth between the grass, g least roughness of mud
COLORS = {"UnitTint": (1, 1, 1, 1), "UnitShade": (0, 0, 0, 0), "GroundTint": (1, 1, 1, 1),
          "GroundShade": (0, 0, 0, 0), "GrassTint": (1, 1, 1, 1)}
CODE = """
float l = dot(C, float3(0.3, 0.59, 0.11));
float3 c = lerp(l.xxx, C, Tint.a) * Tint.rgb;
c *= 1 - Shade.r * smoothstep(0.12, 0.65, l);
c *= lerp(1, Orm.r * Orm.r, Shade.g);
OutRough = max(Orm.g, Shade.b);
return c;
"""
eal, mel = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary


def collection():
    if eal.does_asset_exist(LOOK):
        c = eal.load_asset(LOOK)
    else:
        folder, name = LOOK.rsplit("/", 1)
        c = matgraph.tools.create_asset(name, folder, unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
    have = {str(p.get_editor_property("parameter_name")) for p in c.get_editor_property("vector_parameters")}
    if have != set(COLORS):
        c.set_editor_property("vector_parameters", [
            matgraph.struct(unreal.CollectionVectorParameter, parameter_name=n, default_value=unreal.LinearColor(*v)) for n, v in COLORS.items()])
        eal.save_loaded_asset(c)
    return c


def look(g, name):
    """An input for Graph.hlsl: the four numbers of one look colour."""
    return g.node(unreal.MaterialExpressionCollectionParameter, collection=collection(), parameter_name=name), ""


def build(textures):
    """textures: a unit's color, normal and orm, shown until an instance sets its own."""
    m = matgraph.material(MASTER)
    g = matgraph.Graph(m)
    P = unreal.MaterialProperty
    out = {}
    for kind in ("color", "normal", "orm"):
        out[kind] = g.node(unreal.MaterialExpressionTextureSampleParameter2D, parameter_name=kind, texture=textures[kind],
                           sampler_type=matgraph.KINDS["mask" if kind == "orm" else kind][3])
    e = g.hlsl(CODE, {"C": (out["color"], "RGB"), "Orm": (out["orm"], "RGB"), "Tint": look(g, "UnitTint"), "Shade": look(g, "UnitShade")},
               {"return": 3, "OutRough": 1})
    g.out(e, P.MP_BASE_COLOR, "return")
    g.out(e, P.MP_ROUGHNESS, "OutRough")
    g.out(out["normal"], P.MP_NORMAL, "RGB")
    g.out(out["orm"], P.MP_AMBIENT_OCCLUSION, "R")
    g.out(out["orm"], P.MP_METALLIC, "B")
    for usage in (unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH, unreal.MaterialUsage.MATUSAGE_INSTANCED_SKINNED_MESH):
        mel.set_base_material_usage(m, usage)
    matgraph.finish(m)
    return m
