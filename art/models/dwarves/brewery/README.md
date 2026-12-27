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

# The Brewery going up (T488)

Building step 7, `animation/construction`. One number, 0 to 1: 0 empty ground, .30 stage 1, .56 stage 2, 1 finished.
Every picture depends on that number only, so the work can stop anywhere and run backwards. Made as `../workshop/`.

| File | What it does |
|---|---|
| `align_places.py` | Moves the picture places of a new `places` pickle to those of the approved models, and marks the faces they hide. Run it once on every new pickle |
| `going_up.py` | The plan, numpy only: when each piece comes, by which way, when it goes |
| `verify_going_up.py` | Checks: empty at 0, approved models at .30, .56, 1, no jumps, loads clear what is under them, never over 15,000 triangles |
| `make_going_up.py`, `run_going_up.sh` | Shade, GLB, stills and both films, with the Smiths |
| `empty_ground.py` | The meadow without a building: before, trodden, after |

```
blender -b --factory-startup --python-exit-code 1 -P make_light.py -- <light> places    writes the pickle
python3 align_places.py <work>/places.pickle <light>
python3 verify_going_up.py <work>/places.pickle <light> [<work>/brewery-going-up.glb]
./run_going_up.sh mesh <work>; ./run_going_up.sh glb <work> <light>
AT=".30,.56 .78,1" ./run_going_up.sh still <work> <light> <ground> <smith clips>
JOBS=4 ./run_going_up.sh film <work> <light> <ground> <smith clips>     and `back` for the second film
```

- The walls grow in layers of clay, with their openings (`Wall`); the crane brings the clay in baskets and, last, four
  bundles of shingles (`BUNDLES`).
- The timber ring of the roof is put together on the ground, pushed whole up a slipway and tipped over the crest on to its
  posts (`ring_way`). The iron ball goes up a second slipway to the turret (`ball`); the barrels come last, on sleds.
- The roofs: boards first, then the shingles one by one, row by row (`roofs`).
- UV2 to UV5 of the GLB carry hours, path and kind (1 wheel, 2 jib, 3 load); the moves of the crane are in the `.json`.

In Unreal since T496: `site_move.py` is the movement as shader code, `python3 verify_site_move.py <work>/brewery-going-up.npz`
checks it, `unreal/scripts/blender/export_brewery.py` writes the files. See `unreal/NOTES.md`. The `.npz` made before T496 does not
mark the arch as of the side: run `mesh` again.
