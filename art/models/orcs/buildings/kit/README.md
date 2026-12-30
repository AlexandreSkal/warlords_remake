# Kit of the Orc buildings (T667)

Every building of the Orcs is a solid written by script from these pieces, so that its sides, stages, levels, light model and
work come from one place. No Tripo. First used by the Orchold, `../orchold.py`: copy how it does things.

| File | What it is |
|---|---|
| `textures.py` | One sheet of 4096 px with every material and drawing; the names in `REGIONS` are the materials |
| `kit.py` | The pieces: `log` (pointed, with rope), `rail`, `hides` over a surface, `rafter`, `straw_cone`, `heap` (mound), `stones`, `horn`, `antlers`, `skull`, `shield` (team colour), `opening`, `leaf` (door), and `box`, `beam`, `loft`, `turned` of the Humans |
| `shaped.py` | `shaped_wall` (brick on any plan, in courses, with holes for door and windows), `loop` of clay, torn `cloth`, `flat_stone`, `drop` (tusk), first used by `../shamans_hut.py` (T688). The horn also has a `blunt` tip |
| `make_skull.py`, `skull.npz` | The beast skull, adapted from `minotaurs/horned-skull model/staff@v001` |
| `site_orcs.py` | Scaffold of raw poles, crane, load and stock of an Orc building site, in place of those of the Humans |
| `check_scaffold.py` | Fails when the scaffold goes through posts, walls or roof; run it for every building. On level 5 only feet on the hides |
| `check_backs.py` | Fails when faces are seen from behind, where the game draws nothing (shields had no back). Takes `<light.npz>`; frayed strands have two faces and do not count |
| `designs.py`, `run.py` | Find `../<building>.py` with `make(level)`; run `work`, `show`, `film`, `export` of `art/models/humans/buildings/` with these materials |
| `prompts.md` | The prompts of the pictures |

Metres of the art, front to -Y, ground at 0; the match shows it at half size. A piece with `at` (0 to 1) says when it is built.
A piece that stays from one level to the next must be made with the same numbers: the work tells them apart by their shape.

```bash
M=~/Projects/warlords-media/art/orcs/buildings-kit; W=~/.cache/orc-building; K=art/models/orcs/buildings/kit
python3 $K/textures.py $M/img $W/tex
run="blender -b --factory-startup --python-exit-code 1 -P $K/run.py --"      # through agents/with-ram.py
$run work orchold 1 $W/out                                      # light model and work; levels 2 to 5: the climb from the level below
$run show $W/out/orchold-light.npz $W/tex $W/hub/orchold game front back eye body-front body-left body-back body-right
$run show $W/out/orchold-going-up.npz $W/tex $W/hub/orchold 0.3 eye:0.3 body-front:0.3
```

Among the views, `frame=x,y,metres` gives all sides one scale and one ground line, and `figure=<glb>,<height>,x,y` puts someone beside the
building to measure by. `sheet-front`, `sheet-corner` and `sheet-back` are for the sheets of the stages.

`b.scaffolds` (level 1) and `b.climb` (the climb to a higher level) are runs of scaffold: only where something changes, clear of posts and roof.

A design may lay out its stock itself: `b.stock_at` (x, y) and `b.stock_of = "loose bricks"` for a building of brick. `b.smoke_colour` with `b.smoke` gives coloured steam.

Phase `frame` is seen only during the work: what has to stay (poles under a roof) is `wall`.

Look at the straight sides (`body-*`) before a review: gaps between roof and wall only show there.
The Hub gets it with `art/concepts/orcs/buildings/publish.sh`.

Round houses (`round.py`, T684, first used by `../battleyard.py`): `round_wall` courses with a doorway, `straw_dome` shaggy tiers with red ropes, `hug=True` lays the tufts along a flat roof; `brownrope` is a thin brown rope (T688).
`knob` of bone, `log_end`, `daubed` brick smeared with clay, `turned_about` for a building that stands across its plot; show it with `turn=<degrees>`
among the views. New pictures: `redrope`, `daub`, in the room `darklog` gave up. Pieces a camera meets first are never dropped (`run.py`).
`publish.sh … stages` publishes only the two stages, for a building whose sides the owner approved already.
