# Dwarf Citadel, level 1 (T183)

Building steps 5 to 7. Metres, front -Y, up +Z, 14 m wide, ground at 0. Heavy
files are in the Hub (`model/*`, `animation/construction`), not in git.

| File | What it does |
|---|---|
| `shape.py` | Curves, bricks, domes, ring, roof, openings, torches and stores; the texture layout |
| `paint.py` | Composes the pictures from material scans: colour, normal, ORM, glow |
| `works.py` | The building site: every piece with its start, end and path |
| `render.py` | Material, preview ground, day and dusk light, cameras |
| `make_light.py` | Finished building: `citadel-light.glb`, `citadel-lights.json` |
| `make_site.py` | Stages 1 and 2, the building mesh, the film |
| `smiths.py` | The Dwarven Smiths at work in the film, a stand-in on the Runner's body until the Smith has his model |
| `verify.py` | Checks, plain Python |
| `bake.py`, `tripo_fit.py` | High Tripo model -> pictures; only the domes, ring and door are still used |

```
blender -b -P bake.py -- <high.glb> <roof.png> <timber.png> <baked> 4096
python3 -I paint.py <scans> <baked> <pictures>
blender -b -P make_light.py -- <pictures> <out>
blender -b --factory-startup -P smiths.py -- <dwarf-runner.blend> <dir with Idle, Run .glb> <Smith concept v003 character-front.png> <smiths.blend>
blender -b -P make_site.py -- stages <pictures> <out> <smiths.blend>
PART=1/4 blender -b -P make_site.py -- film <pictures> <frames> <smiths.blend>
python3 verify.py
```

| Model | v001 | now (limit 15,000) |
|---|---|---|
| Finished | 3,204 | 11,632 |
| Stage 1, with crane and stock | 3,532 | 4,416 |
| Stage 2, with crane, scaffolding and stock | 11,700 | 13,310 |
| Building mesh, all pieces | 23,456 | 31,210 (over the limit, see below) |

- Shape: the body is a wide cone, radius 5.4 m at the ground and 3.4 m under
  the ring (owner, 2026-12-23: the first one looked like a cylinder).
- Walls: each brick takes a real brick of the scan. The length of a course is
  fitted to its circle, so there is no seam. Some bricks stand out 2 to 5 cm.
- Tone: the vertex colour (`Tone`, `COLOR_0`) multiplies the picture: age of
  each brick, damp and moss at the foot, soot under the metal, dirt in corners.
- One material. The glow picture lights windows, slits, flames and embers;
  `citadel-lights.json` has the places for real lights. Flames are still
  shapes: in the game they need particles and flicker, the chimney smoke too.
- Scans: Poly Haven (polyhaven.com, CC0), 2k jpg `diff`, `nor_gl`, `disp`,
  `ao`, `rough`: `white_sandstone_bricks` (tinted), `sandstone_blocks_05`,
  `grey_stone_path`, `weathered_brown_planks`, `rough_wood`, `brown_mud`,
  `brown_mud_leaves_01`. Named `<asset>_<map>.jpg` in one folder, not in git.
- One number drives everything: progress 0..1. Stage 1 is 0.30, stage 2 is
  0.56. The site uses the bricks of the finished house. Work can stop or run
  backwards.
- `citadel-build.glb` has each piece's start and end in the second texture
  coordinate. In the game a material can hide a piece outside its hours; the
  wheel, the load and the domes also move. That part is not built yet.
- The ground in the pictures is only a preview. In the game the trodden earth
  round the house and the path are a decal.
- Only Dwarven Smiths build (owner, 2026-12-24). They hammer at stone blocks and
  timber, stir mortar and tread the crane wheel. When the Smith has his own
  model, `smiths.py` should load it instead of dressing the Runner.
- `shape.finished(1)` and `finished(2)` are the versions for farther away.

`blender -b --python-exit-code 1 --python faces.py` checks that every face the
game camera can see looks outwards. The game version is in `unreal/NOTES.md`,
"Buildings".

## High detail model of the fortress, stone by stone (T300, T310, T315, T317)

`fortress/`, replaces the Tripo models of the realistic Citadel: Tripo left the walls inside the yard
smooth twice (`model/body` v002 and a run from `views/body` v005).

| File | What it does |
|---|---|
| `high_shape.py` | Every stone, slate, plate, rib and rivet; sizes from `levels.py`; numpy only |
| `high_paint.py` | Pictures of each material from Poly Haven scans |
| `make_high.py` | One GLB, one object per material |
| `run_high.sh <scans> <work>` | The three above and the check pictures of `look.py` (about a minute) |
| `look_colors.py` | Colour of each material in the model against the four sides of the concept |
| `verify_high.py <views/body/vNNN> <work>/look` | Stone from foot to top on every round wall, faces, outline against the four sides |

Scans, 2k jpg, not in git (`https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/<asset>/<asset>_<map>_2k.jpg`,
saved as `<asset>_<map>.jpg`): `grey_stone_path`,
`weathered_brown_planks`, `brown_mud`, `brown_mud_leaves_01`. Stone and iron are made in `high_paint.py`.
Tones are stored divided by 1.3 (`BRIGHT`), the pictures are that much brighter.
Stones stay flush (owner, 2026-12-24): `GAP` and `JOINT` set the joints, `stain` the marks that run over the whole wall.
Stones as in the concept (owner, 2026-12-24, T315): low courses that rise and fall (`bed_lines`), worn corners, some
stones two courses high, thin pairs, big round stones at the foot, no scanned brick on them. Mean colours are at the
top of `high_paint.py`; change them, build, and compare with `look_colors.py`. The views show no fire, banners or
stock: for those look at `concept/character` v005.
Joints close in colour to the stones, and stones greyer than in the concept (owner, 2026-12-24, T317): `STONE`, `PALE` and
`MORTAR` in `high_paint.py`, the dark edge of a stone at the end of `stone` in `high_shape.py`.

## Light model and stages of the fortress (T318)

In `fortress/`, from the approved high model. 25 m wide, front -Y, one material, one picture set (4096 px).

| File | What it does |
|---|---|
| `light_shape.py` | Shapes, places on the picture, stages, crane, scaffolding, stock; numpy only |
| `light_bake.py` | High model -> `citadel_color`, `_normal`, `_orm`, `_glow`; about ten minutes and 4 GB, run it alone |
| `make_light.py` | One GLB: `light`, `stage-1` or `stage-2` |
| `run_light.sh <pictures> <work>` | Bake, the three models and check pictures; `SKIP_BAKE=1` when no chart changed |
| `verify_light.py`, `light_count.py` | Checks; triangles by part |
| `pictures.py` | Game camera, on grass, with Smiths for the size |

- Stage walls are the finished walls cut at a real course of stones (`CUT`, `high_shape.BEDS`): same points, same
  picture. The inner faces use the picture of the outer ones; the raw tops have their own stones (`wall tops`).
- Stones that the finished building hides behind a tower are made only for the bake (`high_shape.BURIED`), because the
  stages show them. The approved high model stays the same, bit by bit.
- Repeated parts (brackets, straps, beams, windows, four slate sides of twelve) share a place on the picture.
- Domes, straps and stones have their relief on the picture; frames, slate rows, beams, posts and gate bars are real shapes.
- `Tone` (vertex colour) holds the shade of the large shapes on each other; it multiplies the picture.
- `LIGHT_SIZE=2048` bakes a quick try.

## VA02 with real stone (T329)

The owner prefers the Tripo model `model/body` v002 to the one built stone by stone (2026-12-25): fewer bricks, moss,
soft colours. `fortress/stone_transfer.py <v002.glb> <out.glb> [<dir for check strips>]` fixes its smooth walls:

- Each round wall is rolled out flat (`BODIES`), and the smooth part (`LINE`, `FRAMES`) is filled with pieces of the
  good outer wall of the same model: colour, relief, roughness. Pieces join along the cheapest path between them.
- `SCALES` makes the stones larger; `worn` in `finish` fades the joints here and there; the foot takes the big stones.
- The points of the mesh move with the relief and the normal picture gives the rest. Same mesh, same places on the picture.
- Pictures: `look.py <out.glb> <dir> -90` (the gate of a Tripo model is at +X).

## Fire, banners, and the model of the game (T356)

`model/body` v008 is v007 with fire in the forge, three banners and the window over the door open. In `fortress/`:

| File | What it does |
|---|---|
| `dress.py -- <v007.glb> <pictures of high_paint.py> <out.glb>` | `BANNERS`, `TONGUES` (flames), coals, soot, the window |
| `light_body.py` | That model -> 13,600 triangles and one picture set: `mesh`, then `color`, `surface`, `NORMAL`, `AO` (may run together), then `join` |

- The light model is the high one with fewer points, not the one of T318. The points round the window over the door are
  kept (group `free`), or its frame breaks. A column at the right of the picture (`AREA`) is for cloth, fire and bands.
- Into the game: `unreal/scripts/blender/export_fortress.py`, "Buildings: the Dwarf Citadel" in `unreal/NOTES.md`.
- Stages v004 and `animation/construction` v007 in the Hub still show the look of v006; the work in the game does not.

## The fortress going up (T350)

In `fortress/`. One number, progress 0 to 1, gives the place of every piece, so the work stops anywhere and runs
backwards. Stage 1 is 0.30, stage 2 is 0.56, as before; both are the approved stages, checked piece by piece.

| File | What it does |
|---|---|
| `going_up.py` | Every piece with start, end, path; the crane; numpy only |
| `make_going_up.py` | Shade, GLB, stills, films, and the Smiths (`MEN`: ways and jobs) |
| `run_going_up.sh <mesh, glb, still, film or back> ...` | Runs it; `film` is the whole work, `back` stops and takes it down again |
| `verify_going_up.py` | Empty at 0, the stages, the light model at 1, no stone before the one under it |

- `mesh` first (a minute), then the others from its `.npz`. After a change of hours only: `KEEP_SHADE=1`. A film takes
  about five minutes. Pictures: `tex` of `run_light.sh`; ground: `ground_*.jpg` as for `pictures.py`.
- Walls: blocks of two courses, on the faces of the finished walls. Domes go up plate by plate from the rim, so nothing
  flies; the dome that waits on its cradle is taken there in plates. The crane turns, lifts one stone a cycle (`crane`).
- `citadel-going-up.glb` (about 38,400 triangles, only while it is built) carries the hours: UV2 start and end, UV3 and
  UV4 path and duration, alpha of the colour the kind; numbers of the crane in the `.json`. Unreal needs a new rule for the
  kinds `jib`, `rope`, `load` and `stone`, and both sides of the faces drawn, since the domes are seen from inside.
- The Smiths use their approved clips and are only in the film: the owner's rule is that the builder disappears (T217).
- If the light model is made again from `model/body` v007, run `mesh`, `film` and `back` again.
