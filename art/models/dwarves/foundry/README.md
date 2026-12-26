# Dwarf Foundry, high detail, light model and stages (T434)

Building steps 5 and 6. Metres, front -Y, up +Z, ground 0. Heavy files are in the Hub (`model/*`), not in git.
Made as the Armory (`../armory/`) and the clay Citadel (`../citadel-wbc2/`), whose walls, timber, ropes and heaps are used here.

| File | What it does |
|---|---|
| `pieces.py` | Runs the solid of the approved views (`art/concepts/dwarves/foundry/stages/stages.py`) once and makes a light twin of every shape, in the three stages |
| `crag.json` | The light crag, in flat sheets. Keep it: made again it comes out a hair different, and no longer fits the models in the Hub |
| `make_light.py`, `run_light.sh` | The finished building and the two stages, one picture set (4096 px) |
| `make_high.py`, `run_high.sh` | The same solid with its materials baked: `foundry-high.glb` |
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
| Finished | 8,450 |
| Stage 1, foundation, with crane and stock | 8,211 |
| Stage 2, half built, with scaffolding, crane and stock | 12,658 |
| High detail, source only | 733,558 |

- The high detail model is the solid the approved sides were rendered from, not Tripo's: its file server still refuses
  downloads from this machine (403, tried again on 2026-12-26 with an old export), as for the other clay buildings, so
  nothing new was generated there and no credit was spent.
- Drum and crag under work are the finished ones cut: they lie on the same surface and show the same place of the
  picture (`verify.py` measures both). In stage 1 the crag above 1.9 m is pressed down as `stages.py` does and has a
  picture of its own; where the drum will stand against it, an upright face closes it.
- Objects of a stage: `wall` (the building), `works` (scaffolding, shutters), `crane`, `stock`; the finished one has only
  `wall`. Dome, wheel, blade and grate that wait on the ground in stage 2 are the pieces of the finished building, moved.
- Two materials, one picture set: `foundry`, and `team` for the ring of the dome. It is blue on the picture, as
  approved; the game has to dye it for other sides. The foundation has no `team`.
- The crane is set in place mirrored: `corners()` in `pieces.py` winds its faces back.
- The wheel turns round `C` along `U`, the saw round `B` along `V` (`character.py`); in `places` their parts are
  `hub`, `paddles`, `hoop`, `axle` and `saw-blade`, `saw-shaft`, so the animation can turn them.
- The shade of pieces on each other is the vertex colour (`Tone`), made for each stage.
- `CLAYS` in `pieces.py` darkens clay and rock, whose relief is deeper than a picture can shade.
- The broken faces of the crag in stage 1 are averaged before the bake, or their folds bake black.
- Known: blurred patches and one dark hole on the light crag, comb-like stripes in cracks of the high one, the hollow
  end of the saw shaft in stage 2. Only seen up close.
