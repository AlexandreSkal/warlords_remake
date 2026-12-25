# Clay Dwarf Citadel (Original, WBC2), high detail and light models of its five levels (T401)

Building steps 5 and 6, and the 3D of levels 2 to 5. Metres, front -Y, up +Z, ground 0. Heavy files are in the Hub
(`model/*` of `dwarves/citadel-wbc2`), not in git. Made as the Armory (`../armory/`), whose twins of timber and bricks
are used here; `baking.py` is the Tower's.

| File | What it does |
|---|---|
| `pieces.py` | Runs the solid of the approved views (`art/concepts/dwarves/citadel-wbc2/stages/stages.py`) at a level and makes a light twin of every shape |
| `make_light.py`, `run_light.sh` | The light model of a level, one picture set (4096 px); level 1 with its two building stages |
| `make_high.py`, `run_high.sh` | The same solid with its materials baked |
| `verify.py` | Checks, plain Python; from level 2 on also against the level below |
| `look.py`, `run_look.sh`, `compose.py` | Pictures with the light and angles of the approved ones, and the sheets of the Hub |

```
blender -b --factory-startup --python-exit-code 1 -P make_light.py -- <light> <level> shape     only counts triangles
./run_light.sh <light> <level> [pixels] [together]
./run_high.sh <high> <level> [pixels] [parts at a time]
python3 verify.py <light> <level>
./run_look.sh <light> <high> <pictures> ~/Projects/warlords-media <level> && python3 compose.py <pictures> <out> <level>
```

- The solid and its pieces are kept in `~/.cache/warlords-citadel-solid/`, by the content of the scripts; it can be deleted.
- One light model per level, each with its own picture set (4096 px) and two materials: `citadel`, and `team` for the
  blue roof ring and the banners, which the game dyes. Objects: `wall`, `props` (iron rings, banners, path posts); the
  stages also `works`, `crane`, `stock`. The vertex colour `Tone` is the shade of corners.

| Light model | Triangles (limit 15,000) |
|---|---|
| Level 1 | 7,781 |
| Foundation | 6,841 |
| Half built | 12,835 |
| Level 2 | 10,721 |
| Level 3 | 12,186 |
| Level 4 | 12,302 |
| Level 5 | 12,450 |

- What a level keeps from the one below lies within 12 mm of where it was; most of it within 1 mm. New by the approved
  concepts: at level 3 the wings, the gate tower and the doorways, whose bridges start higher; at level 4 the wings.
- The high detail model is the solid of the approved sides with its materials baked, not a Tripo model: Tripo's file
  server refuses the download on this PC (403). Its walls leave out rows and columns except at windows, and are baked
  from all their points: thinned before the bake they lose the layers of the clay.
- A bake of one level needs about 3 GB and 4 to 8 minutes. Temporary files go to the cache folder: `/tmp` is memory here.
