#!/usr/bin/env python3
"""Give the Tripo Skeleton reduced LODs for the RTS camera (T126 spike).

The Tripo mesh is ~80k triangles in one LOD. This builds LODs by
reduction, so the full mesh is drawn only up close and the far zoom
draws ~2k triangles per unit.

Unreal picks LODs from camera distance even for an ortho camera, so
tune_strategy_camera.py moves the camera back with the zoom (4x the
view width). Measured in Play, the estimated screen size is then about
200 / view width in cm, so the switch points below are:
LOD0 up to ~11 m of view, LOD1 to ~22 m, LOD2 to ~45 m (default 30 m),
LOD3 beyond.

Runs outside the editor, against the open editor's MCP server:
  python3 scripts/ue/skeleton_lods.py
"""
import os
import subprocess
import tempfile
import time

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MESH = "/Game/Warlords/Skeleton2/Skeleton2_UE"
# (screen size, triangle fraction) per LOD
LODS = [(1.0, 1.0), (0.18, 0.25), (0.09, 0.08), (0.045, 0.025)]

PRELUDE = f'''
import builtins, unreal
sub = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
mesh = unreal.load_asset("{MESH}")
'''
GENERATE = PRELUDE + f'''
builtins._warlords_lod_job = sub.generate_lo_ds(mesh, {len(LODS)})
print("started")
'''
STATUS = PRELUDE + '''
job = builtins._warlords_lod_job
if not job.is_complete:
    print("building")
elif job.error:
    print("error", job.error)
else:
    print("done")
'''
CONFIGURE = PRELUDE + f'''
for i, (screen, tris) in enumerate({LODS!r}):
    p = sub.get_lod_properties(mesh, i)
    p["ScreenSize"] = f"(Default={{screen:.6f}})"
    if i:
        p["ReductionSettings"] = (f"(NumOfTrianglesPercentage={{tris:.6f}},"
                                  "NumOfVertPercentage=1.000000,MaxDeviationPercentage=0.000000)")
    sub.set_lod_properties(mesh, i, p)
print("configured")
'''
REPORT = PRELUDE + '''
unreal.EditorAssetLibrary.save_loaded_asset(mesh, only_if_is_dirty=False)
for l in sub.list_lo_ds(mesh):
    print(f"LOD{l.index}: screen {l.screen_size:.2f}, {l.num_triangles} triangles")
'''


def run(code):
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(code)
    try:
        return subprocess.run([os.path.join(SCRIPTS, "run_py.sh"), f.name], check=True,
                              capture_output=True, text=True).stdout.strip()
    finally:
        os.unlink(f.name)


def generate():
    out = run(GENERATE)
    if out != "started":
        raise SystemExit(out)
    for _ in range(120):
        time.sleep(3)
        out = run(STATUS)
        if out == "done":
            return
        if out != "building":
            raise SystemExit(out)
    raise SystemExit("LOD build still running after 6 minutes")


def main():
    generate()            # create the LODs with default settings
    print(run(CONFIGURE))
    generate()            # build them again with our reduction settings
    print(run(REPORT))


if __name__ == "__main__":
    main()
