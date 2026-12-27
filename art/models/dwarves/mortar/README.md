# Dwarf Mortar, high detail, light model and stages (T479)

Building steps 5 and 6. Metres, front -Y, up +Z, ground 0. Heavy files are in the Hub (`model/*`), not in git.
Made as the Workshop (`../workshop/`); timber, ropes and heaps are the Armory's and the Tower's.

| File | What it does |
|---|---|
| `pieces.py` | Runs the solid of the approved views (`art/concepts/dwarves/mortar/stages/stages.py`) once and makes a light twin of every shape, in the three stages |
| `make_light.py`, `run_light.sh` | The finished machine and the two stages, one picture set (4096 px) |
| `make_high.py`, `run_high.sh` | The same solid with its materials baked: `mortar-high.glb` |
| `verify.py` | Checks of the light models, plain Python |
| `look.py`, `run_look.sh`, `compose.py` | Pictures with the light and angles of the approved ones, and the sheets of the Hub |

```
blender -b --factory-startup --python-exit-code 1 -P make_light.py -- <light> shape     only counts triangles
./run_light.sh <light> [pixels]        1024 px for a try, half a minute
./run_high.sh <high> [pixels] [parts at a time]
python3 verify.py <light>
./run_look.sh <light> <high> <pictures> ~/Projects/warlords-media && python3 compose.py <pictures> <out>
```

| Model | Triangles (limit 15,000) |
|---|---|
| Finished | 7,369 |
| Stage 1, foundation, with crane and stock | 7,612 |
| Stage 2, half built, with scaffolding, crane and stock | 12,298 |
| High detail, source only | 598,125 |

- The high detail model is the solid the approved sides were rendered from, not Tripo's: its file server still refuses
  downloads from this machine (403, tried again on 2026-12-26 with an old export), as for the other buildings of this
  style, so nothing new was generated there and no credit was spent.
- The parts of the machine only move: a stage uses the light pieces of the finished one, on the same surface and with the
  same place of the picture (`verify.py` measures both). The case of the furnace is cut. New are only the insides that the
  finished machine hides: bed and edge of the bowl, open seats of the brackets (stage 1), neck, inside of the furnace.
- In stage 2 the bracket is the finished one, not the open one: under the barrel nobody sees the difference.
- Objects of a stage: `wall` (the machine), `works` (scaffolding), `crane`, `stock`; the finished one has only `wall`.
- Two materials, one picture set: `mortar`, and `team` for the zigzag band. It is blue on the picture, as approved; the
  game has to dye it for other sides. The foundation has no `team`.
- `mortar` has a fourth picture, `mortar_glow` (1024 px, strength 1.5): the coals under the grate and in the brazier. The
  import into Unreal has to connect it. The grate that waits on the ground in stage 2 is cold (`cold grate`).
- The ribs of the hoses are only on their picture. The far hoses are the near ones mirrored and share it.
- The crane is set in place mirrored: `corners()` in `pieces.py` winds its faces back.
- The shade of pieces on each other is the vertex colour (`Tone`), made for each stage.

# The Mortar going up (T483)

Building step 7, `animation/construction`. One number, 0 to 1: 0 empty ground, .30 stage 1, .56 stage 2, 1 finished.
Every picture depends on that number only, so the work can stop anywhere and run backwards. Made as `../workshop/`.

| File | What it does |
|---|---|
| `align_places.py` | Moves the picture places of a new `places` pickle to those of the approved models (caps face by face), and marks the faces they hide. Run it once on every new pickle |
| `going_up.py` | The plan, numpy only: when each piece comes, by which way, when it goes |
| `verify_going_up.py` | Checks: empty at 0, approved models at .30, .56, 1, no jumps, loads clear what is under them, never over 15,000 triangles |
| `make_going_up.py`, `run_going_up.sh` | Shade, GLB, stills and both films, with the Smiths |
| `empty_ground.py` | The meadow without a building: before, trodden, after |

```
blender -b --factory-startup --python-exit-code 1 -P make_light.py -- <light> places    writes the pickle
python3 align_places.py <work>/places.pickle <light>
python3 verify_going_up.py <work>/places.pickle <light> [<work>/mortar-going-up.glb]
./run_going_up.sh mesh <work>; ./run_going_up.sh glb <work> <light>
AT=".30,.56 .78,1" ./run_going_up.sh still <work> <light> <ground> <smith clips>
JOBS=4 ./run_going_up.sh film <work> <light> <ground> <smith clips>     and `back` for the second film
```

- It is a machine, so nothing grows: parts are put together on the ground and set in place whole. The crane lifts six
  loads: bowl, tub of rivets, barrel, mouth, and the sheets of the blue band and of the brass mantle.
- The crane follows a table, `ROWS` (progress, turn, height of the load), not equal turns as in the other buildings.
- The barrel is pushed on a sled over planks to the crane (`BARREL_WAY`), the lid of the furnace goes up a slipway
  (`LID_WAY`), the hoses are carried on poles (`Load`), and the case of the furnace grows by plates (`slab`).
- `FIRE`: from there on the grate glows.
- UV2 to UV5 of the GLB carry hours, path and kind (1 wheel, 2 jib, 3 load); the moves of the crane are in the `.json`.

In Unreal since T489: `site_move.py` is the movement as shader code, `python3 verify_site_move.py <work>/mortar-going-up.npz`
checks it, `unreal/scripts/blender/export_mortar.py` writes the files. See `unreal/NOTES.md`.
