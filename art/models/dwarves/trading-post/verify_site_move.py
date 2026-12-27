"""Is the shader code of site_move.py the movement of going_up.py? The check of the Tower, with the two files of this folder.

    python3 verify_site_move.py <trading-post-going-up.npz>"""
import runpy
from pathlib import Path

import going_up  # noqa: F401  this folder's, taken by the check instead of the Tower's
import site_move  # noqa: F401

runpy.run_path(str(Path(__file__).resolve().parent.parent / "tower-dwarf/verify_site_move.py"))
