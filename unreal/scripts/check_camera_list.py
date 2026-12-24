#!/usr/bin/env python3
"""Pick a camera from the on-screen list in Play, with real clicks (T143).

The level window must be in front: a separate Content Browser window covers
it and the clicks are refused. Also checks that a key still works after a click: the list must not keep
the keyboard. Writes a picture of the window to argv[1] if given.
"""
import base64
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SHOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else None
sys.argv = [sys.argv[0], "/tmp/unused"]
space = {"__file__": os.path.join(HERE, "capture_camera.py")}
exec(open(space["__file__"]).read().split("os.makedirs(OUT")[0], space)
run, wait_for = space["run"], space["wait_for"]


def call(toolset, tool, **args):
    out = subprocess.run([sys.executable, os.path.join(HERE, "mcp_call.py"), "call_tool", json.dumps({
        "toolset_name": f"{toolset}.{toolset}", "tool_name": tool, "arguments": args})],
        check=True, capture_output=True, text=True).stdout
    result = json.loads(out)["result"]
    if result.get("isError"):
        raise SystemExit(result["content"][0]["text"])
    return result["content"]


def slate(tool, **args):
    return call("SlateInspectorToolset", tool, **args)


def snapshot():
    return json.loads(slate("Snapshot", ref="", maxDepth=120)[0]["text"])["returnValue"].splitlines()


def ref_of(line):
    return re.search(r"ref=([\w-]+)", line).group(1)


def click(ref):
    if not json.loads(slate("Click", ref=ref)[0]["text"])["returnValue"]:
        raise SystemExit("click refused: " + slate("LastRefusal")[0]["text"])


def preset():
    time.sleep(1)
    return int(run("print(rig.get_preset())"))


bad = 0
run("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
try:
    wait_for("print(rig is not None)", 40)
    slate("Observe", ref="", maxDepth=120)
    time.sleep(2)
    lines = snapshot()
    at = next((i for i, l in enumerate(lines) if "Camera 38" in l), None)
    if at is None:
        raise SystemExit("the list is not on screen")
    # the nearest combobox above its label
    combo = next(l for l in reversed(lines[:at + 1]) if re.search("combo", l, re.I))
    ref = ref_of(combo)
    for text, want in (("Camera 32\u00b0", 0), ("Camera 38\u00b0", 1), ("Camera 32\u00b0", 0)):
        click(ref)
        time.sleep(0.5)
        slate("Observe", ref="", maxDepth=120)  # the open list is a window of its own
        time.sleep(1)
        option = [l for l in snapshot() if f'"{text}"' in l][-1]  # the open list comes after the button
        click(ref_of(option))
        got = preset()
        bad += got != want
        print("ok  " if got == want else "FAIL", "picked", text, "-> preset", got)
    call("InputToolset", "ApplyInput", request={"entries": [{"key": {"keyName": "Two"}, "value": {"x": 1, "y": 0, "z": 0}}],
                                                "durationSeconds": 0.1})
    got = preset()
    bad += got != 1
    print("ok  " if got == 1 else "FAIL", "key 2 after a click -> preset", got)
    if SHOT:
        for part in slate("Screenshot", ref=""):
            if part["type"] == "image":
                open(SHOT, "wb").write(base64.b64decode(part["data"]))
finally:
    run("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")
sys.exit(1 if bad else 0)
