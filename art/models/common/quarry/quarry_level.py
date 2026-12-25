"""The code of character.py as level 3 changes it (T409), for scripts that need its hill, meadow or camera."""


def level_source(concept):
    """`concept`: the folder of the concept. build_level.py, stopped before it draws."""
    path = concept / "build_level.py"
    names = {"__name__": "level", "__file__": str(path)}
    head, tail = path.read_text().split("exec(compile(SOURCE")
    exec(compile(head, str(path), "exec"), names)
    return names["SOURCE"]
