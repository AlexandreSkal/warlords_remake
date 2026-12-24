#!/usr/bin/env python3
"""Generate the ground of L_Arena, the field of the test battles (T277): level
open grass, 80 m around the middle, with a wood at the rim. Same files as
make_match_map.py. Usage: make_arena_map.py <out_dir> [--seed 3]
"""
import argparse
import json
import os

import numpy as np
from PIL import Image

import make_terrain_look as look
from make_dark_plains import fbm, smoothstep

OPEN = 80  # metres


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out_dir")
    ap.add_argument("--seed", type=int, default=3)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    look.WATER = -100.0
    look.OPEN_GROUND = [((0, 0), OPEN)]
    rng = np.random.default_rng(a.seed)
    c = np.linspace(-look.HALF, look.HALF, look.N)
    R, U = look.screen(*np.meshgrid(c, c))
    shape = R.shape
    big, mid = (fbm(rng, shape, k, 4) for k in (9, 34))
    far = np.hypot(R, U)
    wood = np.clip(1 + (far - 98) / 9 + 1.2 * big + 0.5 * mid, 0, 3) * smoothstep(OPEN, OPEN + 6, far)
    h = 0.5 * smoothstep(0.8, 3, wood) * (1 + big)
    # Trodden patches, so that distances can be seen on the grass.
    w = {k: np.zeros(shape) for k in look.LAYERS}
    w["Forest"] = smoothstep(0.55, 1.0, wood)
    w["Dead"] = 0.7 * smoothstep(0.25, 0.7, mid + 0.4 * big) * (1 - w["Forest"])
    w8 = {k: np.round(w[k] * 255).astype(int) for k in look.LAYERS[1:]}
    w8["Grass"] = 255 - sum(w8.values())
    w["Grass"] = w8["Grass"] / 255
    Image.fromarray(np.clip(np.round(32768 + h * 100 / look.Z_STEP_CM), 0, 65535).astype(np.uint16)).save(os.path.join(a.out_dir, "heightmap.png"))
    for name, v in w8.items():
        Image.fromarray(np.clip(v, 0, 255).astype(np.uint8), "L").save(os.path.join(a.out_dir, f"weight_{name}.png"))
    inst, blocked = look.scatter(np.random.default_rng(a.seed + 1), R, U, h, w, wood, big)
    # Nothing but grass where they fight.
    for name, items in inst.items():
        inst[name] = [t for t in items if np.hypot(t[0], t[1]) > (OPEN - 4) * 100]
    json.dump({"step_cm": look.STEP * 100, "layers": look.LAYERS, "vertices": look.N, "instances": inst, "blocked": blocked,
               "starts": [], "mines": []}, open(os.path.join(a.out_dir, "scatter.json"), "w"))
    print(f"height {h.min():.1f}..{h.max():.1f} m, {len(blocked)} trunks")


if __name__ == "__main__":
    main()
