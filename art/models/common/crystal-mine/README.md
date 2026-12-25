# Crystal Mine, high detail, light model and stages (T357)

Building steps 5 and 6. Metres, front -Y, up +Z, ground 0. Heavy files are in the Hub (`model/*`), not in git.

| File | What it does |
|---|---|
| `../light_set.py` | One picture set and the GLBs from loose pieces; for every building painted on its points (Quarry, Ore Mine) |
| `make_mine.py` | The light twin of every piece, where it stands in each stage, the three light models |
| `make_high.py` | The same solid with its colours baked on the points: `crystal-mine-high.glb` |
| `verify.py` | Checks of the light models, plain Python |
| `stand.py`, `draw.sh` | Pictures with the cameras, light and battle of the approved ones |

```
blender -b <work>/mine.blend --python-exit-code 1 -P make_mine.py -- <work> <out> [shape|keep] [pixels]
blender -b <work>/mine.blend --python-exit-code 1 -P make_high.py -- <out>/crystal-mine-high.glb
python3 verify.py <out>
draw.sh <work> <out> <checkout with unreal SourceArt> <warlords-media>
```

`<work>` holds `mine.blend` and `stage-{1,2}.blend` of `art/concepts/common/crystal-mine` (`draw_character.sh`,
`render_stages.sh`). `shape` only counts, 1 minute; `keep` exports again with the pictures of the last run.

| Model | Triangles (limit 15,000) |
|---|---|
| Finished | 11,458 |
| Stage 1, ruin | 11,743 |
| Stage 2, half restored | 11,011 |
| High detail, source only | 1,325,293 |

- The high detail model is the solid that the approved sides were rendered from, not a Tripo one: the Tripo site
  answers 403 to every download on this machine, also over HTTP/2 (tried with the Gold Mine of T347), so no
  credits were spent.
- The standing stone is always the three pieces it breaks into. The breaks and the sign are edges of the light
  mesh (`light_stone`), so the pieces fit and the sign has a clean outline.
- The colour of the owner is the material `team`: the sign on the stone and the rim of the cart. Light grey paint
  times a factor: blue in the finished model, grey in the stages. The game sets it. The stone under the sign is clean.
- Foot, earth and rubble are the same points in the three models. Small stones and the load of the cart borrow
  the picture of a few samples.
- Two materials, one picture set of 4096 px. Shade of the pieces on each other is the vertex colour `Tone`.
- For the animation: the pieces and their places are `where` in `make_mine.py`, by the names of `stages.py`.
