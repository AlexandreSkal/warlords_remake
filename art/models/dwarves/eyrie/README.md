# Dwarf Eyrie, high detail and light models of its three levels (T451)

Building steps 5 and 6, and the 3D of levels 2 and 3. Metres, front -Y, up +Z, ground 0. Heavy files are in the Hub
(`model/*` of `dwarves/eyrie`), not in git. Made as the Foundry (`../foundry/`), whose flat sheets of rock are used here;
the timber twins are the Armory's and the Tower's.

| File | What it does |
|---|---|
| `solid.sh` | The approved solids of the three levels (`art/concepts/dwarves/eyrie/character/eyrie.py`), kept in `~/.cache/warlords-eyrie`; the other scripts call it |
| `pieces.py` | A light twin of every shape of a level; level 1 also with its two stages (`stages/stages.py` of the concept) |
| `rocks.json` | The light rocks, in flat sheets. Keep it: made again they come out a hair different and no longer fit the models in the Hub. Levels 2 and 3 share theirs |
| `make_light.py`, `run_light.sh` | The light model of a level, one picture set (4096 px); level 1 with its two building stages |
| `make_high.py`, `run_high.sh` | The same solid with fewer points, its materials baked |
| `verify.py` | Checks, plain Python; from level 2 on also against the level below |
| `look.py`, `run_look.sh`, `compose.py` | Pictures with the light and angles of the approved ones, and the sheets of the Hub |

```
blender -b --factory-startup --python-exit-code 1 -P make_light.py -- <light> <level> shape     only counts triangles
./run_light.sh <light> <level> [pixels]        1024 px for a try
./run_high.sh <high> <level> [pixels]
python3 verify.py <light> <level>
./run_look.sh <light> <high> <pictures> ~/Projects/warlords-media <level> && python3 compose.py <pictures> <out>
```

| Model | Triangles (limit 15,000) | High detail, source only |
|---|---|---|
| Level 1 | 11,317 | 783,105 |
| Stage 1, foundation, with crane and stock | 12,135 | |
| Stage 2, half built, with scaffolding, crane and stock | 14,053 | |
| Level 2 | 9,980 | 953,749 |
| Level 3 | 13,215 | 1,451,665 |

- The high detail model is the solid the approved sides were rendered from, not Tripo's: its file server still refuses
  downloads from this machine (403, tried again on 2026-12-26 with an old export), as for the other buildings of this style,
  so nothing new was generated there and no credit was spent. Its straws and roots carry their colour on their points.
- Nothing is cut for the stages: as approved, the foundation is the whole crag. Every corner of rock and stones is that of
  the finished building, at the same place of the picture.
- From level 1 to 2 the four stones stay and the first nest goes up 1.6 m with its eggs; the crag is a new one, as approved.
  From 2 to 3 everything stays; what hood, ledge and second nest hide is left out.
- Objects: `wall` (the building), and in the stages `works` (scaffolding, props), `crane`, `stock`. The eggs that wait in
  trays in stage 2 are those of the nest, moved.
- Two materials, one picture set for each level: `eyrie`, and `team` for the stripe round the stones, blue on the picture.
- Faces of rock that no stage shows have no place on the picture, so an animation cannot uncover them: rock under the first
  nest is there (stage 1 shows it), rock inside the crag is not.
- `open` in `pieces.py`: faces deep in a nest, which the search for hidden faces would wrongly drop.
- Rays that start inside a straw find its back; `make_light.py` makes the relief flat there, or it bakes black.
- Rays miss a thin root here and there and the bake fills the spot with rock or egg: `mend_roots` gives it the colour of the strand.
- A bake needs 5 to 6 GB and 3 to 5 minutes. Run one level at a time when others use the PC.
- Known: straws and thin roots are only on the picture, so the outline of the nest is smooth, and up close the ring shows its flat faces.
- Level 3: at the back the hood passes the plot by 1.3 m, from about 3 m up, as in the approved sides. To settle in the game step.

## Going up, and raised to levels 2 and 3 (T456)

One number, progress 0 to 1, gives the place of every piece, so the work stops at any moment and runs backwards.

| Film | Seconds | Triangles in the file | Most at once |
|---|---|---|---|
| `animation/construction` | 52 | 74,361 | 17,006 |
| `animation/level-2-upgrade` | 32 | 49,497 | 18,572 |
| `animation/level-3-upgrade` | 38 | 56,236 | 19,277 |

```sh
# <work> with room for 3 GB; <light>: models and pictures of run_light.sh; <clips>: animation folder of the Dwarven Smith
blender -b --factory-startup -P make_light.py -- <work> <level> places   # then align_places.py <work>/places-N.pickle <light> <level>, once
blender -b --factory-startup -P empty_ground.py -- <work>/ground before|site|after
python3 verify_going_up.py <level> <work> <light> [<glb>]
./run_going_up.sh mesh <level> <work>
./run_going_up.sh glb|film|back <level> <work> <light> <work>/ground <clips>     # AT=".30,.56" ... still
```

- `work.py`: what the three share. `Rock` grows through a list of shapes, `wind` lays a nest in layers, `Hook` is the crane.
  `going_up.py`: level 1. `upgrades.py`: levels 2 and 3 and their Smiths. `smiths.py`: the Smiths of level 1, how they move.
- Level 1: the approved stages stand at 0.30 and 0.56. The wood of the crane keeps the picture of stage 1; stage 2 took it
  from other places of the same picture, which does not show.
- Level 2: the nest with its eggs is carried by two beams between two frames and goes up 1.6 m in four hops, while the new
  crag grows under it; then the old crag is worked into the new one, sector by sector. Three of the four boulders roll to
  their new places, one is broken up.
- Level 3: the crane stands on the right with its mast 1.5 m taller. The hood grows behind the nest, the ledge out of the
  crag on props; there the second nest is wound and gets five eggs. While slabs go to the hood, the top of the crane
  leaves the picture for a moment.
- Pressed rock folds over under an overhang. Where the game camera would then see the back of a face it gets a second side
  for that time (`Rock.backs`); `verify_going_up.py` looks for holes at 48 moments.
- The limit of 15,000 triangles is for the standing models. During the work more are there, as for the Citadel (up to 24,000).
- In Unreal (T467): `site_move.py` is this movement as shader code, `verify_site_move.py <npz>` compares the two; the export is
  `unreal/scripts/blender/export_eyrie.py`.
