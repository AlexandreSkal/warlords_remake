# Dwarf Workshop, high detail, light model and stages (T443)

Building steps 5 and 6. Metres, front -Y, up +Z, ground 0. Heavy files are in the Hub (`model/*`), not in git.
Made as the Foundry (`../foundry/`) and the Armory (`../armory/`), whose walls, timber, ropes and heaps are used here.

| File | What it does |
|---|---|
| `pieces.py` | Runs the solid of the approved views (`art/concepts/dwarves/workshop/stages/stages.py`) once and makes a light twin of every shape, in the three stages |
| `make_light.py`, `run_light.sh` | The finished building and the two stages, one picture set (4096 px) |
| `make_high.py`, `run_high.sh` | The same solid with its materials baked: `workshop-high.glb` |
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
| Finished, with the three racks (574) | 8,345 |
| Stage 1, foundation, with crane and stock | 10,901 |
| Stage 2, half built, with scaffolding, crane and stock | 14,191 |
| High detail, source only, without racks | 571,185 |

- The high detail model is the solid the approved sides were rendered from, not Tripo's: its file server still refuses
  downloads from this machine (403, tried again on 2026-12-26 with an old export), as for the other clay buildings, so
  nothing new was generated there and no credit was spent.
- Drum, rolls and chimneys under work are the finished ones cut: they lie on the same surface and show the same place of
  the picture (`verify.py` measures both). The wall has columns and rows of its own where door and window open.
- The chimneys go up in lengths: `ST.length` of `stages.py` gives the heights, the light ones are the finished pipe cut
  there, with a lip and an inside of their own. The lengths on the ground are the same pieces, moved.
- Shavings: all of them are on the picture of the floor; `CURLS` in `pieces.py` says how many also have a body.
- Objects of a stage: `wall` (the building), `works` (scaffolding, shutters), `crane`, `stock`; the finished one has `wall`
  and `racks`, loose props that can be left out.
- Two materials, one picture set: `workshop`, and `team` for the bands of the chimneys. They are blue on the picture, as
  approved; the game has to dye them for other sides. The foundation has no `team`.
- The crane is set in place mirrored: `corners()` in `pieces.py` winds its faces back.
- The shade of pieces on each other is the vertex colour (`Tone`), made for each stage.
- `CLAYS` in `pieces.py` darkens the materials whose relief is deeper than a picture can shade.
- Known, only up close: shavings on the picture look flatter than the approved ones, a thin dark seam inside the upper rim
  in stage 2, dark specks at the edges of a few frame stones.
- `run_light.sh` needs about 9 GB at 4096 px: do not run it beside many other renders.
