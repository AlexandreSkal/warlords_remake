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

| Level | What comes, on what is already there |
|---|---|
| 2 (BKD1) | A round domed tower with a row of small slits at each corner; the front ones take the place of the iron rings (23 to 26). Ramps with pale kerbs lead from windows 7, now doors, down to the front towers; short bridges at the back. A fourth small dome behind the roof |
| 3 (BKD2) | Wings as high as the roof ring, larger domes; gate tower one storey higher with four more slits; higher corner towers; taller path posts; an iron ring with ball posts round the roof disc |
| 4 (BKD3) | The wing domes are cut open towards the roof; the roof disc carries a large low dome; the ramps stand on solid walls |
| 5 (BKD4) | A second storey on the roof: tapering round tower with windows, a great rusty dome and an iron pole with a ball |

So level 1 leaves free: the four corners of the plot, the windows as doors to come, a flat roof that
can carry a tower, and domes that lift off. `scale/guide-level-5.png` shows it fits. In the sprite the
two back towers stand further behind than the 16 m allow: they have to come close to the wings.

## How the options were made (T373)

The prompts (`option-prompt.txt` + `option-<a|b|c>.txt`) say for every part keep, adapt or replace.
Codex and Antigravity had no image quota, so `solid/citadel.py` builds the same three lists as
Blender solids, on the measures of `scale/blockout.py` and with the materials of the approved Armory
and Tower; `solid/render_all.sh` renders every picture.
