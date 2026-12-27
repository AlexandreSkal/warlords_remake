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

# The Trading Post going up (T490)

Building step 7, `animation/construction`. One number, 0 to 1: 0 empty ground, .30 stage 1, .56 stage 2, 1 finished.
Every picture depends on that number only, so the work can stop anywhere and run backwards. Made as `../workshop/`.

| File | What it does |
|---|---|
| `mark_seen.py` | Moves the corners of a new `places` pickle onto the approved models, and marks the faces they hide. Run it once on every new pickle |
| `going_up.py` | The plan, numpy only: when each piece comes, by which way, when it goes |
| `verify_going_up.py` | Checks: empty at 0, approved models at .30, .56, 1, no jumps, clear ways, never over 15,000 triangles. A quarter of a minute |
| `make_going_up.py`, `run_going_up.sh` | Shade, GLB, stills and both films, with the Smiths |
| `empty_ground.py` | The meadow without a building: before, trodden, after |

```
blender -b --factory-startup --python-exit-code 1 -P make_light.py -- <light> places    writes the pickle, with the places of uv.npy
python3 mark_seen.py <work>/places.pickle <light>
python3 verify_going_up.py <work>/places.pickle <light> [<work>/trading-post-going-up.glb]
./run_going_up.sh mesh <work>; ./run_going_up.sh glb <work> <light>
SIZE=45 AT=".30,.56 .78,1" ./run_going_up.sh still <work> <light> <ground> <smith clips>
JOBS=4 ./run_going_up.sh film <work> <light> <ground> <smith clips>     and `back` for the second film
```

- `uv.npy` holds the places on the picture of the approved models. Packing differs from run to run: without it the new
  pieces do not fit the approved picture.
- The crane stands too far to the left for the roof. A second hoist in the yard (`POST`, .574 to .793) lifts the dome and
  both chimneys (`LIFTS`), which the Smiths push to it (`IRON`, `haul`). It is not in the approved stage 2, so it comes after .56.
- The trestles behind the walls are pushed out by `OUT` at .582: the eaves need their place.
- `HAULS` is the way of everything moved by hand; `men()` lets the Smiths follow it. A `Way` that ends straight down gives
  a wrong place in its last hop when asked `at` (from `../foundry/going_up.py`); only the slabs end so, and nobody follows them.
- UV2 to UV5 of the GLB carry hours, path and kind (1 wheel, 2 jib, 3 load) as in the Workshop, with the turns of the crane
  in the `.json`.

In Unreal since T497: `site_move.py` is the movement as shader code, `python3 verify_site_move.py <work>/trading-post-going-up.npz`
checks it, `unreal/scripts/blender/export_trading_post.py` writes the files. See `unreal/NOTES.md`.
