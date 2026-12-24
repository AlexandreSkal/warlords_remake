"""Run editor scripts one after another in a window-less editor, with frames
in between (landscape layers and collision update on ticks), then quit.
A step that has to wait for the editor leaves a generator called `later`; it
goes on one tick at a time until the generator ends.
Started by scripts/headless.sh; steps come from UE_STEPS, one per line."""
import os
import sys
import time
import traceback

import unreal

steps = [s.split() for s in os.environ["UE_STEPS"].splitlines() if s.strip()]
state = {"wait": 60, "failed": False, "nav_since": 0, "later": None}


def failed():
    state["failed"] = True
    print("HEADLESS", traceback.format_exc())


def tick(_):
    if state["later"]:
        try:
            next(state["later"])
            return
        except StopIteration:
            pass
        except BaseException:
            failed()
        state["later"] = None
    if state["wait"] > 0:
        state["wait"] -= 1
        return
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    # A level that has just loaded locks its navigation for about 2 s; a build
    # asked for in that time is dropped. Give up after 3 minutes.
    if world and unreal.NavigationSystemV1.is_navigation_being_built_or_locked(world):
        state["nav_since"] = state["nav_since"] or time.time()
        if time.time() - state["nav_since"] < 180:
            return
        print("HEADLESS navigation still busy after 3 minutes, going on")
    state["nav_since"] = 0
    if not steps or state["failed"]:
        unreal.unregister_slate_post_tick_callback(handle)
        print("HEADLESS", "FAILED" if state["failed"] else "DONE")
        unreal.SystemLibrary.quit_editor()
        return
    argv = steps.pop(0)
    print("HEADLESS step", " ".join(argv))
    sys.argv = argv
    state["wait"] = 1  # a modal tick inside a step must not start the next one
    try:
        scope = {"__name__": "__main__"}
        exec(compile(open(argv[0]).read(), argv[0], "exec"), scope)
        state["later"] = scope.get("later")
    except BaseException:
        failed()
    state["wait"] = 90


handle = unreal.register_slate_post_tick_callback(tick)
