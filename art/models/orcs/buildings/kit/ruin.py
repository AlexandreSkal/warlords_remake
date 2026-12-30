"""What is left of a destroyed building, from the pieces of its own design (T685): `ruin(level)` in `../<building>.py`. For one whose light model
is open below, of which `unreal/scripts/blender/make_rubble.py` only makes loose shards.

    run.py -- ruin <building> <level> <out> [<SourceArt>]       <out>/<building>-ruin-light.npz for `show`, SM_<Name>Rubble.fbx in SourceArt/<Name>"""
import sys
from pathlib import Path

import numpy as np

import designs
import kit
import textures
import work

MOST = 7000                                               # triangles, as make_rubble.py


def main():
    which, level, out, *art = sys.argv[sys.argv.index("--") + 1:]
    b = designs.make(which, int(level), "ruin")
    faces, team = [], []
    for p in b.pieces:
        mine = [g for h in p.faces for g in kit.on_picture(h, p.mat)]
        faces += mine
        team += [p.mat in textures.TEAM] * len(mine)
    tree = work.tree_of(faces)
    keep = work.seen(faces, tree)
    faces, team = [f for f, k in zip(faces, keep) if k], [t for t, k in zip(team, keep) if k]
    t, mark = work.triangles(faces, work.shade(faces, tree), team)
    name = f"{which}-ruin" + (f"-{level}" if int(level) > 1 else "")
    np.savez_compressed(Path(out) / f"{name}-light.npz", t=t.astype(np.float32), mark=mark.astype(np.float32))
    print("RUIN", name, len(t), "triangles", "" if len(t) <= MOST else "TOO MANY")
    if art:
        import bpy
        sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "unreal/scripts/blender"))
        import building_fbx as fbx
        full = b.name + (level if int(level) > 1 else "")
        fbx.fresh()
        mesh = fbx.to_object(f"SM_{full}Rubble", t.astype(float), 1, [bpy.data.materials.new(textures.PICTURES)], extra=(mark.astype(float),))
        fbx.write(str(Path(art[0]) / full), f"SM_{full}Rubble", [mesh])
