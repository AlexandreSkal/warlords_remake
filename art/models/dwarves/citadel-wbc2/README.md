# Clay Dwarf Citadel (Original, WBC2), high detail and light models of its five levels (T401, T413)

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

## Going up, and from level to level (T413)

One number, progress 0 to 1, gives the place of every piece, so the work stops anywhere and runs backwards. Level 1 goes up
from empty ground through its two approved stages (0.30 and 0.56). Levels 2 to 5 begin with the finished level below and
end with their own; what a level keeps stands all the time.

| File | What it does |
|---|---|
| `make_light.py -- <light> <level> places` | `places-N.pickle`: every piece of the level |
| `align_places.py <places-N.pickle> <light> <level>` | Puts the pieces where the approved model has them on the picture. Always after `places` |
| `raising.py` | Shared: walls laid in layers or given a new shape (`coat`), domes in plates, scaffolds round any wall, the crane |
| `going_up.py`, `upgrades.py` | The hours of every piece: level 1; levels 2 to 5 |
| `site_move.py`, `verify_site_move.py` | The movement of level 1 as shader code for Unreal, and its check (T419) |
| `smiths.py` | Ways and jobs of the Smiths, only for the films |
| `empty_ground.py -- <work> <before, site or after>` | The meadow of the films, empty |
| `make_going_up.py`, `run_going_up.sh <mesh, glb, still, film or back> <level> <work> ...` | Shade, GLB with its JSON, pictures, films |
| `verify_going_up.py <level> <work> <light> [glb]` | The approved models at their moments, no jumps, the same both ways, the load clear of everything (20 s) |

- `<light>` holds the approved GLB files. `<work>` needs `places-1.pickle` for every level: timber, crane and stock are those
  of the stages of level 1.
- An upgrade draws with three picture sets: that of the level below, its own from the middle on, and that of level 1 for
  timber, crane and stock. `keep()` fails when a piece of either level has no part in the work.
- The crane is the approved one; at levels 4 and 5 its jib is 1.46 times as long, to reach the roof, and at level 5 its mast
  grows 0.8 m. The gate stays open: the scaffolds of the gate tower stand beside it.
- The GLB carries the hours as the Armory's does (UV2 to UV5; the text at the top of `make_going_up.py` says how). For the
  game the pieces may also be used without the men: the builder disappears there (T217).

| Film | Work | Triangles, most at once |
|---|---|---|
| Level 1 | 40 s | 18,741 |
| Level 2 | 24 s | 20,315 |
| Level 3 | 24 s | 24,251 |
| Level 4 | 24 s | 20,473 |
| Level 5 | 24 s | 20,661 |
