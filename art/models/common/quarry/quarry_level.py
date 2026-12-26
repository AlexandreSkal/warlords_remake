"""The code of character.py as level 2 or 3 changes it (T409, T448), for scripts that need its hill, meadow or camera."""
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
