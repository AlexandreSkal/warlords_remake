# Dwarf College, high detail, light model and stages (T487)

Building steps 5 and 6. Metres, front -Y, up +Z, ground 0. Heavy files are in the Hub (`model/*`), not in git.
Made as the Brewery (`../brewery/`), whose openings and walls under work are used here with the Armory's timber, ropes and heaps.

| File | What it does |
|---|---|
| `pieces.py` | Runs the solid of the approved views (`art/concepts/dwarves/college/stages/stages.py`) once and makes a light twin of every shape, in the three stages |
| `make_light.py`, `run_light.sh` | The finished building and the two stages, one picture set (4096 px) |
| `make_high.py`, `run_high.sh` | The same solid with its materials baked: `college-high.glb` |
| `verify.py` | Checks of the light models, plain Python |
| `look.py`, `run_look.sh`, `compose.py` | Pictures with the light and angles of the approved ones, and the sheets of the Hub |

```
blender -b --factory-startup --python-exit-code 1 -P make_light.py -- <light> shape     only counts triangles
./run_light.sh <light> [pixels] [pictures at a time]     2048 px for a try
./run_high.sh <high> [pixels] [parts at a time]
python3 verify.py <light>
./run_look.sh <light> <high> <pictures> ~/Projects/warlords-media && python3 compose.py <pictures> <out>
```

| Model | Triangles (limit 15,000) |
|---|---|
| Finished, with the rails | 8,938 |
| Stage 1, foundation, with crane and stock | 4,725 |
| Stage 2, half built, with scaffolding, crane and stock | 10,936 |
| High detail, source only, without the rails | 626,455 |

- The high detail model is the solid the approved sides were rendered from, not Tripo's: its file server still refuses
  downloads from this machine (403, tried again on 2026-12-26 with an old export), as for the other clay buildings, so
  nothing new was generated there and no credit was spent.
- The wall has two sheets on the picture that meet behind the collar (`SPLIT`). Walls under work take their corners from the
  finished one, with an inside, a rough top and real openings, and show the same place of the picture (`verify.py` measures both).
- Objects: `wall` (the building), `props` (the rails at the door, loose, only in the finished one), `works` (scaffolding,
  shutters, centring), `crane`, `stock`.
- Two materials, one picture set: `college`, and `team` for the nine stones of the door arch. They are blue on the
  picture, as approved; the game has to dye them for other sides. The foundation has no `team`.
- `bend()` in `pieces.py`: character.py bends the stones of the arch and the slabs after making them; their twins follow the points near them.
- `lift`: the inside of the wall is baked from 8 cm over it, or its relief leaves black spots.
- `CLAYS` darkens the materials whose baked picture comes out lighter than the approved sides; the high detail model takes them too.
- `run_light.sh` keeps the places on the picture in `uv.npy`: packing differs from run to run, and the three pictures are baked by separate runs.
- Known, only up close: the layers of the clay are flatter at the outline than in the approved sides, and the door is up to 18 % darker.
