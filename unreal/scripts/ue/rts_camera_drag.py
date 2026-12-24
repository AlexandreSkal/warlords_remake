#!/usr/bin/env python3
"""Make the Strategy sample's drag scroll follow the camera's turn (T143).

The sample rotates the mouse drag by a fixed -45 degrees, right only for
its own camera. URTSCameraComponent keeps the control rotation 45 degrees
behind the camera, so the drag uses that instead. Runs outside the editor,
against its MCP server; safe to run again.
"""
import json
import os
import subprocess
import sys

CALL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mcp_call.py")
CONTROLLER = "/Game/Variant_Strategy/Blueprints/BP_StrategyPlayerController"
OLD = "(struct :`Yaw` -45.0)"
NEW = "(`KismetMathLibrary.MakeRotator` 0.0 0.0 (- _control_yaw 45.0))"
BIND_AT = "  ;[0.15 0.15 0.15 0.502] Offset the controlled pawn, who owns the camera\n"
BIND = ("  (bind (_control_roll _control_pitch _control_yaw) "
        "(`KismetMathLibrary.BreakRotator` (`self.GetControlRotation`)))\n")


def dsl(tool, args):
    out = subprocess.run([sys.executable, CALL, "call_tool", json.dumps({
        "toolset_name": "BlueprintToolsets.BlueprintDslToolset", "tool_name": tool, "arguments": args})],
        check=True, capture_output=True, text=True).stdout
    result = json.loads(out)["result"]
    text = result["content"][0]["text"]
    if result.get("isError"):
        raise RuntimeError(text)
    return json.loads(text)["returnValue"]


read = dsl("Read", {"assetPath": CONTROLLER})
if OLD not in read["dsl"]:
    print("drag scroll: already follows the camera")
else:
    done = dsl("Edit", {"assetPath": CONTROLLER, "revision": read["revision"], "edits": [
        {"oldString": BIND_AT, "newString": BIND + BIND_AT, "bReplaceAll": False},
        {"oldString": OLD, "newString": NEW, "bReplaceAll": False}]})
    print("drag scroll: follows the camera", done.get("warnings") or "")
