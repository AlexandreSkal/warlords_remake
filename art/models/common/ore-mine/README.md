# Ore Mine, high detail, light model and stages (T360)

Building steps 5 and 6. Metres, front -Y, up +Z, ground 0. Heavy files are in the Hub (`model/*`), not in git.

| File | What it does |
|---|---|
| `pieces.py` | Runs `art/concepts/common/ore-mine/character.py` unchanged and gives each piece a light twin that follows it in every stage |
| `make_mine.py` | The three light models and their picture set |
| `make_high.py` | The same solid with its materials baked: `ore-mine-high.glb` |
| `verify.py` | Checks of the light models, plain Python |
| `look.py` | Pictures with the cameras, light and meadow of the approved views |

```
blender -b --factory-startup -P make_mine.py -- <out> [shape|keep] [pixels]     (`shape` only counts; 1024 px for a try)
for p in pyramid works front; do blender -b --factory-startup -P make_high.py -- <high> $p & done; wait
blender -b --factory-startup -P make_high.py -- <high> join
python3 verify.py <out>
```

| Model | Triangles (limit 15,000) |
|---|---|
| Finished | 9,240 |
| Stage 1, ruin | 13,430 |
| Stage 2, half restored | 9,248 |
| High detail, source only | 281,220 |

- The high detail model is the solid that the approved sides were rendered from, not one from Tripo (as T311 and T347).
- `../light_solid.py` is for buildings written with `solid.py`; this mine has its own shapes, so it has its own twins.
  A twin takes the movement of its detailed piece, measured from the points (`follow`), so `ruin.json` counts here too.
- Two materials, one picture set: colour, surface and normal 4096 px, glow 2048 px. `team` (three stones over the tunnel,
  rim of the cart) is grey paint times a factor: blue in the finished model, grey in the stages. The game sets it.
- The glow of the metal is an emissive picture at strength 1.7. Metal and filling have a picture for each stage.
- Soot, dust and grain follow the attribute `home`, the place of a piece in the finished mine, because the pieces are
  baked far apart. The dark joints of the walls come from `open`, measured in the finished mine.
- Loose stones (ore, rocks, crumbs) share a few sample stones, so in another place they are turned another way than in the
  approved pictures.
- For the animation: `Piece.key` is the same piece in all stages; its points in two stages give the movement between them.
- Faces that lie below the ground in the ruin are left out; seen without a ground, a few fallen tubes look cut.
