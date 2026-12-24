"""Leaves lit by the shape of the crown (T235, crown_light.ush), for the trees
of make_trees.py and import_megaplants.py."""
import os

import unreal

mel, eal, MP = unreal.MaterialEditingLibrary, unreal.EditorAssetLibrary, unreal.MaterialProperty
ROOT = "/Game/Warlords/Trees"
SAMPLE = "/ProceduralVegetationEditor/SampleAssets/Materials/MasterMaterials/MA_Foliage_Trees"
# From MaterialAttributeDefinitionMap.cpp
PINS = {"Normal": "0FA2821A200F4A4AB719B789C1259C64", "Specular": "9FDAB39925564CC98CD2D572C12C8FED",
        "Roughness": "D1DD967C4CAD47D39E6346FB08ECF210"}


def crown_normal(g, crown=(600, 600, 450)):
    """The nodes that give the direction in the world. crown: height of its
    middle, half its height, radius (cm)."""
    here = g.node(unreal.MaterialExpressionTransformPosition, transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD,
                  transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE)
    g.link(g.node(unreal.MaterialExpressionWorldPosition), "", here, "")
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "crown_light.ush")) as f:
        code = f.read()
    local = g.hlsl(code, {"P": (here, ""), "Crown": (g.vector("Crown", crown), ""), "Tuft": (g.scalar("CrownTuft", 45.0), ""),
                          "Relief": (g.scalar("CrownRelief", 0.45), ""), "Up": (g.scalar("CrownUp", 0.35), "")}, {"return": 3})
    world = g.node(unreal.MaterialExpressionTransform, transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_INSTANCE,
                   transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    g.link(local, "", world, "")
    return world


def fit(own, mesh):
    """Tell a material instance how big the crown of its tree is."""
    box = mesh.get_bounding_box()
    low, high = 0.15 * box.max.z, box.max.z
    radius = (box.max.x - box.min.x + box.max.y - box.min.y) / 4
    mel.set_material_instance_vector_parameter_value(own, "Crown", unreal.LinearColor((low + high) / 2, (high - low) / 2, radius, 0))


def sample_master(matgraph):
    """The engine's sample tree material with leaves lit by the crown and without shine."""
    path = f"{ROOT}/M_TreeLeaves"
    if eal.does_asset_exist(path):
        return eal.load_asset(path)
    m = eal.duplicate_asset(SAMPLE, path)
    g = matgraph.Graph(m)
    old = mel.get_material_property_input_node(m, MP.MP_MATERIAL_ATTRIBUTES)
    change = g.node(unreal.MaterialExpressionSetMaterialAttributes)
    change.set_editor_property("attribute_set_types", [unreal.GuidLibrary.parse_string_to_guid(x)[0] for x in PINS.values()])
    g.link(old, "", change, "")
    g.link(crown_normal(g), "", change, "Normal")
    # The shine of single leaves came out as white dots that blinked.
    g.link(g.scalar("LeafShine", 0.05), "", change, "Specular")
    g.link(g.const(0.9), "", change, "Roughness")
    g.out(change, MP.MP_MATERIAL_ATTRIBUTES)
    m.set_editor_property("tangent_space_normal", False)
    matgraph.finish(m)
    return m


def crown_parent(sample, matgraph):
    """The sample's own instance (pictures and switches), on our master."""
    path = f"{ROOT}/{sample.get_name()}_Crown"
    if eal.does_asset_exist(path):
        return eal.load_asset(path)
    own = eal.duplicate_asset(sample.get_path_name(), path)
    mel.set_material_instance_parent(own, sample_master(matgraph))
    mel.update_material_instance(own)
    eal.save_loaded_asset(own)
    return own
