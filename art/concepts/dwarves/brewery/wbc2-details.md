# Dwarf Brewery: what the WBC2 original shows (BPBR)

Sources, decoded with `reverse-engineering/scripts/rle_sprite.py` (`make_original.py` enlarges them):
`BPBR.RLE` (finished), `BPBRz.RLE` (three construction stages), `BPBRi.RLE` (portrait, where the door frame
is pale stone). One view only. **There is no picture of the back.** It has no levels; it researches Morale
and the Berserker needs it.

Plan, read from the sprite and the first construction stage: one wide round hall like a beehive cut off at
the top, the door 46 degrees to the left of the camera. A round tower grows out of its flank at the back
right, and a thin turret stands against the right side of the tower.

Metres are ours, 0.85 of the scale of the Armory sprite: 11.6 m wide, hall 10.9 m across, stone rim 2.9 m,
tip of the cap 6.1 m, poles 7.3 m high. Its cells are 7 x 5 (14 x 10 m): the round hall is 0.45 m deeper at
the front and at the back, as in WBC2, where the sprite also covers more than its cells. Smaller, no dwarf
of 2.24 m (T420) would fit through the door, which is already 0.3 m higher than in the sprite.

**ID** marks the details that identify it.

| # | Part | Shape | Colour and material | Place and size |
|---|---|---|---|---|
| 1 | Hall pole | Thin upright post with a small ball | Black iron | On the tip of the cap; 1.1 m |
| 2 | **ID** Pointed cap | Wide round hat with a pointed tip, slopes curving out to a flat edge; rows of small shingles with round lower ends | Golden tan wood, dark lines between | Above the hall, it seems to float over 3; 4.4 m wide |
| 3 | **ID** Timber ring | Flat ring of straight beams, open inside; the dark hollow under the cap shows between ring and cap | Light reddish brown wood; dark brown hollow | Around the cap; 5.6 m wide |
| 4 | Six spokes | Square beams from under the cap to the ring, their ends lying on it | Same wood as 3 | Every 60 degrees: two in front, one at each side, two behind |
| 5 | **ID** Shingle belt | Wide sloping round belt, eight or nine rows of the shingles of 2 | Golden tan, darker at the sides | From the ring 3 down to the rim 6 |
| 6 | **ID** Stone rim | One course of square cushion-like blocks with thin gaps, about 36 around | Pale pinkish tan stone | Between shingles and wall; blocks 0.6 m |
| 7 | **ID** Domed clay wall | Round, bulging, much wider at the foot, plain | Warm ochre-brown clay, wavy level layers | From the ground to 6; 2.9 m high |
| 8 | Six windows of the hall | Upright pointed almond with a thick frame, open and black | Bright copper orange frame | One row on the front and right of the wall; 1.4 m high, the sixth seen edge-on |
| 9 | **ID** Door frame | Low round arch of rough separate blocks, leaning back with the wall | **Team colour** | Front left; 2.8 m wide, 2.7 m high |
| 10 | Door | Two closed leaves of upright planks with black gaps | Dark brown wood | In 9 |
| 11 | Two knockers | Small pale head, pointed on top, over a round ring (guess: a face with a ring, like the skulls of the Armory) | Pale gold | Side by side in the middle of the door |
| 12 | Door sill | Low flat step, front edge round like the wall | Pale tan clay | Before the door |
| 13 | **ID** Round tower | Upright, a little narrower above, plain | Clay as 7 | At the back right, half behind the hall; 3 m wide, eaves 4.4 m |
| 14 | **ID** Tower roof | Pointed onion: bulging low part that curves in under the eaves, straight tip | Golden shingles as 2, larger below | On 13; 3.2 m wide, 2.5 m high |
| 15 | Tower pole | As 1, shorter | Black iron, pale ball | On 14; 0.6 m |
| 16 | Two windows of the tower | As 8, half as large | Copper frame, black | One under the eaves, one lower to its right |
| 17 | Blind window | The same frame, filled with clay | Copper frame, brown inside | Lower and further right than 16 |
| 18 | Turret | Thin upright cylinder, thin lip on top | Clay as 7 | Against the right side of 13; 1 m wide, 3.6 m high |
| 19 | **ID** Iron ball | Smooth ball, tiny knob at its right (guess: a bolt) | Dark iron with a rust-pink shine | On 18; 0.95 m |
| 20 | Turret window | As 16 | Copper frame, black | Upper part of 18 |
| 21 | **ID** Two barrels | Upright casks swelling in the middle, flat lid, three or four raised hoops | Black-grey iron | Before the wall, just right of the door; 0.95 m high |
| 22 | Rail | Six short posts with small round heads in three pairs, one thin rod in each pair, gaps between the pairs | Black iron | Along the foot of the wall, from the barrels to the right; 0.75 m high |

What identifies it, in order: the wide clay beehive with its roof in two steps, belt and pointed cap, and the
timber ring between them (2 to 7); the tower with the golden onion roof (13, 14); the iron ball on the thin
turret (19); the coloured stone arch (9); the two iron barrels (21).

Guesses: the back, drawn as plain clay with rim and roof all around, tower and turret reaching the ground, no
door and no window; the knockers 11; the knob of 19.

## What each option does

| # | A, Fiel | B, Nosso estilo | C, Moderna |
|---|---|---|---|
| 1, 15 | keep | adapt: thicker poles that survive the game camera | adapt: iron spike with a barrel hoop |
| 2, 5, 14 | keep | adapt: a third fewer, thicker, hand-split shingles, weathered | adapt: long shingles in broad overlapping lifts |
| 3, 4 | keep | adapt: heavy oak, iron joints, deeper dark gap | adapt: a steam vent, oak louvres between the beams |
| 6 | keep | adapt: thick pale clay stones of the Armory rims | adapt: thicker, higher stones as a cornice |
| 7, 13, 18 | keep | adapt: broken ochre layers with rain streaks | adapt: level lifts of rammed clay |
| 8, 16, 20 | keep | adapt: hammered copper frames | adapt: larger, thick copper frames with one bar |
| 9 | keep | adapt: larger blocks, worn blue paint as at the Armory | adapt: broad dressed blue blocks with an iron edge |
| 10 | keep | adapt: iron straps | adapt: wide double door for rolling barrels out |
| 11 | keep | replace: two round iron ring knockers, no faces | replace: one iron plate with a mug cut out |
| 12 | keep | adapt: thicker, worn | adapt: short ramp with two barrel rails |
| 14 | keep | adapt: narrow blue iron band under the eaves, the team colour from behind | adapt: the same band |
| 17 | keep | adapt: bricked up with pale clay | replace: a small copper hatch for the grain |
| 19 | keep | adapt: riveted seam, more rust | adapt: riveted steam kettle with a short pipe into the tower |
| 21 | keep | adapt: dark oak in heavy iron hoops, a little larger | adapt: large hooped oak casks with taps, on a low rack |
| 22 | keep | adapt: thicker forged posts | adapt: the pairs carry barrel hoops |

The final concept (T468) is the solid `character/character.py`, rendered by `character/render_character.sh`.

## Sides and stages (T472)

`stages/stages.py` takes the solid of VA02 apart; `stages/render_all.sh` renders everything and runs
`check_sides.py`. What is under work is the finished surface cut at a height, so nothing moves.

| Stage | There | WBC2 (`BPBRz.RLE`) |
|---|---|---|
| 1, foundation | Hollow hall wall, 1.1 m at the front and 1.5 m at the back, with the doorway and the notches of the six windows; hollow foot of the tower, stump of the turret, sill, rail; two shutters with the next layer of clay, gangways, planks through the door, rim stones on the floor | First picture; there no windows yet |
| 2, half built | Whole hall wall with its stone rim, six windows in their copper frames, doorway open on its centring; tower 3.4 m and turret 2.1 m, open planks across the tower; two trestles with a gangway, one ladder outside and one inside | Second picture |

In stage 2 the door arch, the door with its knockers, the timber ring with its spokes, the iron ball, the barrels
and two window frames wait on the ground; belt and roofs are still shingles in a pile. In stage 1 the rim stones and the frames wait.
Barrels and rail are loose props: not in the sides, alone in `props.png` of `views/body`.
Crane, stock and Smiths are only in the concepts, outside the cells; the Smiths are 2.24 m tall (T420).
