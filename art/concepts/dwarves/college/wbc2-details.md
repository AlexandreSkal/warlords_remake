# Dwarf College: what the WBC2 original shows (BPCL)

Sources, decoded with `reverse-engineering/scripts/rle_sprite.py` (`make_original.py` enlarges them):
`BPCL.RLE` (finished), `BPCLz.RLE` (three construction stages), `BPCLi.RLE` (portrait, where the door frame
is pale stone). One view only. **There is no picture of the back.** It has no levels; it trains the Runelord
and researches Engineering, Masonry and Siegecraft.

One slim round tower: a foot that flares out, a narrow waist, a straight shaft with a great iron dome. A
collar of dark ribs grows out of the waist and carries thin turrets, each with its own dome, like the fingers
of a hand. The door looks to the lower right, 47 degrees from the camera.

Metres are ours, at the scale of the Armory sprite (14.8 pixels a metre). The sprite looks down 44 degrees
(the open tubes of the building stages show it); heights are 0.91 of what that gives, so that our camera of 38
degrees shows the same outline. 14.2 m high, foot 4.4 m, 6.3 m across the turrets; cells 4 x 4 (8 x 8 m).
A dwarf is 2.24 m (T420). This is the tallest building of the base after the higher Keeps: 8.9 m in the match (0.625).

**ID** marks the details that identify it.

| # | Part | Shape | Colour and material | Place and size |
|---|---|---|---|---|
| 1 | **ID** Great dome | Smooth bare half ball, no spike, no ribs, no seams; as wide as the shaft | Dark polished iron, one broad highlight, brown rust specks at the upper left | Top of the shaft; 2.9 m wide, 1.6 m high |
| 2 | Lip under the dome | Thin line | Pale clay over a black joint | Where dome meets shaft |
| 3 | **ID** Shaft | Straight round tube | Ochre-brown clay with fine wavy grain; one faint level crack a third down | 2.9 m wide, from the waist (5.7 m) to 12.5 m |
| 4 | **ID** Turrets | Thin straight round tubes standing free of the shaft; lower end cut aslant, short at the outside | Smoother, darker red-brown clay | One in front, one left, one right, all equally high; 1.3 m wide, from 7.4 / 8.5 m to 10.5 m. A fourth behind is a guess |
| 5 | **ID** Turret domes | Smooth bare domes, a little higher than half a ball | Iron as 1, one rust spot each | On each turret; 1.3 m wide, top at 11.4 m |
| 6 | Turret lips | Thin raised rim | Pale orange-tan clay | Under each small dome |
| 7 | Turret windows | Upright pointed almond, black slit | Bright copper orange frame | One on the outer face of each turret; 0.8 x 0.3 m |
| 8 | Struts | Short thin level bars | Dark brown wood (guess) | One from each turret to the shaft, at 9.3 m |
| 9 | Shaft windows | As 7, a little larger | As 7 | Right: two, one above the other (11 and 9 m); left: one (8.8 m); 1.0 x 0.4 m |
| 10 | **ID** Collar of ribs | Upright flat ribs with dark gaps, all around, starting on one level line; under each turret they spread outwards as a fan and carry it, with gaps of daylight | Dark brown, vertical grain; wood is a guess | From the waist (5.5 m) up to 7.3 m, the fans to the turrets |
| 11 | **ID** Lower tower | Round, narrow at the waist, flaring to the foot | Clay as 3, stronger grain, some long slanting scratches below the collar | 2.9 m wide at 5.7 m, 4.4 m at the ground |
| 12 | Large windows | As 7, the largest | As 7, thick frame | One left of the middle, one at each edge, at 4.2 m; 1.45 x 0.5 m |
| 13 | **ID** Stars | Small stars of eight thin points, raised | Shiny pale gold | In an arc over the door, following its arch; five or six; 0.6 m |
| 14 | **ID** Door frame | Tall arch, almost pointed, of about eight long flat stones with thin dark joints; leans back with the wall | **Team colour** (pale grey stone in the portrait) | At the lower right; 2.7 m wide, 2.9 m high, 0.4 m broad |
| 15 | Door | One leaf of upright planks | Very dark brown, black gaps | In the frame; 2.6 m high |
| 16 | Knob | Small ball (a pair of dots in the sprite) | Pale silver-gold | Right side of the door, half way up |
| 17 | Door sill | Low flat step | Pale orange-tan clay | Before the door |
| 18 | **ID** Slabs at the foot | Short thick slabs leaning against the wall like buttresses, square ends, wider below | Smooth paler tan clay; those at the left in the shade | Around the foot, not at the door: three at the left and front, one behind the door at the right; 0.8 m wide, 1.4 m high |
| 19 | Rails | Two pairs of low posts, round and thicker at the foot, with a knob on top, one short bar in each pair | Pale tan, like bone or pale clay | One pair along each side of the way to the door; 0.9 m high |

What identifies it, first to last: **four iron domes, one great and high, three small ones on turrets
held out like fingers** (1, 4, 5); the **collar of dark ribs at a narrow waist** (10, 11); the **arc of gold stars
over the tall door in the team colour** (13, 14); the **pale slabs at the foot** (18).

Not there: banner, flag, emblem, chimney, fire, smoke, books, stairs, balcony, props.

Guesses: the back: a fourth turret like the others, two large windows, slabs all around, no door; the
material of 8, 10 and 19; the number of stars at the right edge.

## How the options were made (T481)

`scale/blockout.py` is the scale guide; its `check-sprite.png` was laid beside the sprite and matches it part by part.
`make_option.sh` draws the sheet of an option with Codex from `option-prompt.txt` + `option-<a|b|c>.txt`, which say
`KEEP`, `ADAPT` or `REPLACE` for each number of this list. `layout_option.sh` then lays the middle view of
the sheet over the empty guide, as large as its blocks, and has that collage painted (`layout-prompt.txt`):
from words alone the tool draws buildings too large beside the dwarves (T464, T465).
`fix_option.sh` corrects a drawn sheet (`fix-prompt.txt` + `option-*-fix*.txt`).

## Sides and stages (T485)

`stages/stages.py` takes the solid of VA02 apart; `stages/render_all.sh` renders everything and runs
`check_sides.py`. The wall under work is the finished surface cut at a height, so nothing moves.

| Stage | There | WBC2 (`BPCLz.RLE`) |
|---|---|---|
| 1, foundation | Hollow wall of 2.2 m at the door to 2.5 m at the back, way in open, seven slabs, sill; four posts with bars, two planks across the wall, two decks, two shutters with the next layer of clay | First picture; there the wall has no way in yet |
| 2, half built | Wall up to 7.7 m, into the shaft; five large windows in their copper frames, doorway open on its centring; the scaffold as high as the wall with a deck on three sides, one ladder | Second picture; there the tower is slimmer above, ours keeps the finished line |

In stage 2 the blue door frame, the door, the stars, the small windows, the ribs and all five domes wait on the ground.
The third picture of WBC2 (whole shaft, ribs, fans, door, no domes) comes between stage 2 and the finished building.
Rails are loose props: not in the sides, alone in `props.png` of `views/body`.
Crane, stock and Smiths are only in the concepts, outside the scaffold; the Smiths are 2.24 m tall (T420).
