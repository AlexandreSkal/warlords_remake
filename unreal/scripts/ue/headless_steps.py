"""Run editor scripts one after another in a window-less editor, with frames
in between (landscape layers and collision update on ticks), then quit.
Started by scripts/headless.sh; steps come from UE_STEPS, one per line."""
import os
import sys
import traceback

import unreal

steps = [s.split() for s in os.environ["UE_STEPS"].splitlines() if s.strip()]
state = {"wait": 60, "failed": False}


def tick(_):
    if state["wait"] > 0:
        state["wait"] -= 1
        return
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
        exec(compile(open(argv[0]).read(), argv[0], "exec"), {"__name__": "__main__"})
    except BaseException:
        state["failed"] = True
        print("HEADLESS", traceback.format_exc())
    state["wait"] = 90


handle = unreal.register_slate_post_tick_callback(tick)
