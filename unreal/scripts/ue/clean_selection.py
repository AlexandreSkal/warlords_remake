"""Selection as in War for Westeros (T156): rings on the ground, no text. Since T722 also a mark under every unit.

Makes the material of the rings (drawn by RTSSelectionRings.cpp) and takes
the word "selected" on each unit and the "SELECTED: N" counter out of the
Strategy sample's HUD. The drag box stays. Run through headless.sh; safe to
run again."""
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
import matgraph  # noqa: E402

HUD = "/Game/Variant_Strategy/Blueprints/BP_StrategyHUD"
MP = unreal.MaterialProperty
LINE = """
#define UV(XY) (((XY) - Centre.xy) / Width + 0.5)
float3 scene = Scene.rgb;
float2 uv = UV(P.xy);
if (any(uv != saturate(uv)) || max(Field.SampleLevel(View.SharedBilinearClampedSampler, uv, 0).r,
    Marks.SampleLevel(View.SharedBilinearClampedSampler, uv, 0).a) < 0.004) return scene;
float feet = Centre.z + (Heights.SampleLevel(View.SharedPointClampedSampler, uv, 0).r * 65535.0 - 32768.0) / 8.0;
// Read the ring where this line of sight meets the height of the feet, so it
// stays smooth over blades of grass and bumps. P moves by a part of a pixel
// each frame (TSR jitter) and the picture does not, so the line of sight comes
// from the screen, or the ring shimmers.
float2 ndc = (GetViewportUV(Parameters) * 2.0 - 1.0) * float2(1.0, -1.0);
float3 ray = mul(float3(ndc.x / View.ViewToClip._m00, ndc.y / View.ViewToClip._m11, 1.0), (float3x3)View.ViewToTranslatedWorld);
uv = UV(Eye.xy + ray.xy * (feet - Eye.z) / min(ray.z, -0.01));
// The field is 0.5 on the outline and spans 80 cm (RTSSelection::Reach x 2).
float cm = (Field.SampleLevel(View.SharedBilinearClampedSampler, uv, 0).r - 0.5) * 80.0;
// At least about two pixels wide, however far the camera is.
float px = 2.0 * Depth / (View.ViewToClip._m00 * View.ViewSizeAndInvSize.x);
float ring = saturate((max(2.0, px * 0.9) - abs(cm)) / px + 0.5);
// Legs, shields and roofs above the ground hide the ring.
float low = saturate((35.0 - abs(P.z - feet)) / 10.0);
// Under every unit a soft patch in the colour of its side, as light as the ground there (T722).
float3 side = Marks.SampleLevel(View.SharedPointClampedSampler, uv, 0).rgb;
float in_side = (Marks.SampleLevel(View.SharedBilinearClampedSampler, uv, 0).a - 0.5) * 80.0;
scene = lerp(scene, side * (0.25 + dot(scene, float3(0.3, 0.59, 0.11))), smoothstep(-35.0, 25.0, in_side) * low * MarkStrength);
// The ring has dark edges and a pale middle: a plain blue one is lost in the shade.
float edge = saturate((max(5.0, px * 2.4) - abs(cm)) / px + 0.5);
float middle = saturate((max(0.7, px * 0.35) - abs(cm)) / px + 0.5);
scene *= 1.0 - 0.45 * edge * low;
return lerp(scene, lerp(Colour, 0.9, middle * 0.6), ring * low * Strength);
#undef UV
"""


def rings():
    m = matgraph.material("/Game/Warlords/Selection/M_SelectionRings")
    m.set_editor_property("material_domain", unreal.MaterialDomain.MD_POST_PROCESS)
    m.set_editor_property("blendable_location", unreal.BlendableLocation.BL_SCENE_COLOR_AFTER_TONEMAPPING)
    g = matgraph.Graph(m)
    blank = unreal.load_asset("/Engine/EngineResources/Black")

    def field(name):
        return g.node(unreal.MaterialExpressionTextureObjectParameter, parameter_name=name, texture=blank,
                      sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)

    picture = g.node(unreal.MaterialExpressionSceneTexture, scene_texture_id=unreal.SceneTextureId.PPI_POST_PROCESS_INPUT0)
    line = g.hlsl(LINE, {
        "P": (g.node(unreal.MaterialExpressionWorldPosition), ""),
        "Eye": (g.node(unreal.MaterialExpressionCameraPositionWS), ""),
        "Depth": (g.node(unreal.MaterialExpressionSceneDepth), ""),
        "Scene": (picture, "Color"),
        "Field": (field("Field"), ""),
        "Heights": (field("Heights"), ""),
        "Marks": (field("Marks"), ""),
        "MarkStrength": (g.scalar("MarkStrength", 0.0), ""),
        "Centre": (g.vector("Centre", (0, 0, 0)), ""),
        "Width": (g.scalar("Width", 1000.0), ""),
        "Colour": (g.vector("Colour", (0.80, 0.80, 0.76)), ""),
        "Strength": (g.scalar("Strength", 0.9), ""),
    }, {"return": 3})
    g.out(line, MP.MP_EMISSIVE_COLOR)
    matgraph.finish(m)


def dsl(method, *args):
    result = unreal.get_default_object(unreal.BlueprintDslToolset).call_method(method, args)
    return result


def clean_hud():
    text = dsl("Read", HUD, "", False).get_editor_property("dsl")
    if "DrawSelectionPip` \"selected\"" not in text:
        print("HUD already clean")
        return
    start = text.index("    (:`then_1`")
    end = text.index("(event `/Game/Variant_Strategy/Blueprints/BPI_Strategy.Drag Select Update`")
    text = text[:start].rstrip() + "))\n\n" + text[end:]
    start = text.index("(event `self.ReceiveBeginPlay`")
    text = text[:start] + "(event `self.ReceiveBeginPlay`)\n\n" + text[text.index("(event `self.ReceiveDrawHUD`"):]
    print("HUD write:", dsl("Write", HUD, text, "").export_text()[:600])
    left = dsl("Read", HUD, "", False).get_editor_property("dsl")
    if "\"selected\"" in left or "CreateWidget" in left or "DrawRect" not in left:
        raise RuntimeError("the HUD still draws text, or lost its drag box")
    unreal.EditorAssetLibrary.save_asset(HUD, only_if_is_dirty=False)


rings()
clean_hud()
print("selection clean")
