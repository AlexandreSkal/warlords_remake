# Dwarf Tower, high detail, light model and stages (T361)

Building steps 5 and 6. Metres, front -Y, up +Z, ground 0. Heavy files are in the Hub (`model/*`), not in git.

| File | What it does |
|---|---|
| `pieces.py` | Runs the solid of the approved views (`art/concepts/dwarves/tower-dwarf`) and makes a light twin of every shape |
| `make_light.py` | The finished tower and the two stages, one picture set (4096 px) |
| `make_high.py` | The same solid with its materials baked: `tower-dwarf-high.glb` |
| `baking.py` | Joining and baking, shared by both |
| `verify.py` | Checks of the light models, plain Python |
| `look.py`, `compose.py` | Pictures with the light and angles of the approved ones, and the sheets of the Hub |

```
B="blender -b --factory-startup --python-exit-code 1 -P"
$B make_light.py -- <light> [shape|keep] [pixels]     (`shape` only counts triangles; 1024 px for a try, about a minute)
$B make_high.py -- <high> [pixels]
python3 verify.py <light>
$B look.py -- <model.glb> <pictures>/<high|light|stage-1|stage-2> <3|3|1|2> front,left,high,rear,... [scale] [Smith Attack.glb Walk.glb]
python3 compose.py <pictures> <out>
```

| Model | Triangles (limit 15,000) |
|---|---|
| Finished | 9,058 |
| Stage 1, foundation, with crane and stock | 4,555 |
| Stage 2, half built, with scaffolding, crane and stock | 12,156 |
| High detail, source only | 386,084 |

- The high detail model is the solid the approved sides were rendered from, not Tripo's: Tripo made one from the four
  sides (HD v3.5, 4K, model `01a2ad5e-59ba-7e4f-bd93-870303a88999`, in the owner's Tripo Studio), but its file server
  refuses the download from this machine (403). Nobody has compared the two. Do not generate it again.
- A wall under work is the finished wall cut at a layer of clay: same points and same place on the picture. Only the part
  that rain would have streaked, right under a band that is not there yet, has its own place.
- Objects of a stage: `wall` (the tower), `works` (scaffolding, ladders, shutters), `crane`, `stock`. Band, dome and
  copper frames that wait on the ground are the pieces of the finished tower, moved.
- Two materials, one picture set: `tower`, and `team` for the two bands. The bands are blue on the picture, as approved;
  the game has to dye the blue in `team` for other sides (as `DYE` does for the banners of the Citadel).
- Timbers of one size share three places on the picture, posts of a crown twelve. The shade of pieces on each other is
  the vertex colour (`Tone`), made for each stage.
- `CLAY` in `pieces.py` darkens the clay: its relief is deeper than a normal picture can shade, and without it both
  models came out about 40% lighter than the approved sides. The other materials match within 4%.
- For the animation: `pieces.load()` gives every piece with its part, group and place in each stage.
