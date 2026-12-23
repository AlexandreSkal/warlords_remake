#!/usr/bin/env python3
"""Fit the Strategy sample's camera to the 504 m Dark Plains map (T126 spike).

The sample clamps its orthographic zoom to 10-25 m of view width and pans
slowly, which suits its small level. This widens the zoom to 6-90 m
(default 30 m), makes each wheel step 15% of the current zoom and pans
faster.

Runs outside the editor, against the open editor's MCP server:
  python3 scripts/ue/tune_strategy_camera.py
Safe to run again: edits that are already applied are skipped.
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
CONTROLLER = "/Game/Variant_Strategy/Blueprints/BP_StrategyPlayerController"
DSL = "BlueprintToolsets.BlueprintDslToolset"
# (old, new, replace all). Each pair covers the sample's original text or
# an earlier version of this tuning; only the ones present are applied.
EDITS = [
    ("1000.0 2500.0", "600.0 9000.0", True),
    ("1500.0 9000.0", "600.0 9000.0", True),
    ("(- (`self.Default Zoom`) 1000.0) (- 2500.0 1000.0)",
     "(- (`self.Default Zoom`) 600.0) (- 9000.0 600.0)", False),
    ("(- (`self.Default Zoom`) 1500.0) (- 9000.0 1500.0)",
     "(- (`self.Default Zoom`) 600.0) (- 9000.0 600.0)", False),
    # wheel step proportional to the current zoom: fine up close, fast far out
    ("(* _result 100.0)", "(* _result (* 0.15 (`self.Camera Zoom`)))", False),
    ("(* _result 400.0)", "(* _result (* 0.15 (`self.Camera Zoom`)))", False),
]
PAWN = "/Game/Variant_Strategy/Blueprints/BP_StrategyPawn"
# Unreal picks LODs by camera distance even for an ortho camera, so the
# zoom also moves the camera back along its view (4x the view width; the
# camera looks down at pitch -50, yaw 135). The picture does not change,
# but skeletal mesh LODs then follow the zoom (see skeleton_lods.py).
CAM_DIR_X4 = (1.816, -1.816, 3.064)  # -forward * 4
PAWN_EDITS = [
    ("(`CameraComponent.SetOrthoWidth` (`self.Camera`) Value))",
     "(`CameraComponent.SetOrthoWidth` (`self.Camera`) Value)\n"
     "  (`SceneComponent.K2_SetRelativeLocation` (`self.Camera`) (`KismetMathLibrary.MakeVector` "
     f"(* Value {CAM_DIR_X4[0]}) (* Value {CAM_DIR_X4[1]}) (* Value {CAM_DIR_X4[2]})) false false))", False),
]
PAWN_DEFAULTS = '''
import unreal
bp = unreal.load_asset("/Game/Variant_Strategy/Blueprints/BP_StrategyPawn")
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    obj = lib.get_object(lib.get_data(h))
    if isinstance(obj, unreal.CameraComponent):
        obj.set_editor_property("ortho_width", 3000.0)
        obj.set_editor_property("relative_location", unreal.Vector(5448.0, -5448.0, 9192.0))  # 4 x 3000
    elif isinstance(obj, unreal.FloatingPawnMovement):
        obj.set_editor_property("max_speed", 5000.0)
        obj.set_editor_property("acceleration", 20000.0)
        obj.set_editor_property("deceleration", 40000.0)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp)
print("pawn: ortho width 3000 at 4x distance, pan speed 5000")
'''


def mcp(tool, args):
    out = subprocess.run([sys.executable, os.path.join(SCRIPTS, "mcp_call.py"), "call_tool",
                          json.dumps({"toolset_name": DSL, "tool_name": tool, "arguments": args})],
                         check=True, capture_output=True, text=True).stdout
    result = json.loads(out)["result"]
    text = result["content"][0]["text"]
    if result.get("isError"):
        raise RuntimeError(text)
    return json.loads(text)["returnValue"]


def apply_edits(asset, pairs, label):
    read = mcp("Read", {"assetPath": asset})
    edits = [{"oldString": a, "newString": b, "bReplaceAll": all_}
             for a, b, all_ in pairs if a in read["dsl"]]
    if not edits:
        print(f"{label}: already tuned")
        return
    try:
        res = mcp("Edit", {"assetPath": asset, "revision": read["revision"], "edits": edits})
        print(f"{label}: {len(edits)} edits applied", res.get("warnings") or "")
    except RuntimeError as e:
        # The reply can carry stale Blueprint runtime warnings from an
        # earlier Play session as an error; trust a fresh read instead.
        if any(a in mcp("Read", {"assetPath": asset})["dsl"] for a, _, _ in pairs):
            raise
        print(f"{label}: {len(edits)} edits applied (reply said: {str(e).splitlines()[0][:80]})")


def main():
    apply_edits(CONTROLLER, EDITS, "controller")
    apply_edits(PAWN, PAWN_EDITS, "pawn graph")
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(PAWN_DEFAULTS)
    subprocess.run([os.path.join(SCRIPTS, "run_py.sh"), f.name], check=True)
    os.unlink(f.name)


if __name__ == "__main__":
    main()
