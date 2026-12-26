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
