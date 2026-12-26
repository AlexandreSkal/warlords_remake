"""Is the shader code of site_move.py the movement of going_up.py and upgrades.py? The check of the Tower, with the files of this folder.

    python3 verify_site_move.py <citadel-going-up.npz or citadel-level-N-upgrade.npz>"""
import functools
import re
import runpy
import sys
from pathlib import Path

import going_up  # this folder's, taken by the check instead of the Tower's
import raising
import site_move

level = int((re.search(r"level-(\d)", Path(sys.argv[1]).name) or [0, 1])[1])
site_move.code = functools.partial(site_move.code, level)
going_up.Works = lambda: raising.Works(site_move.crane(level))
runpy.run_path(str(Path(__file__).resolve().parent.parent / "tower-dwarf/verify_site_move.py"))
