# Ore Mine, level 1: what the WBC2 original shows (BRM0)

Sources, enlarged by `make_original.py`: the portrait `BRM0i.RLE` (team colour is
grey there), the game picture `Brm0.rle` (team colour is bright green), and, for what level 1
hides, the damaged `BRM0d.RLE` and level 3 `Brm2.rle`. WBC2 draws a building from one side
only: every picture shows the front right corner, so the back is a guess.

"Front" is the side with the tunnel and the cart, "left" and "right" as seen from the front.
Sizes are in widths of the pyramid (P), measured on the sprite. At the scale of our Gold
Mine P would be 7.2 m and the whole 13.4 m long; everything is 0.82 of that, so that what
stands fits the 10 m (5 cells) of `content/mechanics/mine.json`: P = 5.9 m, pyramid 4.8 m
high, hoist 5.3 m. Only the end of the track lies outside. `scale/blockout.py` follows this;
its check picture lies over the sprite.

From top to bottom. **ID** marks the details that identify it.

| # | Part | Shape | Colour and material | Place and size |
|---|---|---|---|---|
| 1 | Hoist roller | Short thick roller on an axle from left to right, a dark toothed collar at each end | Copper-orange roller, almost black iron collars | Top of the hoist, the highest part; 0.2 P long |
| 2 | **ID** Hoist frame | Four long round legs, two and two meeting at the ends of the axle; at the rim they bend and go straight down outside the vat; a dark ring on the leg | Grey-brown iron, rusty orange patches | Stands over the vat; 0.9 P high |
| 3 | Cross bars | Two thin round bars between the two front legs, two between the two back legs | Grey iron | At 2/5 and 4/5 of the slanted part |
| 4 | Hanging rod or chain | One straight thin line | Copper-orange | From the roller down into the vat |
| 5 | **ID** Vat | Big round upright drum with a thick wall, open above, black inside | Dark grey-green metal or stone, rust stains at the rim and the side | Behind the pyramid, touching it; 0.5 P across, 0.39 P high |
| 6 | **ID** Stone cap | Flat square cap of closed slabs, a thick border | Grey stone | Tip of the pyramid; top 0.3 x 0.2 P. No opening at level 1; level 3 opens it as a chimney with fire |
| 7 | **ID** Pyramid | Four steep flat sides, cut off at the cap, eleven high courses of long flat blocks, few upright joints | Orange-red fired clay, the right side browner | The body: 1 P wide, 0.83 P deep, 0.83 P high |
| 8 | Tunnel | Tall opening, narrower above | Black inside | Middle of the front; 0.4 P wide at the ground, 0.32 P high |
| 9 | Tunnel jambs | Two thick pillars of narrow stones that lean towards each other and stand out of the wall | Grey-violet stone | Both sides of the tunnel |
| 10 | **ID** Three stones over the tunnel | Three upright pointed wedge stones side by side, the middle one higher | TEAM COLOUR, flat (grey stone in the portrait) | They close the tunnel above, from jamb to jamb |
| 11 | Barrels | Two small bulging barrels, no visible hoops | Bright orange-brown wood | One on the ground outside of each jamb; 0.12 P |
| 12 | **ID** Track | Two straight square rails on wide sleepers whose ends stick out | Dark olive-brown rails, orange wood sleepers | From inside the tunnel straight to the front, 0.5 P beyond the wall |
| 13 | **ID** Cart | Open deep box of planks, narrower below | Orange-red wood, darker boards at the bottom | On the track before the tunnel; 0.34 x 0.17 P |
| 14 | **ID** Rim of the cart | Flat band round the upper edge | TEAM COLOUR (wood in the portrait) | All four edges |
| 15 | **ID** Ore | Heaped angular lumps of rock | Dark brown-grey with violet and rust glints | Fills the cart over the rim |
| 16 | Wheels of the cart | Four round wheels with open spokes, two a side | Dark iron | On the rails |
| 17 | Buttresses | Two short thick blocks with a slanted outer face and a flat top | Clay blocks as the pyramid, the top light orange | Against the foot of the right side; 0.17 P high. One seen behind the left side, so the left is the same (guess) |
| 18 | **ID** Stack of tubes | Short round bars or tubes laid in about four rows, dark round ends outwards | Almost black, olive glint: iron bars, tubes or charred logs (guess) | Between the two buttresses |
| 19 | **ID** Crucible | Low round tub, wider at the foot, thick rim, three or four rings of courses | Light orange clay | On the ground behind at the right, beside the vat; 0.33 P across, 0.15 P high |
| 20 | **ID** Molten metal | Full to near the rim | Glowing orange-yellow | In the crucible |
| 21 | Loose rocks | Big and small grey-brown stones | Grey-brown rock | A row round the front of the crucible, a pile between it and the pyramid, three along the rear end of the right side |

At a glance it is six things: the **orange clay pyramid with a grey stone cap**, the **four-legged
hoist over the round dark vat**, the **glowing crucible**, the **tunnel with three coloured
stones**, the **cart of dark ore with a coloured rim on its track** and the **stack of tubes**.

Levels 2 and 3 keep all this, open the cap as a chimney and add metal hoods, a bench and more
carts, so level 1 has room to grow.

The four mines share the cart with the coloured rim and the small barrels. Told apart from
above: gold is an open timber tower with drums, stone a cut rock, metal this closed clay
pyramid with fire beside it, crystal a standing stone among crystals.

Not there: people, door leaf, smoke at level 1, windows, flag, emblem, lantern, tools, a tongue on
the cart.

Guesses: all of the back; the left side; material of the vat and of the stack; rod, rope or
chain; the exact form of the three pointed stones.

## Level 2 (BRM1)

Sources: the game picture `Brm1.rle` (215 x 187 pixels without its shadow; level 1 has 191 x 171) and the
portrait `BRM1i.RLE`. Pyramid, hoist, vat, tunnel, three stones, track, buttresses, tubes and rocks keep the
size of level 1 (parts 1-5, 7-10, 12, 17-21 above).

| # | Part | Shape | Colour and material | Place and size | Against level 1 |
|---|---|---|---|---|---|
| 1 | **ID** Chimney | A thick stone frame round a square hole, one tongue of fire | Grey stone, orange fire | Tip of the pyramid | New: the cap was closed |
| 2 | **ID** Low hood | Short wide cone, open above, only a little narrower there; fire in the wide mouth | Light grey metal, rust in streaks | Over the right crucible; 0.16 P high, 0.27 P across at the foot; far below the top of the pyramid | New: the crucible was open |
| 3 | Short props and ring of fire | Thin upright bars all round, the glow between them | Brown iron, orange-red | Between the crucible and its hood | New |
| 4 | Second crucible with its hood | The same as the first | As the first | Behind at the left; only the mouth and its fire show, through the legs of the hoist | New |
| 5 | **ID** Two carts at the sides | The cart of level 1 with a short tongue and a cross grip | Wood, dark ore, rim in the TEAM COLOUR | On the ground, one at each side of the track, tongues outwards | One more, and off the rails |
| 6 | **ID** Empty track | As part 12 above | As there | Free from the tunnel to its end | Its cart is gone |
| 7 | Kegs | As part 11 above | Orange-brown wood | Both on the right of the tunnel | One was on the left |

Not there yet, level 3 brings it: hoods more than twice as tall, the cart on the track, the bench.

At a glance: **three fires over low wide hoods** and **two carts beside an empty track**. Level 1 has one low
glowing tub and one cart on the track; level 3 has tall chimneys and three carts.

Guesses: the crucible under the left hood, and the back. Different from the picture: the ore is that of level 1
in both carts (WBC2 has upright splinters in the left one).

## Level 3 (BRM2)

Sources: the game picture `Brm2.rle` (213 x 191 pixels without its shadow; level 1 has 191 x 171) and the
portrait `BRM2i.RLE`; for what is new at each step, level 2 `Brm1.rle`. Pyramid, hoist, vat, tunnel,
three stones, buttresses, tubes and rocks have the same size in pixels at all levels, so they stay
as at level 1 (parts 1-5, 7-10, 12, 17-21): the mine grows by what is added round them.

| # | Part | Shape | Colour and material | Place and size | New at |
|---|---|---|---|---|---|
| 1 | **ID** Chimney | The cap opened: a thick stone frame round a square hole, one tongue of fire | Grey stone, orange fire | Tip of the pyramid | 2 |
| 2 | **ID** Two tall hoods | Smooth cone, cut off and open above, narrower there; fire in the mouth, a ring of fire below | Light grey metal, rust in streaks | One over each crucible, 0.4 P high; the mouth near the height of the hoist | 2, low there: 0.16 P; taller at 3 |
| 3 | Short props | Thin upright bars all round | Brown iron | Between the crucible and its hood | 2 |
| 4 | **ID** Second crucible | As part 19 | Light orange clay | Behind at the left, the mirror image of the first; only its hood shows behind the hoist | 2 |
| 5 | **ID** Bench | Long top of dark grooved boards, a rail at each long side, four posts that rise over it | Dark grey-brown top, olive-brown wood | Before the right crucible, away from it to the front right; 0.2 x 0.35 P | 3 |
| 6 | **ID** Three carts | The cart of level 1 with a short tongue and a cross grip, spoked wheels | As parts 13-16 | A fan before the tunnel, tongues outwards: one on the track, one on the ground at each side | 2 has the two at the sides and an empty track |
| 7 | Kegs | As part 11 | Orange-brown wood | Both on the right of the tunnel | 2 |

New against level 2: the hoods are more than twice as tall, a third cart stands on the track, and
there is the bench. New against level 1: all of the table.

At a glance: **three fires** (pyramid and two tall grey hoods) and **three carts**. Level 1 has one low
glowing tub and one cart.

Guesses: use of the bench (casting or sorting); the back of the left crucible; stones round it.
Different from the picture: the bench stands a little nearer to the crucible, to stay in 6 cells;
the ore is that of level 1 in all carts (WBC2 has upright splinters in two of them).
