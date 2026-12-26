"""The code of character.py as level 2 or 3 changes it (T409, T448), for scripts that need its hill, meadow or camera."""
import importlib
import sys


def level_source(concept, level=3):
    """`concept`: the folder of the concept. build_level.py, stopped before it draws."""
    path = concept / "build_level.py"
    names = {"__name__": "level", "__file__": str(path)}
    head, tail = path.read_text().split("exec(compile(SOURCE")
    argv, sys.argv = sys.argv, [str(path), "--level", str(level)]  # it reads its level there
    try:
        exec(compile(head, str(path), "exec"), names)
    finally:
        sys.argv = argv
    return names["SOURCE"]


def return_of(args):
    """Which quarry comes back, by `level-2` or `level-3` among the arguments: level, name of its files, its Return (T455)."""
    level = next((n for n in (2, 3) if f"level-{n}" in args), 1)
    module = {1: "coming_back", 2: "coming_back_level_2", 3: "coming_back_level"}[level]
    return level, f"quarry-level-{level}" if level > 1 else "quarry", importlib.import_module(module).Return
