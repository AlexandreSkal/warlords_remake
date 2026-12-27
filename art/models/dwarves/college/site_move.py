"""The movement of going_up.py as shader code for Unreal (T503): export_college.py writes it into building.json and
import_building.py puts it into the material of the building site. Checked by verify_site_move.py.

Sleds, domes on the deck and clay go in hops of copies with straight paths, so only the crane has a movement of its own: a
list of places, as that of the Mortar (../mortar/site_move.py), and a mast that grows and shrinks (GROW)."""
import importlib.util
from pathlib import Path

import going_up as up

spec = importlib.util.spec_from_file_location("mortar_site_move", Path(__file__).resolve().parent.parent / "mortar/site_move.py")
mortar = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mortar)  # it takes the going_up of this folder
assert mortar.up is up
code = mortar.code

if __name__ == "__main__":
    print(code())
