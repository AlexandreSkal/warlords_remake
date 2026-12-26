# Dwarf Workshop: what the WBC2 original shows (BPWS)

Sources, decoded with `reverse-engineering/scripts/rle_sprite.py` (`make_original.py` enlarges
them): `BPWS.RLE` (finished, 116 x 172 without its shadow), `BPWSz.RLE` (three construction stages),
`BPWSi.RLE` (portrait, without the team colour). One view only. **There is no picture of the back.**
The Workshop has no levels; it researches Fletcher and Bowyer for the crossbow and trains nobody.

Plan, read from the sprite and the first construction stage: a round drum. The door looks to the
lower right of the picture, the window to the lower left. One chimney stands straight behind the
door (upper left of the picture), the other on the right side (upper right).

The art keeps that pose: its front is the corner between window and door. Seen from the door side,
as the Armory is, the window would be hidden and one chimney would stand behind the dome.

Metres are ours, at the scale of the Armory sprite: drum 6.5 m wide at the foot, top of the dome
7.1 m, chimneys 9.1 m (more than six dwarves of 1.40 m). All inside the 5 x 4 cells (10 x 8 m).

**ID** marks the details that identify it.

| # | Part | Shape | Colour and material | Place and size |
|---|---|---|---|---|
| 1 | **ID** Two chimneys | Round straight pipes, same thickness all the way up | Dark grey-blue iron, vertical shine, a little brown rust | Outside the drum, touching it, from the ground up; 1.6 m wide, 9.1 m high, 2 m above the dome |
| 2 | Chimney caps | Smooth round end, like a thumb | As 1, white shine and a brown rust spot | On each chimney |
| 3 | Chimney mouths | Round dark opening with a short thick lip, on the side of the cap | Iron, black inside | One on each cap, turned towards the dome; clear on the right one, a guess on the left one |
| 4 | **ID** Team bands | Broad smooth ring standing out a little | **Team colour** | One on each chimney, just under the cap; 0.4 m high |
| 5 | **ID** Rivets | Small round heads in upright rows, evenly spaced; one row right above and one right below each band | Pale, almost pinkish iron | All over both chimneys, none on the caps |
| 6 | **ID** Great dome | Half ball, smooth, no ribs, plates or spike, made of **two curved iron shells** | Dark polished iron, one large white shine and orange-brown rust low on the front shell; the back shell is darker | Covers the drum inside the rim; 5.4 m wide, 2.7 m high |
| 7 | **ID** Slit | Open strip between the two shells, same width all along, slightly curved to the eye | Through it: the brown clay of the inside wall, lit | From the rim above the window up over the top; 0.85 m wide |
| 8 | Smoke hole | Round hole, half of it cut out of each shell | Black | At the very top, where the slit crosses; 1.7 m wide |
| 9 | **ID** Rim | Thick smooth round roll, like a rope of clay | Light orange tan, lighter than the wall | Top edge of the wall, all around; 0.55 m thick, at 4.4 m |
| 10 | Drum | Round upright wall | Ochre-brown clay in fine, wavy, nearly level layers; no blocks | 5.8 m wide, from 1.1 to 4.2 m |
| 11 | **ID** Window | Wide and low: flat sill, upright sides, flat arch; open, no glass, bars or shutter | Black and brown inside | Middle of the wall to the left; 2.8 m wide and 1.6 m high with its frame |
| 12 | Window frame | About 16 rough blocks, on all four sides | Pale cream stone, dark joints | Around 11, standing out |
| 13 | Wood shavings | Curly pile | Brown | Seen through the window, on the floor inside |
| 14 | **ID** Door frame | About 13 rough blocks: two upright sides, broad flat arch; no sill | Pale cream stone as 12, **not** team colour | On the wall to the right, almost as high as the rim; 3.4 m wide, 3.1 m high |
| 15 | Door | Wide closed double door of upright planks with black gaps | Very dark brown wood | In 14 |
| 16 | Two skulls | Small skulls side by side, with jaw, like door knockers | Pale bone | Upper middle of the door, one on each leaf |
| 17 | Ramp | Broad steep slab with four or five soft worn steps, like waves; solid sides | Pale sand, the brightest large surface | From the door down to the ground; 2.5 m wide, 1.1 m high, 1.7 m long |
| 18 | Upper step of the foot | Thick round roll, as 9 | Orange tan as 9 | All around the drum at 0.8 m |
| 19 | Lower step of the foot | Low upright ring with a rough, slightly chipped edge | Paler, greyer tan | All around on the ground; 6.5 m wide, 0.55 m high |
| 20 | **ID** Three racks | Two low rails, one high rail, six or seven thin upright shafts | Brown wood; dark blue-grey heads with barbs above the high rail | One before the wall between window and door; one along the left side of the ramp, seen from its end; one to the right of the ramp; 1.25 m wide, 2.3 m high |

What identifies it, first to last: the **two riveted iron chimneys** with their **band in the team
colour**; the **open iron dome of two shells**, with the slit; the clay drum between two **thick
round rims**; the **wide window** and the door in pale stone blocks; the pale ramp and the **racks**.

Not there: banner, flag, anvil, smoke, fire, tiles, visible bricks, small almond windows, crates.

Guesses: the back (plain wall, both chimneys, no door, window or rack); the slit runs down to the rim
on the far side too; 8 is read from a black patch on top and a round bite in the front shell; 16 is
read as skulls, like those of the Armory; the shafts of 20 may be spears, arrows or bolts: the heads are 2
pixels wide; 13 is read with the help of the construction stages.

## How the options were made (T416)

`make_option.sh` draws an option with Codex from `option-prompt.txt` + `option-<a|b|c>.txt`;
`fix_option.sh` corrected single parts of A and B (`fix-prompt.txt` + `option-<a|b>-fix.txt`). Use a work
folder on the disk: `/tmp` is small and shared by every session.

## Sides and stages (T429)

`stages/stages.py` takes the solid of VA02 apart; `stages/render_all.sh` renders everything and runs
`check_sides.py`. What is under work is the finished surface cut at a height, so nothing moves.

| Stage | There | WBC2 (`BPWSz.RLE`) |
|---|---|---|
| 1, foundation | Both parts of the foot, ramp, hollow drum up to 2.3 m with the door and the window sill begun, two shutters, stumps of the chimneys (1.5 m), gangway over the drum, shavings and blocks on its floor | First stage; there the stumps are closed |
| 2, half built | Whole drum with its upper rim, door and window open on their centring, chimneys open at 6 m, two trestles with a gangway, a ladder outside and one inside | Second stage; there the lower chimneys already have their caps |

In stage 2 the two shells of the dome, the chimney tops with band and mouth, the door frame, the door with
its skulls and the blocks of the window wait on the ground; in stage 1 the next lengths of the chimneys.
The racks are loose props: not in the sides, alone in `racks.png` of `views/body`.
Crane, stock and Smiths are only in the concepts, outside the cells. The Smiths have the size of the
match (T420): 2.24 m beside the building in art metres, not the 1.40 m of the dwarves of VA02.
