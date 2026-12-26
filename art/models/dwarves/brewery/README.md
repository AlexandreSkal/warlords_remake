# Dwarf Brewery, high detail, light model and stages (T478)

Building steps 5 and 6. Metres, front -Y, up +Z, ground 0. Heavy files are in the Hub (`model/*`), not in git.
Made as the Workshop (`../workshop/`) and the Armory (`../armory/`), whose timber, ropes and heaps are used here.

| File | What it does |
|---|---|
| `pieces.py` | Runs the solid of the approved views (`art/concepts/dwarves/brewery/stages/stages.py`) once and makes a light twin of every shape, in the three stages |
| `make_light.py`, `run_light.sh` | The finished building and the two stages, one picture set (4096 px) |
| `make_high.py`, `run_high.sh` | The same solid with its materials baked: `brewery-high.glb` |
| `verify.py` | Checks of the light models, plain Python |
| `look.py`, `run_look.sh`, `compose.py` | Pictures with the light and angles of the approved ones, and the sheets of the Hub |

```
blender -b --factory-startup --python-exit-code 1 -P make_light.py -- <light> shape     only counts triangles
./run_light.sh <light> [pixels]        1024 px for a try
./run_high.sh <high> [pixels] [parts at a time]
python3 verify.py <light>
./run_look.sh <light> <high> <pictures> ~/Projects/warlords-media && python3 compose.py <pictures> <out>
```

| Model | Triangles (limit 15,000) |
|---|---|
| Finished, with barrels and rail (1,026) | 10,273 |
| Stage 1, foundation, with crane and stock | 7,022 |
| Stage 2, half built, with scaffolding, crane and stock | 11,485 |
| High detail, source only, without barrels and rail | 555,862 |

- The high detail model is the solid the approved sides were rendered from, not Tripo's: its file server still refuses
  downloads from this machine (403, tried again on 2026-12-26 with an old export), as for the other clay buildings, so
  nothing new was generated there and no credit was spent.
- Walls under work are the finished ones cut at the height of the stage, with an inside, a top and open windows and door:
  they lie on the same surface and show the same place of the picture (`verify.py` measures both).
- Shingles: each is one face of six corners; the shingles of a roof share 48 pictures (`TILES`). A dark lining lies under them.
- Objects of a stage: `wall` (the building), `props` (barrels, rail), `works` (scaffolding, shutters), `crane`, `stock`; the
  finished one has `wall` and `props`, loose, which can be left out.
- Two materials, one picture set: `brewery`, and `team` for the stones of the door arch. They are blue on the picture, as
  approved; the game has to dye them for other sides. The foundation has no `team`.
- `CLAYS` in `pieces.py`: tint of materials whose relief is deeper than a picture can shade. The shingles are lightened only
  in the light model.
- Known, only up close: shingle ends have corners instead of being round, the edge of the tower roof looks ragged against a
  white ground, a dark tick in the rings of the door (also in the approved solid), stones on the ground of stage 1 a little lighter.
- `run_light.sh` needs about 9 GB at 4096 px: do not run it beside many other renders.
