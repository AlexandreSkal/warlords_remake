"""Let looks change the colours of units already imported (T200). The ground
takes them from terrain_look_materials.py, which must run after this.

  scripts/headless.sh scripts/ue/look_materials.py scripts/ue/terrain_look_materials.py"""
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
import light_unit_material  # noqa: E402

light_unit_material.collection()
base = "/Game/Warlords/DwarfRunner/T_DwarfRunner_"
light_unit_material.build({k: unreal.EditorAssetLibrary.load_asset(base + k) for k in ("color", "normal", "orm")})
print("look materials ready")
