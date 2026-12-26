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

# The Workshop going up (T449)

Building step 7, `animation/construction`. One number, 0 to 1: 0 empty ground, .30 stage 1, .56 stage 2, 1 finished.
Every picture depends on that number only, so the work can stop anywhere and run backwards. Made as `../foundry/`.

| File | What it does |
|---|---|
| `align_places.py` | Moves the picture places of a new `places` pickle to those of the approved models, and marks the faces they hide. Run it once on every new pickle |
| `going_up.py` | The plan, numpy only: when each piece comes, by which way, when it goes. `hoist` is new here |
| `verify_going_up.py` | Checks: empty at 0, approved models at .30, .56, 1, no jumps, never over 15,000 triangles. Half a minute |
| `make_going_up.py`, `run_going_up.sh` | Shade, GLB, stills and both films, with the Smiths |
| `empty_ground.py` | The meadow without a building: before, trodden, after |

```
blender -b --factory-startup --python-exit-code 1 -P make_light.py -- <light> places    writes the pickle
python3 align_places.py <work>/places.pickle <light>
python3 verify_going_up.py <work>/places.pickle <light> [<work>/workshop-going-up.glb]
./run_going_up.sh mesh <work>; ./run_going_up.sh glb <work> <light>
SIZE=60 AT=".30,.56 .78,1" ./run_going_up.sh still <work> <light> <ground> <smith clips>
JOBS=4 ./run_going_up.sh film <work> <light> <ground> <smith clips>     and `back` for the second film
```

- The crane does not reach the chimneys. A hoist behind the building (`POST`, `FAR`) lifts their lengths, which the Smiths
  push round the back (`haul`): a low one from .304 to .548, a high one from .574 to .771. It is gone at .56, for the
  approved stage 2 does not have it.
- `hoist_arm` draws arm, ropes, slings and load for a turn and a height; every hop is a copy that comes from the last one.
- `gap`: height of the clay over door and window; it is laid once their centring stands.
- `lowered`: until the rim lies on it the wall ends at 4.24 m, because what the rim hides is dark on the picture.
- `without_hidden` leaves out faces nobody sees. Without it stage 2 has 16,094 triangles.
- UV2 to UV5 of the GLB carry hours, path and kind (1 wheel, 2 jib, 3 load) as in the Foundry, with the turns of the
  crane in the `.json`.

In Unreal (T457): `site_move.py` is this movement as shader code, `verify_site_move.py <work>/workshop-going-up.npz` compiles
it and compares every corner (within 0.19 mm). `unreal/scripts/blender/export_workshop.py` writes the files.
