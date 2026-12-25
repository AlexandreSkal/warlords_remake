# Quarry, high detail, light model and stages (T363)

Building steps 5 and 6. Metres, front -Y, up +Z, ground 0. Heavy files are in the Hub (`model/*`), not in git.

| File | What it does |
|---|---|
| `../light_set.py` | One picture set and the GLBs from loose pieces, shared with the Crystal Mine (T357) |
| `make_mine.py` | The light twin of every piece, where it stands in each stage, the three light models |
| `make_high.py` | The same solid with its colours baked on the points: `quarry-high.glb` |
| `verify.py` | Checks of the light models, plain Python |
| `stand.py`, `draw.sh` | Pictures with the cameras, light and battle of the approved ones |

```
blender -b --factory-startup <work>/quarry.blend --python-exit-code 1 -P make_mine.py -- <work> <out> [shape|keep] [pixels]
blender -b --factory-startup <work>/quarry.blend --python-exit-code 1 -P make_high.py -- <out>/quarry-high.glb
python3 verify.py <out>
draw.sh <pictures> <out> <checkout with unreal SourceArt> <warlords-media>
```

`<work>` holds `quarry.blend` and `stage-{1,2}.blend` of `art/concepts/common/quarry/render_stages.sh`. `shape` only
counts; `keep` exports again with the pictures of the last run.

| Model | Triangles (limit 15,000) |
|---|---|
| Finished | 12,078 |
| Stage 1, ruin | 13,894 |
| Stage 2, half restored | 12,820 |
| High detail, source only | 1,329,473 |

- The high detail model is the solid that the approved sides were rendered from, not a Tripo one (as T311, T347, T360).
- The hill of a stage is the light hill of the finished quarry where the rock did not change, plus a `patch` where the
  brow came down. The edge of the patch dives 7 cm under the shared rock, so there is no gap.
- Boulders, skirt and small stones are the same points in the three models. Fallen rocks are the stones of the cart.
- Two traps with rock: sharp lips need hard edges (`shade`), and slopes of the normal picture over 48 degrees turn
  creases black (`gentler`).
- The colour of the owner is the material `team`: panel of the sign and rim of the cart. Light grey paint times a
  factor: blue in the finished model, grey in the stages. The game sets it.
- Two materials, one picture set of 4096 px. Shade of the pieces on each other is the vertex colour `Tone`.
- For the animation: the pieces and their places are `where` in `make_mine.py`, by the names of `stages.py`.
