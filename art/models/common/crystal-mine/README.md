# Crystal Mine, high detail, light model and stages (T357)

Building steps 5 and 6. Metres, front -Y, up +Z, ground 0. Heavy files are in the Hub (`model/*`), not in git.

| File | What it does |
|---|---|
| `../light_set.py` | One picture set and the GLBs from loose pieces; for every building painted on its points, like the Quarry |
| `make_mine.py` | The light twin of every piece, where it stands in each stage, the three light models |
| `make_high.py` | The same solid with its colours baked on the points: `crystal-mine-high.glb` |
| `verify.py` | Checks of the light models, plain Python |
| `stand.py`, `draw.sh` | Pictures with the cameras, light and battle of the approved ones |

```
blender -b <work>/mine.blend --python-exit-code 1 -P make_mine.py -- <work> <out> [shape|keep|pieces] [pixels]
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

## The mine coming back (T374)

One number, progress 0 to 1, gives the place of every part, so the return stops anywhere and runs backwards. 0 is empty
ground, 0.30 the ruin, 0.56 the half restored mine, 1 the finished one: the approved models, checked corner by corner.
In the rules a razed mine is a ruin already, so there the return starts at 0.30; before it the ruin comes out of the ground.

| File | What it does |
|---|---|
| `make_mine.py -- <work> <out> pieces` | `pieces.npz`: every light piece, with all its sides, and its place in each stage |
| `coming_back.py` | Hours, ways and turns of every part; numpy only, on the engine of `../gold-mine/coming_back.py` |
| `make_coming_back.py`, `run_coming_back.sh <shade, touch, glb, still, film or back> ...` | Shade, big pieces that cross, model, stills and films |
| `verify_coming_back.py <work> <out of make_mine.py>` | Checks, a quarter of a minute |

- `shade` first, then the rest; again after any change in `coming_back.py`, because the list of parts may change.
- 0.30 to 0.56: tip and middle of the stone lift off the cart, the lower piece stands up on the foot, the cart joins its
  boards, new crystals grow out of the stumps. 0.56 to 1: middle and tip go up (`STONE`), the fourth wheel comes on and
  the cart stands level, it fills, and the crystals grow to their full size last (`GROW`).
- Every part is rigid; crystals only change size, from one common root, as in `stages.py`.
- Sides that no stage shows have no place of their own on the picture: they borrow that of the most alike side.
- The flat cuts of the stumps have their normals turned up a little: they mirrored the sun as a white spot.
- The mine returns grey, without owner; the last second of the film shows it converted to blue.
- `crystal-mine-coming-back.glb`: one bone for each part, one clip of 1 s: time is progress.

## In Unreal (T383)

`unreal.json` tells what the export needs besides the art: simple shapes, seconds of the return, and which colours of the
picture turn grey when the mine is dry (`dull`). How to make it: "Mines" in `unreal/NOTES.md`. Levels 2 and 3 have their own, `unreal-level-2.json` (T463) and `unreal-level-3.json` (T424).

## Level 3 (T406)

The same scripts on the solid of level 3; `<work>` holds `level.blend` and `stage-{1,2}.blend` of
`render_level.sh 3` and `render_stages_level.sh 3`.

```
blender -b <work>/level.blend --python-exit-code 1 -P make_mine.py -- <work> <out> level-3          (also shape, keep or pieces)
blender -b <work>/level.blend --python-exit-code 1 -P make_high.py -- <out>/crystal-mine-level-3-high.glb
python3 verify.py <out> level-3
draw_level.sh 3 <work of the pictures> <out> <checkout with unreal SourceArt> <warlords-media>
```

| Model | Triangles (limit 15,000) |
|---|---|
| Finished | 14,232 |
| Stage 1, ruin | 14,799 |
| Stage 2, half restored | 11,165 |
| High detail, source only | 1,386,301 |

- To stay in the limit the rocks have 12 % fewer triangles than at level 1, a wheel 12 sides, a barrel 10.
- The orange and the red cart borrow the pictures of the boards and wheels of the violet one (`alike`).
- The break of the tip crosses the new signs: its ring takes the crossing points, or the stone would show a gap.
- Blender writes its tiles to `TMPDIR`. When `/tmp` is full the bake comes out empty: set `TMPDIR` to a folder on the disk.

### The mine of level 3 coming back (T408)

The same scripts with `level-3` at the end (`make_mine.py -- <work> <out> level-3 pieces`, `run_coming_back.sh`, `verify_coming_back.py`).
`coming_back_level.py` has what level 3 has more, and its own hours; stone, heap, violet crystals and their cart use the code of level 1.

- The orange cart lies on its side at the ruin and stands up in one piece (`TIP_OVER`).
- The red wreck sinks first (`WRECK`), because the tip of the stone waits on its place in the half restored mine. Its
  boards come out of the ground again and join when the tip has gone up (`BUILD`).
- The three carts fill one after the other (`FULL`), and the violet, orange and red crystals grow last (`GROW`).
- The dark board under a load waits inside the floor of the cart: it must stay under the pieces that lie there already.
- Each Blender of a film takes 1.5 to 3 GB of memory and about as much of the graphics card. With other sessions
  rendering, use `JOBS=2` and look at `free -m` first: on 2026-12-25 the PC ran out of memory and every session died.

## Level 2 (T453)

As level 3, with `level-2` and `draw_level.sh 2`; `<work>` holds the files of `render_level.sh 2` and `render_stages_level.sh 2`.

| Model | Triangles (limit 15,000) |
|---|---|
| Finished | 13,530 |
| Stage 1, ruin | 14,061 |
| Stage 2, half restored | 12,427 |
| High detail, source only | 1,225,725 |

- Rocks, wheels and barrels are as simple as at level 3, so the two levels look alike.

### The mine of level 2 coming back (T458)

The same scripts with `level-2` at the end. `coming_back_level_2.py` is the mine of level 3 without the red cart and crystals,
with the same hours, so whatever the levels share moves alike.
