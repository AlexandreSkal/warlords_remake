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
