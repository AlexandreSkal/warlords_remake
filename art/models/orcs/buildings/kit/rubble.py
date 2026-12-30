"""What is left of a destroyed Orc building whose design draws it itself (`ruin()` in ../<building>.py), where cutting up the house gives splinters (T687).

    blender -b --factory-startup --python-exit-code 1 -P rubble.py -- <building> <out dir> [<WarlordsSpike/SourceArt>]

Writes <out dir>/<building>-ruin-light.npz for `run.py show`, and SM_<Name>Rubble.fbx in SourceArt/<Name>, in place of `make_rubble.py`."""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run  # noqa: E402,F401
import kit  # noqa: E402
import textures  # noqa: E402
import work  # noqa: E402
import numpy as np  # noqa: E402

MOST = 7000                                       # triangles, as make_rubble.py
which, out, *art = sys.argv[sys.argv.index("--") + 1:]
spec = importlib.util.spec_from_file_location(which, HERE.parent / f"{which.replace('-', '_')}.py")
design = importlib.util.module_from_spec(spec)
spec.loader.exec_module(design)
b = design.ruin()
faces, team = [], []
for p in b.pieces:
    mine = [g for h in p.faces for g in kit.on_picture(h, p.mat)]
    faces += mine
    team += [p.mat in textures.TEAM] * len(mine)
tree = work.tree_of(faces)
keep = work.seen(faces, tree)
faces, team = [f for f, k in zip(faces, keep) if k], [t for t, k in zip(team, keep) if k]
t, mark = work.triangles(faces, work.shade(faces, tree), team)
Path(out).mkdir(parents=True, exist_ok=True)
np.savez_compressed(Path(out) / f"{which}-ruin-light.npz", t=t.astype(np.float32), mark=mark.astype(np.float32))
print("RUBBLE", b.name, len(t), "triangles, from", t[..., :3].reshape(-1, 3).min(0).round(1), "to", t[..., :3].reshape(-1, 3).max(0).round(1), "" if len(t) <= MOST else "TOO MANY")
if art:
    import bpy
    sys.path.insert(0, str(HERE.parents[4] / "unreal/scripts/blender"))
    import building_fbx as fbx
    fbx.fresh()
    mesh = f"SM_{b.name}Rubble"
    fbx.write(str(Path(art[0]) / b.name), mesh, [fbx.to_object(mesh, t.astype(float), 1, [bpy.data.materials.new(textures.PICTURES)], extra=(mark.astype(float),))])
