# Gold Mine, high detail, light model and stages (T347)

Building steps 5 to 7. Metres, front -Y, up +Z, ground 0. Heavy files are in the Hub (`model/*`), not in git.

| File | What it does |
|---|---|
| `../light_solid.py` | Light twin of every shape of `art/concepts/common/solid.py`; for the other mines too |
| `make_mine.py` | The three light models and their picture set, from `art/concepts/common/gold-mine/build_mine.py` |
| `make_high.py` | The same solid with its materials baked: `gold-mine-high.glb` |
| `verify.py` | Checks of the light models, plain Python |
| `look.py`, `game.py` | Pictures from the angles of the approved views, and in the meadow of the concept |

```
blender -b --factory-startup -P make_mine.py -- <textures> <out> [shape|keep] [pixels]    (about 4 minutes; `shape` only counts, 1024 px for a try)
for p in tower gear heap yard; do blender -b --factory-startup -P make_high.py -- <textures> <high> $p; done
blender -b --factory-startup -P make_high.py -- <textures> <high> join
python3 verify.py <out>
```

Textures: the Poly Haven ones named in `solid.py` and `ground.py`.

| Model | Triangles (limit 15,000) |
|---|---|
| Finished | 12,451 |
| Stage 1, ruin | 11,170 |
| Stage 2, half restored | 10,904 |
| High detail, source only | 664,994 |

- The high detail model is the solid that the approved sides were rendered from, as with the Ballista (T311).
  Tripo made one from the four sides (HD v3.5, task 01a2ad17-9620-798f-aad6-d14cd660e8e6), but its site refused
  the download from this machine (403), so nobody has compared the two.
- `light_solid.watch(solid)` wraps the shape functions, so the building script makes both versions of each piece in
  the same group, and `drop` and `lay` of the stages move both. A piece keeps its place on the picture in every stage.
- Pieces are baked far apart, so faces hidden in the finished mine are clean when the ruin shows them. The shade of
  pieces on each other is the vertex colour (`Tone`), made for each stage.
- Two materials, one picture set of 4096 px: `mine`, and `team` for the owner (shoes of the frames, rim of the cart).
  `team` is light grey paint times a colour factor: blue in the finished model, grey in the stages. The game sets it.
- Loose stones and gold use five sample stones each. The falling earth under the trough is still geometry (group
  `flow`); in the game it can become particles.
- Join the detailed pieces before a bake (`one_mesh`): with 800 loose pieces one picture took 19 minutes, joined 1.
- For the animation: groups in `build_mine.py` are the pieces; `lay` gives where each one lies in stages 1 and 2.

## Level 3 (T397)

The same scripts with `level-3` at the end; they run `build_level.py` and `stages_level.py` in place of `build_mine.py`.

```
blender -b --factory-startup -P make_mine.py -- <textures> <out> level-3          (also with shape, keep or pieces)
for p in tower gear heap yard; do blender -b --factory-startup -P make_high.py -- <textures> <high> $p level-3; done     (up to 3 GB each)
blender -b --factory-startup -P make_high.py -- <textures> <high> join level-3
python3 verify.py <out> level-3
draw_level.sh 3 <out> <high> <pictures> <textures> <idle.glb> <walk.glb>
```

| Model | Triangles (limit 15,000) |
|---|---|
| Finished | 14,980 |
| Stage 1, ruin | 13,283 |
| Stage 2, half restored | 12,114 |
| High detail, source only | 1,185,986 |

- The high detail model is again the solid of the approved sides: Tripo's site still refuses downloads here (403).
- The picture set is 4096 px as at level 1, on a larger mine: 107 px a metre in place of 153.
- Each post is two timbers in every stage, joined inside the middle deck, also in the finished light mine; the high detail
  one has whole posts, as the approved sides.
- To stay in the limit the drums have 36 sides (48 at level 1), the coil 12 (18), and the heap, the falling earth and the
  carts fewer loose stones: `light.STATE` and `light.RULES` in `make_mine.py`.
- The ruin reaches 12.6 m, a little over the 12 m of its place, as in the approved picture.

## Level 2 (T430)

The commands of level 3 with `level-2` (and `draw_level.sh 2`); `stages_level_2.py` takes it apart.

| Model | Triangles (limit 15,000) |
|---|---|
| Finished | 14,172 |
| Stage 1, ruin | 12,283 |
| Stage 2, half restored | 10,505 |
| High detail, source only | 914,414 |

- 124 px a metre on the 4096 px picture set. Drums of 40 sides, a coil of 14; loose stones between levels 1 and 3.
- The high detail model is the solid of the approved sides, as at the other levels: Tripo's site still answers 403 (2026-12-26).
- The posts are two timbers in every stage, joined inside the lower deck.

## The mine coming back (T359)

One number, progress 0 to 1, gives the place of every part, so the return stops anywhere and runs backwards. 0 is empty
ground, 0.30 the ruin, 0.56 the half restored mine, 1 the finished one: the approved pieces, checked corner by corner.
In the rules a razed mine is a ruin already, so there the return starts at 0.30; before it the ruin comes out of the ground.

| File | What it does |
|---|---|
| `make_mine.py ... pieces` | `pieces.npz`: every light piece and its place in each stage |
| `coming_back.py` | The hours (`RISE`, `WAY`), ways and turns of every part; numpy only |
| `make_coming_back.py`, `run_coming_back.sh <shade, glb, still, film or back> ...` | Shade, model, stills and films |
| `verify_coming_back.py <work> <out of make_mine.py>` | Checks, half a minute |

- `shade` first, then the rest. A film takes about ten minutes; four Blenders run at once. After a change of hours only,
  `shade` need not run again.
- Broken posts close: the fallen half finds its stump, and the whole post takes their place. What the ruin does not have
  comes out of the ground beside the tower (`buried`). The axle slides through frames and hubs from the front.
- The reel turns with the length of the rope (`spin`), when the bucket is caught and lifted.
- Loose stones differ from stage to stage: each gives way to the next at its own moment (`grow`, `fade`).
- The mine returns grey, without owner; the last second of the film shows it converted to blue.
- `gold-mine-coming-back.glb`: one bone for each part, the heap as shape keys, one clip of 1 s: time is progress.
- For the other mines: `coming_back.py` works on any `pieces.npz`; hours and names of the pieces are those of this mine.

### Level 3 (T407)

The same scripts with `level-3` at the end (`make_mine.py -- <textures> <work> level-3 pieces`, `run_coming_back.sh`, `verify_coming_back.py`).
`coming_back_level.py` has its sizes, hours and ways; the class `Return` of level 1 names them, and moves as before.

- Storey by storey: posts, the lowest deck, the middle one, the platform. Drums, coil and axle wait beside the tower as
  one spool until the platform stands.
- What leans together in the ruin comes up as one piece (`TOGETHER`). What would go through the tower sinks and comes up
  at its new place (`DIVE`); `ROUND` sends the others round it.
- The film is 30 s and 4 s more, 6:5, because the mine is tall. On a full `/tmp` set `TMPDIR` to a folder on the disk.
- 1,956 parts, 18,448 triangles at most at once, only while it comes back: moving pieces keep their hidden sides.

### Level 2 (T441)

The commands of level 3 with `level-2`; `coming_back_level_2.py` has its sizes, hours and ways, on the class of level 3.

- The halves of the broken deck and the timber across them come up as one piece, then part and close.
- The spool waits where the second cart will stand. The trough goes from the deck to the ground beside the heap when the
  front posts come, and up to the platform when it is there (`travel`).
- Boards that hang over the floor and are away in stage 2 go into the ground beside the tower (`SHED`).
- The film is 27 s and 4 s more, 3:2, the camera a little above that of the approved picture: the wheels fly over the frames.

## In Unreal (T384)

`unreal.json` has the shapes units walk round, the middle of the plot and the seconds of the return. How to import it
again: "Mines" in `unreal/NOTES.md`. Levels 2 (T447) and 3 (T417) have their own numbers in
`unreal-level-2.json` and `unreal-level-3.json`.
