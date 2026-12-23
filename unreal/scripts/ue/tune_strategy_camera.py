#!/usr/bin/env python3
"""Fit the Strategy sample's camera to the 504 m Dark Plains map (T126 spike).

The sample clamps its orthographic zoom to 10-25 m of view width and pans
slowly, which suits its small level. This widens the zoom to 15-90 m
(default 30 m), zooms faster per wheel step and pans faster.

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
EDITS = [
    ("1000.0 2500.0", "1500.0 9000.0", True),
    ("(- (`self.Default Zoom`) 1000.0) (- 2500.0 1000.0)",
     "(- (`self.Default Zoom`) 1500.0) (- 9000.0 1500.0)", False),
    ("(* _result 100.0)", "(* _result 400.0)", False),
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
    elif isinstance(obj, unreal.FloatingPawnMovement):
        obj.set_editor_property("max_speed", 5000.0)
        obj.set_editor_property("acceleration", 20000.0)
        obj.set_editor_property("deceleration", 40000.0)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp)
print("pawn: ortho width 3000, pan speed 5000")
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


def main():
    read = mcp("Read", {"assetPath": CONTROLLER})
    edits = [{"oldString": a, "newString": b, "bReplaceAll": all_}
             for a, b, all_ in EDITS if a in read["dsl"]]
    if edits:  # the pawn defaults below are always re-applied
        res = mcp("Edit", {"assetPath": CONTROLLER, "revision": read["revision"], "edits": edits})
        print(f"controller: {len(edits)} edits applied", res.get("warnings") or "")
    else:
        print("controller: already tuned")
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(PAWN_DEFAULTS)
    subprocess.run([os.path.join(SCRIPTS, "run_py.sh"), f.name], check=True)
    os.unlink(f.name)


if __name__ == "__main__":
    main()
