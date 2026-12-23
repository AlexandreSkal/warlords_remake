#!/usr/bin/env python3
"""Play the open level and take one 1920x1080 picture per camera view (T143).

    python3 scripts/capture_camera.py <out-dir> [zoom-width-cm]

Checks the live camera too: pitch, projection, and that turning keeps the
same point of ground in the middle of the picture.
"""
import json
import math
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[1])
WIDTH = float(sys.argv[2]) if len(sys.argv) > 2 else 4000.0
# file, preset index, turns of 45 degrees, zoom
VIEWS = [("low", 0, 0, 1), ("default", 1, 0, 1), ("default-turned", 1, 1, 1),
         ("default-near", 1, 0, 0.5), ("default-far", 1, 0, 1.75)]
HEAD = '''
import json, unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0) if w else None
pawn = pc.get_controlled_pawn() if pc else None
rig = pawn.get_component_by_class(unreal.RTSCameraComponent) if pawn else None
cam = pawn.get_component_by_class(unreal.CameraComponent) if pawn else None
'''


def run(code):
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(HEAD + code)
    try:
        for _ in range(20):
            done = subprocess.run([os.path.join(HERE, "run_py.sh"), f.name], capture_output=True, text=True)
            # A busy editor refuses the call before running any of it.
            if "This call made no changes" not in done.stdout + done.stderr:
                break
            time.sleep(1)
        done.check_returncode()
        return done.stdout.strip()
    finally:
        os.unlink(f.name)


def wait_for(code, seconds):
    end = time.time() + seconds
    while time.time() < end:
        if run(code).endswith("True"):
            return
        time.sleep(1)
    raise SystemExit("timed out: " + code)


os.makedirs(OUT, exist_ok=True)
failed = 0
run("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
try:
    wait_for("print(rig is not None)", 40)
    time.sleep(4)  # textures and virtual shadows settle
    focus = None
    for name, preset, turns, zoom in VIEWS:
        run(f"cam.set_ortho_width({WIDTH * zoom}); rig.reset_turn(); rig.set_preset({preset})\n" + "rig.turn(1)\n" * turns)
        time.sleep(2.5)
        shot = os.path.join(OUT, name + ".png")
        if os.path.exists(shot):
            os.unlink(shot)
        run(f"unreal.SystemLibrary.execute_console_command(w, 'HighResShot 1920x1080 filename=\"{shot}\"', pc)")
        reply = run('''
r, l = cam.get_world_rotation(), cam.get_world_location()
f = cam.get_forward_vector()
print(json.dumps({"pitch": r.pitch, "yaw": r.yaw, "fov": cam.field_of_view, "z": l.z,
  "ortho": cam.projection_mode == unreal.CameraProjectionMode.ORTHOGRAPHIC,
  "x": l.x, "y": l.y, "fx": f.x, "fy": f.y, "fz": f.z, }))''')
        if not reply.startswith("{"):
            raise SystemExit(reply)
        state = json.loads(reply)
        for _ in range(20):
            if os.path.exists(shot):
                break
            time.sleep(0.5)
        # the ground point in the middle of the picture, at the height of the start area
        t = (210 - state["z"]) / state["fz"]
        middle = (state["x"] + state["fx"] * t, state["y"] + state["fy"] * t)
        focus = focus or middle
        moved = math.dist(focus, middle)
        ok = os.path.exists(shot) and not state["ortho"] and moved < 60
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name}: pitch {state['pitch']:.1f} yaw {state['yaw']:.1f} "
              f"fov {state['fov']:.1f} ortho {state['ortho']}, centre moved {moved:.0f} cm")
finally:
    run("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")
sys.exit(1 if failed else 0)
