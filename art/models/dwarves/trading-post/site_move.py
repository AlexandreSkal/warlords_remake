"""The movement of going_up.py as shader code for Unreal (T497): export_trading_post.py writes it into building.json and
import_building.py puts it into the material of the building site. Checked by verify_site_move.py.

As ../workshop/site_move.py: hoist, cart, door and slabs go in hops, each a copy with a straight path, so only the crane has a
movement of its own: that of the clay Citadel (../citadel-wbc2/site_move.py), with the numbers of this crane."""
import importlib.util
import sys
from pathlib import Path

import going_up as up

sys.modules.setdefault("raising", up.r)  # the copy whose crane this building has set in place
spec = importlib.util.spec_from_file_location("citadel_site_move", Path(__file__).resolve().parent.parent / "citadel-wbc2/site_move.py")
citadel = importlib.util.module_from_spec(spec)
spec.loader.exec_module(citadel)


def code():
    return citadel.code(C=up.CRANE)


if __name__ == "__main__":
    print(code())
