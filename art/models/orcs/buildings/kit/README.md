# Kit of the Orc buildings (T667)

Every building of the Orcs is a solid written by script from these pieces, so that its sides, stages, levels, light model and
work come from one place. No Tripo. First used by the Orchold, `../orchold.py`; an open building of logs: `../goblin_tower.py`.

| File | What it is |
|---|---|
| `textures.py` | One sheet of 4096 px with every material and drawing; the names in `REGIONS` are the materials |
| `kit.py` | The pieces: `log` (pointed, with rope), `rail`, `hides` over a surface, `rafter`, `straw_cone`, `heap` (mound), `stones`, `horn` (`root` closes one that lies about), `chain`, `antlers`, `skull`, `shield` (team colour), `opening`, `leaf` (door), and `box`, `beam`, `loft`, `turned` of the Humans |
| `shaped.py` | `shaped_wall` (brick on any plan, in courses, with holes for door and windows), `loop` of clay, torn `cloth`, `flat_stone`, `drop` (tusk), first used by `../shamans_hut.py` (T688). The horn also has a `blunt` tip |
| `make_ogre_skull.py`, `ogre_skull.npz` | The man-like skull of an ogre with embers in its eyes, `b.skull(..., ogre=True, lit=False)` without them (Totem, T691); its GLB of Tripo: `warlords-media/art/orcs/totem/work/skull/` |
| `make_skull.py`, `skull.npz` | The beast skull, adapted from `minotaurs/horned-skull model/staff@v001` |
| `make_mudfold.py` | The wall picture `mudfold` (folds of mud, lime at the foot) out of the approved sides of the Hovel (T689): the way to keep the detail of a drawing that a material does not have |
| `site_orcs.py` | Scaffold of raw poles, crane, load and stock of an Orc building site, in place of those of the Humans |
| `check_scaffold.py` | Fails when the scaffold goes through posts, walls or roof; run it for every building. On level 5 only feet on the hides |
| `check_backs.py` | Fails when faces are seen from behind, where the game draws nothing (shields had no back). Takes `<light.npz>`; frayed strands have two faces and do not count |
| `designs.py`, `run.py` | Find `../<building>.py` with `make(level)`; run `work`, `show`, `film`, `export` of `art/models/humans/buildings/` with these materials |
| `ruin.py` | `run.py -- ruin <building> <level> <work> [<SourceArt>]`: what is left of a building that makes its own ruin with `ruin(level)`; for one that is open above, where `make_rubble.py` leaves loose shards (Beast Pit, Prison) |
| `prompts.md` | The prompts of the pictures |

Metres of the art, front to -Y, ground at 0; the match shows it at half size. A piece with `at` (0 to 1) says when it is built.
`b.dye = {"share": …, "pure": …}` of a design makes the colour of the side stronger in Unreal only, for parts that `tint` darkens or that lie in the shade (Beast Pit).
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

A design may also set `b.crane` (place, hook, height, where its eight loads are set down, `cargo` "logs"; a load of `cargo` may be a function `(b, foot, hook)` that draws a part of the building itself, `sling` the length of its ropes, `down` when the crane is taken away: `../totem.py`), `b.stock` (its own stock in front) and
`b.while_working` (pieces that are there only during the work): `../goblin_tower.py` does (T686). `oldshield1`, `oldshield2`: worn shields without the sign.

For a building of brick: `b.stock_at` (x, y) and `b.stock_of = "loose bricks"`. `b.smoke_colour` with `b.smoke` gives coloured steam.

For a building that changes the site (T685, `../beast_pit.py`): `b.decks` the hours of the scaffold's decks, `b.leave` when it goes (pieces after it may
stand in its place), `b.goods` the third heap of the stock (`horns`). `tint` and `stay` of a face shade one piece of a material.

Phase `frame` is seen only during the work: what has to stay (poles under a roof) is `wall`.

Look at the straight sides (`body-*`) before a review: gaps between roof and wall only show there.
The Hub gets it with `art/concepts/orcs/buildings/publish.sh`.

Round houses (`round.py`, T684, first used by `../battleyard.py`): `round_wall` courses with a doorway, `edge_bricks` steps on a wall left half built, `pierce` a real opening for a window, `straw_dome` shaggy tiers with red ropes; `brownrope` is a thin brown rope (T688).
`knob` of bone, `log_end`, `daubed` brick smeared with clay, `turned_about` for a building that stands across its plot; show it with `turn=<degrees>`
among the views. New pictures: `redrope`, `daub`, in the room `darklog` gave up. Pieces a camera meets first are never dropped (`run.py`).
`publish.sh … stages` publishes only the two stages, for a building whose sides the owner approved already.

The Prison (`../prison.py`, T687) has pieces others may want: `cage`, `link` and `hoop` (chains), `strap` and `rivet` (riveted iron), `ring` (a
swollen collar of clay), `skin` and `wall` (uneven round wall with openings); pictures `mudwall`, `mud`, `oldiron`. A design may also set:
`b.moments` (the two stages of the export), `b.crane` (its `cargo` may change with the hour), `b.stock`, and on a piece `way`: where it comes from; (0, 0, 0): it is simply there.

One sheet of pictures for all: a building in the game keeps the places of `REGIONS` it was exported with. After a material moves or shrinks there,
export and import every Orc building of the game again. The Beast Pit has large faces in `earth` (its floor), `clay`, `mound` and `stone`.
`check_backs.py -- <going-up.npz>@0.3` looks for holes in the half built walls; crane and scaffold alone give about 130 rays.

The Hovel (`../hovel.py`, T689): `straw` lays about 1,000 thin tufts pointed at both ends over the tiers of `straw_dome`, finer than its own; `slab`
makes a ring of flat field stones. `cargo` "straw" of `b.crane` and `sheaf` in `site_orcs.py` are bundles of straw. The camera of the match stands 45 degrees
round a building that is not turned: among the views `camera=45` shows it so, and a design turned by 45 shows its front there.

The Orc Tower (`../orc_tower.py`, T690) has `window` and `door` of timber set in a round wall, `floor` round with a hatch and `horn` on a stub.
`shaped_wall` takes a list of heights as `rows`, and `upright=True` for openings that stand over each other. New pictures, all from `clodwall.png`, which is
cut out of the approved back view of the tower: `redwall`, `footwall` (dirty, red again at 1.8 m) and `bluewall` (from 1.2 to 3.0 m under a worn coat in the
colour of the side), 3.6 m wide. They stand in the room `terrace` and `skull` gave up: only the Orchold uses those two, and it is not in the game yet:
same scale, half the pixels. A beam of `darklog` needs its picture turned (`lengthwise`), or the grain runs across it.
`thatch(b, place, slope, count, edge, at)` of `round.py` (T688) covers any round roof with thin golden straw, material `thatch`; under it `straw_dome(…, mat="thatch", tufts=False)`.
First used by `../shamans_hut.py`, which also closes the straw round a horn that stands beside the middle.
