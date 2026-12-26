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

## Level 3 (T405)

The same scripts on the solid of `render_level_sides.sh` (`<work>` holds `level-3.blend`, `stage-1.blend`, `stage-2.blend`).

```
blender -b --factory-startup <work>/level-3.blend --python-exit-code 1 -P make_mine.py -- <work> <out> level-3 [shape|keep] [pixels]
blender -b --factory-startup <work>/level-3.blend --python-exit-code 1 -P make_high.py -- <out>/quarry-level-3-high.glb
python3 verify.py <out> level-3
LEVEL=level-3 draw.sh <pictures> <out> <checkout with unreal SourceArt> <warlords-media>
```

| Model | Triangles (limit 15,000) |
|---|---|
| Finished | 13,691 |
| Stage 1, ruin | 14,763 |
| Stage 2, half restored | 13,519 |
| High detail, source only | 1,700,515 |

- Three carts, three ladders, three signs and six kegs: hill, boulders, slabs, wheels and kegs have fewer triangles than
  at level 1 (`ROCKS, SLAB, ROUND, STAVES, ROWS`). All three signs and carts show the colour of the owner.
- Known up close, in the stages: thin dark cracks where the patch of the brow meets the unchanged rock. Not seen from the game camera.
- Set `TMPDIR` to a folder on disk: Cycles writes there, and a full `/tmp` gives empty pictures ("reached 0.00") without an error.

## Level 2 (T448)

The commands of level 3 with `level-2`; `<work>` comes from `LEVEL=2 render_level_sides.sh` and holds `level-2.blend`.

| Model | Triangles (limit 15,000) |
|---|---|
| Finished | 13,195 |
| Stage 1, ruin | 14,918 |
| Stage 2, half restored | 13,646 |
| High detail, source only | 1,826,784 |

- Two carts, ladders and signs, six kegs. Hill, boulders and slabs have triangles between those of levels 1 and 3.
- The ruin is 82 triangles under the limit: anything added to it must be paid for in `HILL, PATCH` or `ROCKS`.

## The quarry coming back (T379)

One number, progress 0 to 1, gives the place of every part, so the return stops anywhere and runs backwards. 0 is empty
ground, 0.30 the ruin, 0.56 the half restored quarry, 1 the finished one: the approved models, checked corner by corner.
In the rules a razed mine is a ruin already, so there the return starts at 0.30; before it the ruin comes out of the ground.

| File | What it does |
|---|---|
| `make_mine.py -- <work> <out> pieces` | `pieces.npz`: every light piece, with all its sides, its matrix in each stage, and the heights of the hill (2 minutes) |
| `coming_back.py` | The hours, ways and turns of every part; numpy only, on the engine of `../ore-mine/coming_back.py` |
| `make_coming_back.py`, `run_coming_back.sh <shade, glb, still, film or back> ...` | Shade, model, stills and films |
| `verify_coming_back.py <work> <out of make_mine.py>` | Checks, half a minute |

- `shade` first, then the rest; again after any change in `coming_back.py`, because the list of parts may change.
- Fallen stones fly into the brow, which grows round them (`spots`, `fly`); the rubble in the cut sinks once they left.
- The hill is six skins on one ground: `hour` says when each spot of it changes, `phase` how far it is. Rock of another
  stage lies under that ground; where one skin gives way to the next they cross corner by corner, so there is no gap.
- Eight slabs of the cart are missing half restored: the rock takes them after the ruin. At the end a fallen stone of the
  same shape goes to the cart instead, where there is one; the others come out of the last rubble.
- What is fixed to the cart follows its way (`carried`), also upside down. One wheel falls off while it turns over.
- Sides that no stage shows borrow the place of the most alike side on the picture.
- The quarry returns grey, without owner; the last second of the film shows it converted to blue.
- `quarry-coming-back.glb`: one bone for each part, the skins as shape keys, one clip of 1 s: time is progress.
- Films: about 2 GB of memory for each Blender. `JOBS=1` when others work on this PC.

### Level 3 (T409)

`make_mine.py -- <work> <out> level-3 pieces`, then the same commands with `level-3` at the end. `coming_back_level.py` has
what level 3 has more: three carts, ladders and signs, six kegs. Hours of its own are at the top of the file.

- `quarry_level.py` gives the code of `character.py` as `build_level.py` changes it: hill, meadow and camera of level 3 (or 2).
- The carts that stand empty half restored are filled out of the last rubble while it drains (`reload`).
- The hill is 5 m high and steep, so rock of another stage must also keep clear of its sides (`TUCK`, `under`).
- 26,441 triangles at most at once. Swap to the light model when it is finished.

### Level 2 (T455)

The commands of level 3 with `level-2`. `coming_back_level_2.py` has only its hours, on the class of level 3: two carts,
ladders and signs. 25,309 triangles at most at once.

- The second cart stands empty half restored; 34 of its stones come out of the last rubble while it drains.
- `glb` has a key where each way begins and ends: without them a small stone in flight was 7 cm off the film.

## In Unreal (T386)

`unreal.json` has the shapes units walk round, the middle of the plot and the seconds of the return;
`unreal-level-2.json` those of level 2 (T466), `unreal-level-3.json` those of level 3 (T425). How to import it
again: "Mines" in `unreal/NOTES.md`.
