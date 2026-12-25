# Dwarf Citadel, level 1: what the WBC2 original shows (BKD0)

Sources, decoded with `reverse-engineering/scripts/rle_sprite.py` (`make_original.py` enlarges them):
`BKD0.RLE` (finished, 248 x 192), `BKD0z.RLE` (three construction stages), `BKD0i.RLE` (portrait,
team colour in its neutral red-brown), `BKD1.RLE` to `BKD4.RLE` (levels 2 to 5). One view only,
straight on the door side, from about 43 degrees. **There is no picture of the back.**

Metres are ours: 13.7 sprite pixels to the metre, so that the two wings fill the 8 x 8 cells (16 m).
The main body stands 2 m behind the middle of the plot. 7.6 m high: in WBC2 too, the level 1
Citadel is lower than the Armory; it grows with its levels.

**ID** marks the details that identify it.

| # | Part | Shape | Colour and material | Place and size |
|---|---|---|---|---|
| 1 | Small roof dome | Low smooth iron ball | Dark polished iron, white shine, some orange-brown rust | Middle of the roof, sunk in 2; 1.5 m wide |
| 2 | **ID** Roof disc | Flat round slab with vertical edge; three or four fine steps go down to the dome, like a funnel | Orange-brown clay, smoother than the wall | Middle of the roof; 3.6 m wide, 0.4 m high |
| 3 | Roof floor | Flat, round, a little below the ring | Straw yellow, streaky, like packed clay with straw | Between 2 and 4 |
| 4 | **ID** Roof ring | Broad smooth flat ring with a vertical outer face | **Team colour**; red-brown in the portrait | Edge of the roof; 7.4 m across, 0.5 m wide, 0.5 m high |
| 5 | Line under the ring | Thin line | Pale orange clay | Top edge of the wall |
| 6 | **ID** Main body | Round, straight sides, much wider below: a cut cone | Ochre-brown clay, fine wavy grain, a few long level cracks; no blocks | 11.1 m wide below, 7.3 m above, 6.8 m high |
| 7 | **ID** Two great windows | Tall pointed arch, flat sill, no frame below | Black opening; frame pale cream-gold, thicker on the side of the door | One each side of the door, 37 degrees round; 1.35 m wide, 2.5 m high, sill at 2.35 m |
| 8 | **ID** Wing domes | Large smooth half balls, a little flat | Iron as 1, broad white shine, hardly any rust | On the wings; 3.1 m wide |
| 9 | Rims of the wings | Thin raised line | Pale orange clay | Under 8 |
| 10 | **ID** Two wings | Round, wider below, half sunk in the main body | Clay as 6, grain level and finer | Left and right, a little behind the middle; 5.4 m wide below, 4 m high |
| 11 | Slits of the wings | Narrow almonds without a frame | Black | Two on each wing, facing outwards; 0.25 m wide, 1.35 m high, at 2.2 m |
| 12 | **ID** Gate tower | Slim round tower, a little wider below, standing before the main body | Darker clay than 6, level grain | Over the door; 2.6 m wide below, 6 m high |
| 13 | Dome of the gate tower | Smooth iron ball, more than half, a little wider than the tower | As 1, no rust | Top at the height of the roof ring; 2 m wide |
| 14 | Rim of the gate tower | As 9 | As 9 | Under 13 |
| 15 | Four slits | Four thin upright slits side by side | Black | Front of the tower, above the door; 1.4 m high |
| 16 | Two side slits | Almonds, wider than 15 | Black, no frame | Left and right of the tower, behind the top of the door frame; 1.4 m high |
| 17 | **ID** Door frame | One broad plain pointed arch, standing out before the tower | Pale cream-gold, worn, brown stains | At the foot of the tower; 2.2 m wide, 3.6 m high, band 0.35 m |
| 18 | Notch | Small black hole | Black | At the point of 17 |
| 19 | Door | Closed double door of upright planks, dark joint in the middle | Very dark brown wood | In 17 |
| 20 | Knocker | A knob with a ring or half moon below it | Pale metal or bone | On the left leaf beside the joint, at 1.1 m |
| 21 | Foot line | Thin band along the ground | Brick red, worn | Round 6, 10 and 12; about 0.2 m high |
| 22 | Path posts | Short round drums, flat red top, brown side with one dark groove, a narrower foot | Brick red, brown | Two rows of three before the door; 0.6 m wide and high, rows 2.9 m apart |
| 23 | **ID** Iron rings | Six square iron posts with ball heads, joined by one thin round rail | Dark iron, pale edge on the rail | One at each front corner; 3.5 m across, posts 2 m, rail at 1.3 m |
| 24 | **ID** Banner | Shield-shaped cloth, straight above, pointed below | **Team colour** | In the middle of each iron ring, high on the pole; 1.45 m wide, 1.9 m high |
| 25 | Emblem | Hammer, head up; two dots above it and one at each side | Silver, dots pale | Middle of 24 |
| 26 | Pole and crossbar | Thin pole, short tip, straight bar | Olive wood; bar pale wood | 4.8 m high, bar 1.8 m |

What identifies it, first to last: the broad **cut cone of clay** with its flat roof, **team colour
ring** and round disc; the two **domed wings**; the slim **domed gate tower** with the pale
**pointed door**; the two great pointed **windows**; the two **iron rings with a banner**.

Not there: battlements, chimneys, smoke, visible bricks, tiles, stairs, rivets, torches.

Guesses: the whole back (closed wall, the wings the same from behind, no door); 20 is about ten
pixels; the dots of 25; the groove and foot of 22 (they could be two drums, one on the other);
3 is read as clay and straw, it could be thatch.

## The five levels, on the same plot

Read from `BKD1.RLE` to `BKD4.RLE`, enlarged 7 times, and their portraits (`BKD1i` to `BKD4i`), with
the scale of level 1. Numbers go on from the table above. Everything not named stays as in the level
below: roof ring, straw floor, main body, gate tower with the pale door, foot line.

### Level 2 (BKD1): towers at the corners

| # | New part | Shape, colour and material | Place and size |
|---|---|---|---|
| 27 | **ID** Four corner towers | Round, wider below, clay as 10, brick red foot line, pale rim, iron ball with some rust | One at each corner; 3.2 m wide below, 2.3 m above, 3.4 m high in front. The front ones **replace the iron rings and banners (23 to 26)** |
| 28 | Slits of the corner towers | A row of small black almonds under the rim: four on the front towers, three on the outer side of the back ones | 0.8 m high |
| 29 | **ID** Ramps | Deck of orange clay slabs with dark joints between two pale round kerbs | From windows 7, now doors, down to the towers. At the back short ones, from two doors like 7 to a small pale pointed door in each tower |
| 30 | Back tower | The twin of gate tower 12, without a door | Behind the main body; only its dome shows over the ring |

### Level 3 (BKD2): everything one storey higher

| # | New part | Shape, colour and material | Place and size |
|---|---|---|---|
| 10b | **ID** Wings as high as the roof | They lean inwards; domes much larger (3.9 m) reach over the ring; the two slits are 2.4 m long | 7.1 m to the rim |
| 12b | **ID** Taller gate tower | Slimmer above, smaller dome, a second row of four short slits under the rim | 8.4 m to the rim, 9.4 m in all: above the roof |
| 30b | Taller back tower | As 30, now with its walls above the ring | 7.6 m to the rim |
| 27b | Larger corner towers | As 27 | 3.4 m wide below, 4.25 m high in front |
| 29b | Level bridges | The ramps are now bridges without joints, at the height of the doors | 2.35 m |
| 32 | **ID** Iron crown | Six square posts with ball heads and a round rail, as 23, without a banner | On the roof, round the disc 2; 4.2 m across |
| 33 | Tall path posts | Three drums high, narrow, flat red top, dark brown with a red band at the foot of each drum | Same six places; 2.3 m high |

### Level 4 (BKD3): the domes open

| # | New part | Shape, colour and material | Place and size |
|---|---|---|---|
| 35 | **ID** Open wing domes | Larger and rustier, cut by an upright plane on the side of the roof, black inside, thin iron edge | 4.6 m wide, cut at 3.1 m from the middle |
| 36 | **ID** Walls under the bridges | Smooth clay from the bridge to the ground, brick red foot line: the front towers are now joined to the main body | Under 29b |
| 37 | **ID** Low roof dome | The disc is raised to a drum with a pale rim under one broad low iron dome. Small dome 1, the funnel and the iron crown 32 are gone | 3.9 m wide, drum 1 m high |

### Level 5 (BKD4): a second storey

| # | New part | Shape, colour and material | Place and size |
|---|---|---|---|
| 38 | **ID** Upper tower | Round, much wider below, clay as 10; takes the place of 37 and almost fills the roof | 5.2 m wide below, 3.7 m above, rim at 10 m |
| 39 | Slits of the upper tower | Small black almonds in groups of four, left and right, none in the middle | Under the rim, 1 m high |
| 40 | **ID** Great dome | A full half ball, the rustiest | 3.8 m wide |
| 41 | **ID** Iron pole | Thick dark pole with an iron ball | On 40; the ball at 14.3 m |

Told apart from above: 1 iron rings with banners; 2 four corner towers with ramps; 3 large wing domes
and the iron crown; 4 domes cut open and a low dome in the middle; 5 the tall tower with its pole.

Ours, not in WBC2: the back towers stand closer (in the sprite they are 2 m outside the 16 m plot),
so they touch the wings and are 1.2 to 1.6 m higher than the front ones to show behind them; from
level 3 on they keep the slits of level 2. The way in which the domes open is read from few pixels.

Guesses: the back of every level; the doors of the front towers (hidden); the slits of the back
tower 30; slits 39 at the back.

## The final concept and the levels (T382)

`levels/levels.py` builds all five from the solid of option A; `levels/render_all.sh` renders them,
`levels/compare_levels.sh` puts them side by side. Level 1 against VA01: finer wavy grain on the
clay, no stretched grain on the edge of the disc, larger hammer, pale frames mottled with brown.

## How the options were made (T373)

The prompts (`option-prompt.txt` + `option-<a|b|c>.txt`) say for every part keep, adapt or replace.
Codex and Antigravity had no image quota, so `solid/citadel.py` builds the same three lists as
Blender solids, on the measures of `scale/blockout.py` and with the materials of the approved Armory
and Tower; `solid/render_all.sh` renders every picture.

## Sides and stages (T392)

`stages/stages.py` renders the solid of `levels/levels.py`; `stages/render_all.sh` makes every picture
and runs `check_sides.py`. The five levels have one frame and one scale (17.6 m wide, straight on), so
they can be laid one over the other. Iron rings, banners and path posts are loose props: out of the
sides, alone in `props.png`. `left` is the building's own left (front to the left of the picture).

What is under work is the finished surface cut at a height, so nothing moves between stages.

| Stage | There | WBC2 (`BKD0z.RLE`) |
|---|---|---|
| 1, foundation | Hollow main wall 1.35 to 1.7 m high, stumps of wings and gate tower with the open doorway, foot line, threshold; two shutters with the next layer of clay, beams across; iron posts without rail, path posts | First stage, there twice as high and without the gate tower |
| 2, half built | Main wall open at 5.3 to 5.6 m, wings at 3.7 m without domes, gate tower at 5.6 m; pale frames of door and windows; half an upper floor, scaffold at the back, decks under the windows, boards on the wings, gangway; rail on the iron posts, no banner | Second stage, with the door frame of the third |

Crane, stock (domes, blue ring in six pieces, door, timber, clay) and Smiths are only in the concepts;
all but the props stands outside the 16 m plot, the scaffold inside it.

Guesses, as in the concepts: the back of every level and of both stages; the sides of the corner towers
and bridges; how the wing domes open (35).
