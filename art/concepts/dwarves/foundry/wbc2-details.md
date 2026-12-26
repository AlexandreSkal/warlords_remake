# Dwarf Foundry: what the WBC2 original shows (BPFO)

Sources, decoded with `reverse-engineering/scripts/rle_sprite.py` (`make_original.py` enlarges them):
`BPFO.RLE` (finished, 199 x 180 without shadow), `BPFOz.RLE` (three construction stages), `BPFOi.RLE`
(portrait, the ring in its neutral grey). One view only. **There is no picture of the back.** WBC2 gives
the Foundry no levels; room to grow means the free corners of its cells.

Plan, read from the sprite: no wall is a front with a door. A round furnace stands at the left; a crag of
rock leans on it, behind and to its right; a wheel on a table stands before both; the barred arch
opens in the right end of the rock; the saw stands apart, behind to the right. Wheel, arch and saw frame
all look the same way, to the lower right. We keep the building turned as WBC2 shows it, so its
front in our pictures is the original's own view.

Metres are ours: 14 m wide, to fit the 7 x 6 cells (14 x 12 m); the rest follows the sprite. Top of the
dome 8.2 m, almost six dwarves (1.40 m). **ID** marks the details that identify it. Left and right are of the picture.

| # | Part | Shape | Colour and material | Place and size |
|---|---|---|---|---|
| 1 | **ID** Saw blade | One big round flat blade, about 20 large pointed teeth, all slanted the same way | Dark grey iron, brown rust on the right half | Behind to the right, upright, half above its frame; 4.9 m across; its top is the highest line of the right side |
| 2 | Saw frame, top | Two long parallel beams with a slot between them, closed at the front end by a short cross beam; the blade turns in the slot | Warm orange-brown squared timber, plain grain | 4.4 m above the ground, running from the back to the front right; about 4 m long |
| 3 | Saw frame, legs | Thick squared legs in pairs, leaning outwards; the front pair stands close together | As 2, a little darker | Front pair free on the ground at the far right; the back leg half hidden by the rock |
| 4 | Bolts | Small round heads | Pale steel | One at each joint of 2 and 20 |
| 5 | Saw shaft | Short thick stub, rounded | Dark rusty iron | Comes out of the rock at the height of the frame, points at the middle of the blade |
| 6 | **ID** Rock | Rough crag, one high rounded hump behind, falling to the front right; deep cracks along its slope | Pale grey, pinkish white where lit, black cracks | Leans on the drum from behind and from the right; 7.3 m high, a little lower than the dome |
| 7 | **ID** Dome | One huge smooth dome, a little higher than a half ball, no ribs | Dark blue-grey polished iron, pale worn shine at the front, brown rust specks, most at the right | Covers the whole drum; 6 m wide, 4.1 m high |
| 8 | Cap of the dome | The round field inside the ring, very slightly pointed | Same iron, brown rust in rays from the middle on its left half, pale on its right | 2.6 m wide |
| 9 | **ID** Ring of the dome | Flat smooth band all around | **Team colour**; plain grey iron in the portrait | High on the dome; 3.8 m across, 0.45 m wide |
| 10 | Rivets | Two rows of round heads, one inside and one outside the ring; about 14 and 20 | Pale steel | Along both edges of 9, a hand away from it |
| 11 | **ID** Upper rim | Thick smooth round roll | Pale ochre-yellow clay, small dark pits | Top edge of the wall, under the dome; 0.65 m thick |
| 12 | **ID** Furnace wall | Upright round drum | Red-brown to ochre-brown clay in wavy, broken, nearly level creases; no blocks, no window, no door | 6.3 m wide, 3.4 m high between the rims |
| 13 | Foot rim | As 11, thicker | As 11, more pits | On the ground, wider than the wall; 0.75 m thick |
| 14 | Axle drum | Thick round pipe | Blue-grey bare iron | From the side of the dome to the wheel; 1.7 m across |
| 15 | **ID** Wheel paddles | 12 flat loose boards standing out from the hub like the paddles of a water wheel, each with its flat side across the way of turning; no outer rim | Warm orange-brown planks, grain along them | Before the dome and the rock, facing the lower right; 6.2 m across |
| 16 | Wheel hub | Heavy collar with small bolts and an open round hole | Iron, more rust than any other part | Middle of the wheel; 1.7 m across, hole 1 m |
| 17 | Wheel hoop | One thin round ring standing free before the paddles | Dark iron | Around the hub; 3 m across, 0.2 m thick |
| 18 | **ID** Table | Long narrow platform of planks; the lower paddles pass through a slot in the middle | As 2 | Under the wheel, across the front; 6.4 m long, 1.6 m deep, 2.5 m above the ground |
| 19 | Back beam | Squared beam along the back edge | As 2 | Seen at its left end only |
| 20 | Front beam | Squared beam along the front edge, three bolts | As 2 | A little higher than the planks |
| 21 | Table legs | Two very thick squared legs leaning outwards, one thinner upright post between them | As 2, darker | Under the front beam; the left one comes closest to the viewer |
| 22 | Foot of the rock | Lower lumps with cracks like folds | As 6, more black | Under the table, between its legs |
| 23 | **ID** Barred arch | Round arch of about seven rough pale blocks | Pinkish white stone | In the right end of the rock, on the ground, facing the lower right; 2.8 m wide and high |
| 24 | Bars | Thick lattice of upright and level bars, with the dark behind | Black iron, small pale shines | Fills the arch |

What identifies it, first to last: the big **iron dome with the riveted ring in the team colour**; the **round
clay drum between two pale rolls**; the **paddle wheel on its table**; the huge **round saw** on its trestle; the **grey
crag** that joins them, with its **barred arch**.

Not there: door, windows, banner, emblem, chimney, smoke, fire, glow, water, anvil, crates.

Guesses: the back (the drum closed all around, bare rock, no door); 14 reaches into the dome and turns with
the wheel; 5 turns the saw; what stands behind the bars; the back legs of the saw; 15 is a wheel turned by hand,
by water or by the furnace, WBC2 shows no water. The table hides how the hub is carried.

## How the three options were made (T415)

Codex drew them: `make_option.sh`, with `option-prompt.txt` + `option-<a|b|c>.txt`; `smiths-prompt.txt` then
corrected the size of the smiths in A and B. The check of each picture is in the task and in the Hub.

## Sides and stages (T421)

`stages/stages.py` takes the solid of VA02 apart; `stages/render_all.sh` renders everything and runs
`check_sides.py`. What is under work is the finished surface cut at a height, so nothing moves.

| Stage | There | WBC2 (`BPFOz.RLE`) |
|---|---|---|
| 1, foundation | Foot rim, hollow drum 1.5 m high with two shutters, crag still low, the three bare table legs, saw frame without its blade, planks over the drum, blocks of the arch on its floor | First stage |
| 2, half built | Whole drum with its upper rim, whole crag, table, arch on its centring, saw shaft; two trestles, two gangways across the drum, two ladders | Second stage, with the arch of the third |

Dome, wheel, saw blade and grate wait on the ground in stage 2. The low crag of stage 1 is the finished one
pressed down above 1.9 m, with freshly broken faces; below that it is the same. In both stages the rock
keeps clear of the inside of the drum, which the finished building hides.
The crane stands at the left, because the crag and the saw take the right side. Crane, stock and
Smiths are only in the concepts, outside the cells. The Foundry has no loose props.
