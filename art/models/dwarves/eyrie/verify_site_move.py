"""Is the shader code of site_move.py the movement of going_up.py and upgrades.py? The check of the Tower, with the files of this folder.

    python3 verify_site_move.py <eyrie-going-up.npz or eyrie-level-N-upgrade.npz>"""
import functools
import re
import runpy
import sys
from pathlib import Path

import going_up  # this folder's, taken by the check instead of the Tower's
import site_move
import work

level = int((re.search(r"level-(\d)", Path(sys.argv[1]).name) or [0, 1])[1])
site_move.code = functools.partial(site_move.code, level)
going_up.Works = lambda: work.r.Works(site_move.crane(level))
runpy.run_path(str(Path(__file__).resolve().parent.parent / "tower-dwarf/verify_site_move.py"))
