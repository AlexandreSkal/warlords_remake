"""The look of the fog of war (T327): /Game/Warlords/Vision/M_FogOfWar.

A picture after the light and before the bloom: black where the side has never
been, dark and paler in colour where it knows the land, clear where it sees.
UWarSight lays it over the view and draws its texture Land: red is seen, green
is known, one texel for each cell. Run through headless.sh; safe to run again."""
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
import matgraph  # noqa: E402

LOOK = """
// The same layout as FWarMapView: down the picture is +X, to the right -Y.
float2 land = Land.SampleLevel(View.SharedBilinearClampedSampler, float2(Half - P.y, P.x + Half) / (2.0 * Half), 0).rg;
land = smoothstep(0.0, 1.0, land);
float3 pale = lerp(dot(Scene.rgb, float3(0.3, 0.59, 0.11)), Scene.rgb, 0.6);
return lerp(pale * Dark, Scene.rgb, land.r) * land.g;
"""

m = matgraph.material("/Game/Warlords/Vision/M_FogOfWar")
m.set_editor_property("material_domain", unreal.MaterialDomain.MD_POST_PROCESS)
m.set_editor_property("blendable_location", unreal.BlendableLocation.BL_SCENE_COLOR_BEFORE_BLOOM)
g = matgraph.Graph(m)
land = g.node(unreal.MaterialExpressionTextureObjectParameter, parameter_name="Land", texture=unreal.load_asset("/Engine/EngineResources/Black"),
              sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
look = g.hlsl(LOOK, {
    "P": (g.node(unreal.MaterialExpressionWorldPosition), ""),
    "Scene": (g.node(unreal.MaterialExpressionSceneTexture, scene_texture_id=unreal.SceneTextureId.PPI_POST_PROCESS_INPUT0), "Color"),
    "Land": (land, ""),
    "Half": (g.scalar("Half", 12000.0), ""),
    "Dark": (g.scalar("Dark", 0.34), ""),
}, {"return": 3})
g.out(look, unreal.MaterialProperty.MP_EMISSIVE_COLOR)
matgraph.finish(m)
print("fog of war made")
