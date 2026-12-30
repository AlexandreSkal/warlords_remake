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

# The College going up (T498)

Building step 7, `animation/construction`. One number, 0 to 1: 0 empty ground, .30 stage 1, .56 stage 2, 1 finished.
Every picture depends on that number only, so the work can stop anywhere and run backwards. Made as `../brewery/`.

| File | What it does |
|---|---|
| `mark_seen.py` | Moves the picture places of a new `places` pickle to those of the approved models, and marks the faces they hide. Run it once on every new pickle |
| `uv.npy` | Places on the picture of the approved model; `make_light.py places` reads it, so it does not pack the picture anew |
| `going_up.py` | The plan, numpy only: when each piece comes, by which way, when it goes |
| `verify_going_up.py` | Checks: empty at 0, approved models at .30, .56, 1, no jumps, loads and pushed domes clear what is near them, never over 15,000 triangles |
| `make_going_up.py`, `run_going_up.sh` | Shade, GLB, stills and both films, with the Smiths |
| `empty_ground.py` | The meadow without a building: before, trodden, after |

```
blender -b --factory-startup --python-exit-code 1 -P make_light.py -- <light> places    writes the pickle
python3 mark_seen.py <work>/places.pickle <light>
python3 verify_going_up.py <work>/places.pickle <light> [<work>/college-going-up.glb]
./run_going_up.sh mesh <work>; ./run_going_up.sh glb <work> <light>
AT=".30,.56 .78,1" ./run_going_up.sh still <work> <light> <ground> <smith clips>
JOBS=4 ./run_going_up.sh film <work> <light> <ground> <smith clips>     and `back` for the second film
```

- The tower is higher than the crane of the approved stages: after stage 2 its mast grows by 4.4 m and the jib runs out to
  the axis (`GROW`, `RAISE`, `LONGER`). Its moves are a table (`rows`), not a fixed cycle.
- The small domes are put into one another on a sled, go up in one load to the top deck and are carried round it to their
  turrets (`small`, `CARRY`). The great dome goes round the front on a sled and is lowered whole (`great`).
- Triangles are tight: 14,932 at once about .74. What saved them: the inside of the shaft goes once the wall is 2.3 m over it
  (`under`), and in the pile only the rims of the lower domes are there (`rim_of`).
- UV2 to UV5 of the GLB carry hours, path and kind (1 wheel, 2 jib, 3 load); the moves of the crane are in the `.json`.

In Unreal since T503: `site_move.py` is the movement as shader code, `python3 verify_site_move.py <work>/college-going-up.npz`
checks it, `unreal/scripts/blender/export_college.py` writes the files. See `unreal/NOTES.md`. The `.npz` is that of T498
(`~/Projects/warlords-media/rescued-2026-12-30/warlords-T498/`). Keep it: a new `places` run on 2026-12-27 gave a pickle that `mesh` cannot read (the top of the
wall of stage 1 had no `spot`); the cause was not looked for.
