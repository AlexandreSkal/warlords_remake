# Kit of the High Elf buildings (T704)

Every building of the High Elves is a solid written by script, without Tripo. The work, pictures, films and exports are those of the Humans
(`art/models/humans/buildings/`), run through `run.py` with the materials and pieces of this folder, as the Orcs do it.
The towers, the range and the tree are the base of the Wood and Dark Elves (`content/art/shared-parts.json`): change `textures.py`, keep the shapes.

| File | What it is |
|---|---|
| `textures.py` | One sheet of 4096 px with every material and drawing; the names in `REGIONS` are the materials. Photographs: Poly Haven (CC0), in `warlords-media/high-elves/t704/img` |
| `kit.py` | The pieces: `courses` (a wall on any plan, `circle` or `lobes`), `hoop`, `disc`, `crown` (golden battlements with balls), `arch` and `opening` (pointed), `pier`, `tiled` (roof with cap and `spire`), `rampart` (low wall along a path), `tube`, `torus`, `ball`, `pearls`, `claws`, `crescent`, `leaves`, and all pieces of the Humans |
| `designs.py`, `run.py` | Find `../<building>.py` with `make(level)`; run `work`, `show`, `film`, `export` |

Metres of the art, front to -Y, ground at 0; the match shows it at half size. What stays from one level of the White Tower to the next is made with the same numbers.

A design sets `b.rounds` (scaffold round a tower: x, y, radius, height, and from which height) or `b.scaffolds` (round a box), `b.climb_rounds` for a higher level,
`b.way_in` (below this height the scaffold leaves the front free), `b.crane` and, on the levels, `b.crane_top` (the highest place the crane reaches).
`turned(..., lids=False)` leaves both ends open, for a rim with water in it.

```bash
W=~/.cache/elf-building; K=art/models/high-elves/buildings/kit
python3 $K/textures.py ~/Projects/warlords-media/high-elves/t704/img $W/tex
run="blender -b --factory-startup --python-exit-code 1 -P $K/run.py --"      # through agents/with-ram.py, 2 GB each
$run work white-tower 1 $W/out                                  # levels 2 to 5: the climb from the level below
$run show $W/out/white-tower-light.npz $W/tex $W/hub/white-tower game front back body-front sheet-corner
$run export glb white-tower 1 $W/out $W/tex $W/glb/white-tower
$run film $W/out/white-tower-going-up.npz $W/tex $W/film/white-tower 150
art/concepts/high-elves/buildings/publish.sh white-tower "White Tower" $W models 1 2 3 4 5     # then films
```

The wall is not here: `art/models/common/walls/elf.py`, published by `art/concepts/high-elves/walls/publish.sh`.
