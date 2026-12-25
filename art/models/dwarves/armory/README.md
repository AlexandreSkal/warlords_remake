# Dwarf Armory, high detail, light model and stages (T387)

Building steps 5 and 6. Metres, front -Y, up +Z, ground 0. Heavy files are in the Hub (`model/*`), not in git.
Made as the Tower (`../tower-dwarf/`), whose `baking.py` and twins of timber, ropes and heaps are used here.

| File | What it does |
|---|---|
| `pieces.py` | Runs the solid of the approved views (`art/concepts/dwarves/armory/stages/stages.py`) once and makes a light twin of every shape, in the three stages |
| `make_light.py`, `run_light.sh` | The finished building and the two stages, one picture set (4096 px) |
| `make_high.py`, `run_high.sh` | The same solid with its materials baked: `armory-high.glb` |
| `verify.py` | Checks of the light models, plain Python |
| `look.py`, `run_look.sh`, `compose.py` | Pictures with the light and angles of the approved ones, and the sheets of the Hub |

```
blender -b --factory-startup --python-exit-code 1 -P make_light.py -- <light> shape     only counts triangles, under a minute
./run_light.sh <light> [pixels] [together]      1024 px for a try; `together` is faster but needs about 9 GB
./run_high.sh <high> [pixels] [together]
python3 verify.py <light>
./run_look.sh <light> <high> <pictures> ~/Projects/warlords-media && python3 compose.py <pictures> <out>
```

| Model | Triangles (limit 15,000) |
|---|---|
| Finished | 10,480 |
| Stage 1, foundation, with crane and stock | 4,987 |
| Stage 2, half built, with scaffolding, crane and stock | 12,769 |
| High detail, source only | 641,738 |

- The high detail model is the solid the approved sides were rendered from, not Tripo's: its file server still refuses
  downloads from this machine (403, tried again on 2026-12-25 with an old export), as for the Tower and the mines, so
  nothing new was generated there and no credit was spent.
- A wall under work is the finished wall cut at a height: it lies on the same surface and shows the same place of the
  picture (`verify.py` measures both). What the cut opens (top, inside, arch) has places of its own.
- Objects of a stage: `wall` (the building), `works` (scaffolding, moulds, shutters), `crane`, `stock`; the finished one has
  `wall` and `racks`, the two weapon racks, loose props that can be left out. Dome, iron balls and the door that wait on the
  ground in stage 2 are the pieces of the finished building, moved.
- Two materials, one picture set: `armory`, and `team` for the blocks of the door frame. They are blue on the picture, as
  approved; the game has to dye the blue in `team` for other sides. The foundation has no `team` yet.
- Opposite pillars, turrets and buttresses share their place on the picture; neighbours differ.
- The shade of pieces on each other is the vertex colour (`Tone`), made for each stage.
- `CLAYS` in `pieces.py` darkens the clays, as `CLAY` does for the Tower: light and high models are
  within 4% of the approved sides.
- For the animation: `pieces.load()` gives every piece with its part, group and place in each stage, and
  `make_light.py -- <out> places` writes them with their place on the picture.
