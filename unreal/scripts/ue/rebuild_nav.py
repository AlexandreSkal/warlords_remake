#!/usr/bin/env python3
"""Rebuild the open level's nav mesh, wait for it and save (T126 spike).

The nav mesh does not follow an imported landscape by itself, and a
RebuildNavigation issued from the script that creates the landscape only
covers a 20 m patch. Issued from a later call it covers the whole map.

Runs outside the editor, against the open editor's MCP server:
  python3 scripts/ue/rebuild_nav.py
"""
import os
import subprocess
import sys
import tempfile
import time

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
START = '''
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
unreal.SystemLibrary.execute_console_command(w, "RebuildNavigation")
print("started")
'''
STATUS = '''
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
nav = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.RecastNavMesh)
extent = nav[0].get_actor_bounds(False)[1] if nav else None
if unreal.NavigationSystemV1.is_navigation_being_built(w) or extent is None:
    print("building")
else:
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    print(f"done extent {extent.x:.0f} x {extent.y:.0f}")
'''


def run(code):
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(code)
    try:
        return subprocess.run([os.path.join(SCRIPTS, "run_py.sh"), f.name], check=True,
                              capture_output=True, text=True).stdout.strip()
    finally:
        os.unlink(f.name)


def main():
    print(run(START))
    for _ in range(60):
        time.sleep(5)
        out = run(STATUS)
        if out.startswith("done"):
            print(out)
            return
    sys.exit("nav mesh still building after 5 minutes")


if __name__ == "__main__":
    main()
