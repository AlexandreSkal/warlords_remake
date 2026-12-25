# Dwarf Armory, high detail, light model and stages (T387)

Building steps 5 and 6. Metres, front -Y, up +Z, ground 0. Heavy files are in the Hub (`model/*`), not in git.
Made as the Tower (`../tower-dwarf/`), whose `baking.py` and twins of timber, ropes and heaps are used here.

| File | What it does |
|---|---|
| `pieces.py` | Runs the solid of the approved views (`art/concepts/dwarves/armory/stages/stages.py`) once and makes a light twin of every shape, in the three stages |
| `make_light.py`, `run_light.sh` | The finished building and the two stages, one picture set (4096 px) |
| `make_high.py`, `run_high.sh` | The same solid with its materials baked: `armory-high.glb` |
| `verify.py` | Checks of the light models, plain Python |
| `look.py`, `run_look.sh`, `compose.py` | Pictures with the light and angles of the approved ones, and the sheets of the Hub |

```
blender -b --factory-startup --python-exit-code 1 -P make_light.py -- <light> shape     only counts triangles, under a minute
./run_light.sh <light> [pixels] [together]      1024 px for a try; `together` is faster but needs about 9 GB
./run_high.sh <high> [pixels] [together]
python3 verify.py <light>
./run_look.sh <light> <high> <pictures> ~/Projects/warlords-media && python3 compose.py <pictures> <out>
```

| Model | Triangles (limit 15,000) |
|---|---|
| Finished | 10,480 |
| Stage 1, foundation, with crane and stock | 4,987 |
| Stage 2, half built, with scaffolding, crane and stock | 12,769 |
| High detail, source only | 641,738 |

- The high detail model is the solid the approved sides were rendered from, not Tripo's: its file server still refuses
  downloads from this machine (403, tried again on 2026-12-25 with an old export), as for the Tower and the mines, so
  nothing new was generated there and no credit was spent.
- A wall under work is the finished wall cut at a height: it lies on the same surface and shows the same place of the
  picture (`verify.py` measures both). What the cut opens (top, inside, arch) has places of its own.
- Objects of a stage: `wall` (the building), `works` (scaffolding, moulds, shutters), `crane`, `stock`; the finished one has
  `wall` and `racks`, the two weapon racks, loose props that can be left out. Dome, iron balls and the door that wait on the
  ground in stage 2 are the pieces of the finished building, moved.
- Two materials, one picture set: `armory`, and `team` for the blocks of the door frame. They are blue on the picture, as
  approved; the game has to dye the blue in `team` for other sides. The foundation has no `team` yet.
- Opposite pillars, turrets and buttresses share their place on the picture; neighbours differ.
- The shade of pieces on each other is the vertex colour (`Tone`), made for each stage.
- `CLAYS` in `pieces.py` darkens the clays, as `CLAY` does for the Tower: light and high models are
  within 4% of the approved sides.
- For the animation: `pieces.load()` gives every piece with its part, group and place in each stage, and
  `make_light.py -- <out> places` writes them with their place on the picture.

## The armory going up (T394)

One number, progress 0 to 1, gives the place of every piece, so the work stops anywhere and runs backwards. Stage 1 is
0.30 and stage 2 is 0.56, as in the Tower and the Citadel; both are the approved stages, checked corner by corner.

| File | What it does |
|---|---|
| `make_light.py -- <work> places` | `places.pickle`: every piece (half a minute) |
| `align_places.py <places.pickle> <light>` | Puts the pieces where the approved models have them on the picture: Blender packs it differently at every run. Always after `places` |
| `going_up.py` | Every piece with start, end and path; the crane; numpy only |
| `empty_ground.py`, `<work> before`, `site` or `after` | The meadow of the approved pictures, empty, for the film (Cycles, 2 to 4 minutes each) |
| `make_going_up.py` | Shade, GLB, stills, films, and the Smiths (`MEN`: ways and jobs) |
| `run_going_up.sh <mesh, glb, still, film or back> ...` | Runs it; `film` is the whole work, `back` stops and takes it down again |
| `verify_going_up.py <places.pickle> <light> [glb]` | Empty at 0, the stages, the light model at 1, no jumps, the load over everything under it |

- `<light>` holds the three approved GLB files; the pictures `armory_{color,orm,normal}.png` are those of `run_light.sh`.
- Clay: a cell of wall grows out of the one below, on the faces of the finished building; pillars, buttresses and turrets
  rise in closed layers. When a wall is complete the finished piece takes its place, on the same surface.
- Moulds and shutters climb by copies, each coming from the place of the one before. So only wheel, jib and load need
  curves, and the game needs fewer kinds than for the Tower.
- Nothing flies: dome in 24 plates, iron balls in 12, after they waited on the ground. The last load of the crane is a stack
  of plates of the dome. The turret on the crane's side gets its last layers when that load is in.
- New against the approved stages, only after 0.56: two more platforms, also over the gate, ladders, a mast 1.5 m higher,
  and the smaller balls of the turrets on the cradles that those of the pillars left.
- `armory-going-up.glb`: 80,043 triangles, 25,768 at most at once, only while it is built. Hours and paths as in the
  Tower's (UV2 to UV5); kinds: 1 wheel, 2 jib, 3 load. The `.json` has their movement for 961 steps.
- The Smiths use their approved clips and are only in the film: in the game the builder disappears (T217). The change of
  the meadow (trodden, then green again) is only in the film too.

## In Unreal (T402)

`site_move.py` is the movement of `going_up.py` as shader code; `python3 verify_site_move.py <armory-going-up.npz>` compiles
it and compares every corner over 300 moments (0.41 mm at worst). The rest is in `unreal/NOTES.md`, "Another building".
