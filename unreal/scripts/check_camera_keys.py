#!/usr/bin/env python3
"""Press the RTS camera's keys in Play and check what they do (T143).

Uses the editor's InputToolset, so the keys go through the player's real
input. Not covered: Alt + mouse and dragging with the right button, which
need a moving mouse.
"""
import json
import math
import subprocess
import sys
import time

import os

HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = [sys.argv[0], os.path.join("/tmp", "unused")]
STATE = '''
l = pawn.get_actor_location(); r = cam.get_world_rotation()
print(json.dumps({"yaw": r.yaw, "pitch": r.pitch, "preset": rig.get_preset(), "x": l.x, "y": l.y, "width": cam.ortho_width}))'''


def load_helpers():
    """run() and wait_for() from capture_camera.py, without its main part."""
    src = open(os.path.join(HERE, "capture_camera.py")).read().split("os.makedirs(OUT")[0]
    space = {"__file__": os.path.join(HERE, "capture_camera.py")}
    exec(compile(src, "capture_camera.py", "exec"), space)
    return space["run"], space["wait_for"]


run, wait_for = load_helpers()


def state():
    return json.loads(run(STATE))


def press(key, seconds=0.1):
    out = subprocess.run([sys.executable, os.path.join(HERE, "mcp_call.py"), "call_tool", json.dumps({
        "toolset_name": "InputToolset.InputToolset", "tool_name": "ApplyInput", "arguments": {"request": {
            "entries": [{"key": {"keyName": key}, "value": {"x": 1, "y": 0, "z": 0}}],
            "durationSeconds": seconds}}})], check=True, capture_output=True, text=True).stdout
    result = json.loads(out)["result"]
    if result.get("isError"):
        raise SystemExit(result["content"][0]["text"])
    time.sleep(1.2)
    return state()


def turned(a, b):
    return (b - a + 180) % 360 - 180


bad = 0


def check(what, ok, detail):
    global bad
    bad += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {what}: {detail}")


run("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
try:
    wait_for("print(rig is not None)", 40)
    time.sleep(2)
    s = state()
    check("start", s["preset"] == 1 and abs(turned(135, s["yaw"])) < 1, s)
    for key, step in (("RightBracket", 45), ("NumPadSix", 45), ("LeftBracket", -45), ("NumPadFour", -45), ("RightBracket", 45)):
        before, s = s, press(key)
        check(key, abs(turned(before["yaw"], s["yaw"]) - step) < 1, f"{before['yaw']:.0f} -> {s['yaw']:.0f}")
    # W must go up the screen, wherever the camera looks
    for turn in ("RightBracket", "BackSpace"):
        before, s = s, press("W", 0.5)
        way = math.degrees(math.atan2(s["y"] - before["y"], s["x"] - before["x"]))
        far = math.dist((s["x"], s["y"]), (before["x"], before["y"]))
        check("W", far > 50 and abs(turned(s["yaw"], way)) < 5, f"moved {far:.0f} cm towards {way:.0f}, camera {s['yaw']:.0f}")
        s = press(turn)
    check("Backspace", abs(turned(135, s["yaw"])) < 1, f"yaw {s['yaw']:.0f}")
    for key, preset, pitch in (("One", 0, -32), ("Three", 2, -46), ("Zero", 3, -50), ("Two", 1, -38)):
        s = press(key)
        check(key, s["preset"] == preset and abs(s["pitch"] - pitch) < 0.5, f"preset {s['preset']} pitch {s['pitch']:.0f}")
    before, s = s, press("Q", 0.3)
    check("Q zooms", s["width"] != before["width"], f"{before['width']:.0f} -> {s['width']:.0f}")
finally:
    run("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")
sys.exit(1 if bad else 0)
