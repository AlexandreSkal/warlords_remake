"""Is the shader code of site_move.py the movement of going_up.py? The check of the Tower, with the two files of this folder.

    python3 verify_site_move.py <citadel-going-up.npz>"""
import runpy
from pathlib import Path

import going_up  # this folder's, taken by the check instead of the Tower's
import raising
import site_move  # noqa: F401

going_up.Works = lambda: raising.Works(going_up.crane())
runpy.run_path(str(Path(__file__).resolve().parent.parent / "tower-dwarf/verify_site_move.py"))
