"""Is the shader code of a building the movement of work.py? The check of the Dwarven Tower, for every file named.

    python3 verify_move.py <going-up.npz or upgrade.npz> …"""
import json
import runpy
import sys
import types
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import work

CHECK = Path(__file__).resolve().parents[2] / "dwarves/tower-dwarf/verify_site_move.py"
for file in sys.argv[1:]:
    info = json.loads(Path(file.replace("-going-up.npz", ".json").replace("-upgrade.npz", ".json")).read_text())
    crane = work.saved_crane(info)

    class Works:
        def prepare(self):
            self.d = {k: getattr(self, k) for k in np.load(file).files}
            self.owner = np.repeat(np.arange(len(self.size)), self.size)

        def at(self, p):
            return work.position(self.d, crane, p)[0]

        def there(self, p):
            return (self.start <= p) & (p < self.end)

    sys.modules["going_up"] = types.SimpleNamespace(Works=Works)
    sys.modules["site_move"] = types.SimpleNamespace(code=lambda: "\n" + "\n".join(info["move"]))
    sys.argv = ["", file]
    print(Path(file).stem, end=": ", flush=True)
    runpy.run_path(str(CHECK))
