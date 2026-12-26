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

## Level 3 (T395)

The same scripts with `level-3` at the end; they run `build_level.py` and `stages_level.py` in place of `character.py` alone.

```
blender -b --factory-startup -P make_mine.py -- <out> level-3          (also with shape, keep or pieces)
for p in pyramid works front; do blender -b --factory-startup -P make_high.py -- <high> $p level-3; done     (one at a time: up to 4 GB each)
blender -b --factory-startup -P make_high.py -- <high> join level-3
python3 verify.py <out> level-3
draw_level.sh 3 <out> <high> <pictures> <dwarf Idle.glb>
```

| Model | Triangles (limit 15,000) |
|---|---|
| Finished | 14,194 |
| Stage 1, ruin | 14,907 |
| Stage 2, half restored | 11,119 |
| High detail, source only | 436,502 |

- Three carts, two hoods and a second crucible: round things have fewer sides than at level 1 (`around`), a stone of ore
  10 points in place of 12, and the ruin leaves out its smallest crumbs. The rivets of the hoods have no light piece.
- The hoods keep rows of points between foot and mouth, so that the ruin can beat them in.
- The flames are not in any model: they are an effect of the game, over the chimney, in both hoods and on both tubs (places
  and sizes in `look.py`, `fire`). The embers in the chimney and the metal in the tubs glow in the model.
- The core of rubble is baked from its light twin, cut fine (`draped`): the steps of level 3 fold the detailed one.

## Level 2 (T446)

The commands of level 3 with `level-2` at the end; `draw_level.sh 2 ...`.

| Model | Triangles (limit 15,000) |
|---|---|
| Finished | 12,217 |
| Stage 1, ruin | 14,884 |
| Stage 2, half restored | 9,999 |
| High detail, source only | 381,054 |

- Low, wide hoods, two carts, no bench and an empty track; everything else follows level 3. The flames are left out here too.

## The mine coming back (T365)

One number, progress 0 to 1, gives the place of every part, so the return stops anywhere and runs backwards. 0 is empty
ground, 0.30 the ruin, 0.56 the half restored mine, 1 the finished one: the approved pieces, checked corner by corner.
In the rules a razed mine is a ruin already, so there the return starts at 0.30; before it the ruin comes out of the ground.

| File | What it does |
|---|---|
| `make_mine.py -- <work> pieces` | `pieces.npz`: every light piece, with all its sides, and its place in each stage |
| `coming_back.py` | The hours (`WAY`, `when`), ways and turns of every part; numpy only, on the engine of `../gold-mine/coming_back.py` |
| `make_coming_back.py`, `run_coming_back.sh <shade, glb, still, film or back> ...` | Shade, model, stills and films |
| `verify_coming_back.py <work> <out of make_mine.py>` | Checks, a quarter of a minute |

- `shade` first, then the rest; again after any change in `coming_back.py`, because the list of parts may change.
- Bricks return course by course, round the corners. Those the ruin does not have come out of the ground beside the mine
  (`GROUND`), with bits of earth; those the next stage does not have sink and come again.
- What changes its shape is a `Skin`: the rubble inside the walls, the dark core behind the joints, and the vat, which
  closes again. In the GLB they are shape keys, one mesh each.
- The spilt metal draws back into the tub, a crust forms, and the glow opens it from the middle. The roller turns with
  the length of the rope (`spin`).
- Sides that no stage shows have no place of their own on the picture: they borrow that of the most alike side.
- Ore, rocks and the lumps on the hoist are turned as in the finished mine in every stage. `character.py` lays fallen
  pieces up to 8 mm elsewhere in each run, so the return may differ that much from the approved stages.
- The mine returns grey, without owner; the last second of the film shows it converted to blue.
- `ore-mine-coming-back.glb`: one bone for each part, one clip of 1 s: time is progress.

### Level 3 (T398)

The same scripts with `level-3` at the end (`make_mine.py -- <work> level-3 pieces`, `run_coming_back.sh`, `verify_coming_back.py`).
`coming_back_level.py` has the hours of level 3 and what it has more; walls, core, vat, hoist and gate use the code of level 1.

- A beaten hood is a rigid part and a `Skin` at once: it flies while its dents spring out. In the GLB its mesh has shape
  keys and a node that moves.
- The heap of the left cart jumps into the middle one. The right cart, on its back, sinks and comes back out of the
  ground, because blocks wait on its place in the half restored mine.
- The embers grow over the hole of the chimney before the rubble under it goes.
- The flames are only in the film (`FLAMES`), lit after the last piece; the GLB has none, as the light model.
- `pieces` packs the picture again. `verify_coming_back.py` checks its places against the approved models; if they
  differ one day, take the places from the models as `art/models/dwarves/armory/align_places.py` does.
- The tufts of the field are joined for the film (`gather`): a frame took over a minute on the busy machine, now under a second.
  On a busy machine give `OMP_NUM_THREADS=1` and `JOBS=2`.

### Level 2 (T454)

The same scripts with `level-2` at the end. `coming_back_level_2.py` stands on the class of level 3 and changes only what differs:
free ground, places of the flames, and the carts. The left cart keeps a layer of its own heap; the right one sinks, and
comes back when the blocks on its place are gone. Fallen pieces of the ruin may differ between two runs of `pieces`: if
`verify_coming_back.py` finds a brick just over 12 mm off, run `pieces` again.

## In Unreal (T381)

`unreal.json` tells what the export needs besides the art: simple shapes, lamp, seconds of the return. How to make it:
"Mines" in `unreal/NOTES.md`.
Levels 2 (T461) and 3 (T410) have their own numbers in `unreal-level-2.json` and `unreal-level-3.json`, with the flames
(`fires`) that the models leave out.
