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
