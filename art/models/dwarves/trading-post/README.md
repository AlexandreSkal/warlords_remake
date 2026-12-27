# Dwarf Trading Post, high detail, light model and stages (T480)

Building steps 5 and 6. Metres, front -Y, up +Z, ground 0. Heavy files are in the Hub (`model/*`), not in git.
Made as the Workshop (`../workshop/`) and the Armory (`../armory/`), whose timber, ropes, heaps and skull are used here.

| File | What it does |
|---|---|
| `pieces.py` | Runs the solid of the approved views (`art/concepts/dwarves/trading-post/stages/stages.py`) once and makes a light twin of every shape, in the three stages |
| `make_light.py`, `run_light.sh` | The finished building and the two stages, one picture set (4096 px) |
| `make_high.py`, `run_high.sh` | The same solid with its materials baked: `trading-post-high.glb` |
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
| Finished, with the wares of the yard | 7,082 |
| Stage 1, foundation, with crane and stock | 6,331 |
| Stage 2, half built, with scaffolding, crane and stock | 10,164 |
| High detail, source only | 504,545 |

- The high detail model is the solid the approved sides were rendered from, not Tripo's: its file server still refuses
  downloads from this machine (403, tried again on 2026-12-26 with an old export), as for the other clay buildings, so
  nothing new was generated there and no credit was spent.
- Walls (`Surface`): every stage takes its corners from the light surface of the finished wall, so they line up, and shows
  the same place of the picture (`verify.py` measures both). In stage 2 the strip above `HIGH` has a picture of its own:
  the dark streaks under the eaves come with the eaves.
- Roofs are one smooth sheet: the round ends of the shingles are on the picture, darkened by `shade`. A step for each row
  drew straight lines there.
- Objects: `wall` (the building), `yard` (cart, awning, fence, jars, slabs: loose wares that can be left out), `works`
  (scaffolding, centring), `crane`, `stock`.
- Two materials, one picture set: `trading-post`, and `team` for the band of the ridge and the banner. They are blue on the
  picture, as approved; the game has to dye them for other sides. The foundation has no `team`.
- `run_light.sh` keeps the places on the picture in `uv.npy`: packing differs from run to run, and colour, roughness and
  relief are baked by separate runs.
- The shade of pieces on each other is the vertex colour (`Tone`), made for each stage.
- `CLAYS` in `pieces.py` darkens the materials whose baked picture comes out lighter than the approved sides; the high detail
  model takes those of the clays too.
- Known, only up close: the shingles have no thickness at the edge of the roof, and the layers of the clay are flatter than
  in the approved sides.
- `run_light.sh` and `run_high.sh` at 4096 px need about 8 GB each: look at `free -g` first when other renders run.
