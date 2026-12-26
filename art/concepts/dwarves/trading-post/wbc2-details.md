# Dwarf Trading Post: what the WBC2 original shows (BPTP)

Sources, decoded with `reverse-engineering/scripts/rle_sprite.py` (`make_original.py` enlarges
them): `BPTP.RLE` (finished), `BPTPz.RLE` (three construction stages), `BPTPi.RLE` (portrait, where
the banner is dark blue). One view only. **There is no picture of the back.** It has no levels;
it trades resources and researches Income.

Plan, read from the sprite and the first construction stage: a longhouse in the shape of an **L**. The
corner is at the back, the two wings come towards the camera at 45 degrees to the left and to the right,
and the open yard between them faces the camera. The right wing is longer (11.7 against 9.8).

Metres are ours, 0.9 of the scale of the Armory sprite so that all of it stays in the 9 x 8 cells
(18 x 16 m): 17.6 x 16.6 m with the wares in the yard, ridge 4.9 m, eaves 2.9 m, wings 4.4 m wide.

**ID** marks the details that identify it.

| # | Part | Shape | Colour and material | Place and size |
|---|---|---|---|---|
| 1 | **ID** L roof | Two long roofs that meet at the corner at the back; the slope bulges like a barrel, steep at the eaves | Rows of small shingles with round lower ends, golden tan, dark lines between | On both wings; the slope to the yard is bright, only a strip of the outer slope is seen |
| 2 | Outer slope | As 1 | Much darker brown shingles; dark log along the eaves, its end sticking out at each gable | Behind the ridge |
| 3 | **ID** Team stripes | One narrow straight band along each ridge, on the yard side, cut by the chimney | **Team colour** | From the corner to the gable; 0.25 m wide |
| 4 | Two chimneys | Short square stubs, narrower above, uneven top, as if made of plates | Black-grey iron with a few pale rivets, a rust-grey patch | One astride each ridge, two thirds of the way to the gable; 1.2 m high |
| 5 | Valley pole | One thin crooked pole | Light reddish brown wood | In the fold between the two roofs, from the ridge to the eaves |
| 6 | **ID** Round turret | Half ball or a little more, with shingles in rings that grow from top to bottom | Golden shingles as 1 | At the yard side of the left wing, near the corner; 2 m wide, its top a little below the ridge |
| 7 | Turret bars | Four or five upright flat bars | Dark blue-grey iron before brown wall | Under 6, all around the front |
| 8 | Turret foot | Short round drum | Rough red-brown clay as 13 | Under 7; 1.5 m wide, 0.9 m high |
| 9 | **ID** Tusk door | Two giant curved tusks, thick at the ground, that meet in a point | Cream ivory, browner at the left | At the yard side of the right wing, near the corner; 2.9 m wide, 2.8 m high |
| 10 | Knot of the tusks | Small lashing with pale ends sticking out | Red-brown | Where the points meet |
| 11 | Door | Upright planks with black gaps, closed | Very dark brown wood | Between the tusks |
| 12 | Skull on the door | Small pale face with dark eyes and jaw | Bone | Upper middle of the door |
| 13 | **ID** Thick pillars | Round, clearly thicker at the foot, flat top; rough pressed pattern like fish bones | Dark red-brown clay, darker than the wall | Three at each gable, one on the yard wall of each wing: eight; as high as the eaves |
| 14 | Wall | Plain and even, leaning in a little | Warm brown clay | Between the pillars |
| 15 | Beam ends | Short square blocks standing out of the wall | Light reddish wood | Just under the eaves: two at each gable, one above the left window, one right of the door, one right of the pillar of the right wing: seven |
| 16 | Gables | Low arch under the roof edge, black outline, no window | Dark brown | Ends of both wings |
| 17 | Two windows | Low half circle with flat sill, open and black | Rim of small uneven cream stones | One in the yard wall of each wing; 1.3 m wide, 0.9 m high |
| 18 | **ID** Banner | Post with an arm to the right, two rings, square cloth with a ragged lower edge | Brown wood; cloth in **team colour** with a pale hammer and three or four pale dots above it | Middle of the yard; post 4.2 m, cloth 1.2 x 1.4 m |
| 19 | Row of slabs | Eight square cushions of stone in a straight row, with small gaps | Pale pinkish tan | From the pillar of the right wing to the front left; each 0.65 m |
| 20 | Handcart | Open empty tray, two plank wheels, two shafts on the ground pointing to the lower left | Greenish brown old wood | Right of 19; 2 m tray |
| 21 | Awning | Square cloth pulled down at four corners, pointed peak on a thin dark pole | Cream cloth | Right of 20, before the gable; 2.2 m wide, 1.6 m high |
| 22 | Three large casks | Egg shaped, upright stripes | Shiny red-brown wood | Front of the left wing, under the window; 1.5 m high |
| 23 | Four small jars | Short rounded cylinders, two by two | Pale tan clay | Right of 22; 0.65 m high |
| 24 | Fence | Four short posts, thicker below, and one round rail that turns once | Pale tan posts, reddish rail | Around 22 and 23, from the front pillar of the left wing; 1 m high |

What identifies it, first to last: the **L of two shingled barrel roofs**, the only shingles of the base;
the **round shingled turret** in the inner corner; the **door of two giant tusks**; the thick
**pillars**; the yard with the **hammer banner** and the **wares** (casks, slabs, cart, awning).

Not there: domes of iron, pale clay rims, small copper windows, a blue door frame, smoke, fire, people.

Guesses: the back (plain wall, dark roof, one pillar in the middle of each wing); 7 may be shutters; 10 is
six pixels; 12 is read as a skull with the help of the Armory and the Workshop, it may be a carved mask; 22
may be sacks or large nuts, the stripes speak for casks; 23 may be cut logs; 21 may cover goods.

## How the options were made (T460)

`make_option.sh` draws an option with Codex from `option-prompt.txt` + `option-<a|b|c>.txt`. The prompts
say `KEEP`, `ADAPT` or `REPLACE` for each number of this list. Scale guide: `scale/blockout.py`.

The final concept (T462) is the solid `character/character.py`, rendered by `character/render_character.sh`.

## Sides and stages (T470)

`stages/stages.py` takes the solid of VA02 apart; `stages/render_all.sh` renders everything and runs
`check_sides.py`. A wall under work is the finished wall only up to a height, with a thickness of 0.45 m
and an inside, so nothing moves.

| Stage | There | WBC2 (`BPTPz.RLE`) |
|---|---|---|
| 1, foundation | Hollow L of clay walls 0.9 to 1.2 m high with the gap of the door, six of the pillars at full height, foot of the turret, a gangway in each wing, ramp of planks, three shutters; jars and the cart with timber in the yard | First stage; there the foot of the turret is missing and slabs and boards lie about |
| 2, half built | Walls up to the eaves, all ten pillars, windows with their stones, door hole on its centring, turret without its dome, tie beams, a trestle behind each wing with a gangway across, two ladders; fence, jars, awning, cart and three slabs in the yard | Second stage; there the door is closed with bricks under its arch and the ladders stand before the windows |

In stage 2 the shingled dome, both tusks, the door with its skull, the chimneys, five slabs, rafters, shingles
and the painted boards of the band wait on the ground. The third WBC2 stage, the frame of the roof, is for the animation.
`front-clear.png` of `views/body` is the front without the wares, which hide door and windows; `yard.png` has them alone.
Crane, stock and Smiths are only in the concepts, outside the cells; the Smiths are 2.24 m (T420).
