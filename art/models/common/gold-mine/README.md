# Gold Mine, high detail, light model and stages (T347)

Building steps 5 and 6. Metres, front -Y, up +Z, ground 0. Heavy files are in the Hub (`model/*`), not in git.

| File | What it does |
|---|---|
| `../light_solid.py` | Light twin of every shape of `art/concepts/common/solid.py`; for the other mines too |
| `make_mine.py` | The three light models and their picture set, from `art/concepts/common/gold-mine/build_mine.py` |
| `make_high.py` | The same solid with its materials baked: `gold-mine-high.glb` |
| `verify.py` | Checks of the light models, plain Python |
| `look.py`, `game.py` | Pictures from the angles of the approved views, and in the meadow of the concept |

```
blender -b --factory-startup -P make_mine.py -- <textures> <out> [shape|keep] [pixels]    (about 4 minutes; `shape` only counts, 1024 px for a try)
for p in tower gear heap yard; do blender -b --factory-startup -P make_high.py -- <textures> <high> $p; done
blender -b --factory-startup -P make_high.py -- <textures> <high> join
python3 verify.py <out>
```

Textures: the Poly Haven ones named in `solid.py` and `ground.py`.

| Model | Triangles (limit 15,000) |
|---|---|
| Finished | 12,451 |
| Stage 1, ruin | 11,170 |
| Stage 2, half restored | 10,904 |
| High detail, source only | 664,994 |

- The high detail model is the solid that the approved sides were rendered from, as with the Ballista (T311).
  Tripo made one from the four sides (HD v3.5, task 01a2ad17-9620-798f-aad6-d14cd660e8e6), but its site refused
  the download from this machine (403), so nobody has compared the two.
- `light_solid.watch(solid)` wraps the shape functions, so the building script makes both versions of each piece in
  the same group, and `drop` and `lay` of the stages move both. A piece keeps its place on the picture in every stage.
- Pieces are baked far apart, so faces hidden in the finished mine are clean when the ruin shows them. The shade of
  pieces on each other is the vertex colour (`Tone`), made for each stage.
- Two materials, one picture set of 4096 px: `mine`, and `team` for the owner (shoes of the frames, rim of the cart).
  `team` is light grey paint times a colour factor: blue in the finished model, grey in the stages. The game sets it.
- Loose stones and gold use five sample stones each. The falling earth under the trough is still geometry (group
  `flow`); in the game it can become particles.
- Join the detailed pieces before a bake (`one_mesh`): with 800 loose pieces one picture took 19 minutes, joined 1.
- For the animation: groups in `build_mine.py` are the pieces; `lay` gives where each one lies in stages 1 and 2.
