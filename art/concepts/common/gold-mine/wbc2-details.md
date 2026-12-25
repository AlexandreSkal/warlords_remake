# Gold Mine, level 1: what the WBC2 original shows (BRG0)

Sources, enlarged by `make_original.py`: the portrait `BRG0i.RLE` (team colour is
red-brown there), the game picture `BRG0.RLE` (team colour is bright green), and, for the
parts level 1 hides, the damaged `BRG0d.RLE` and level 3 `BRG2.RLE`. WBC2 draws a building
from one side only: every picture shows the front right corner, so the back is a guess.

"Front" is the side with the cart, "left" and "right" as seen from the front. Sizes are
in platform widths (P), measured on the sprite. Ours: P = 4.4 m, the scale of the sprite
against the Citadel (14 m), so the drums reach 7.2 m and tower, heap, cart and barrels fit
in 10 m, the 5 cells of `content/mechanics/mine.json`. `scale/blockout.py` follows these
numbers; its check picture lies over the sprite.

From top to bottom. **ID** marks the details that identify it.

| # | Part | Shape | Colour and material | Place and size |
|---|---|---|---|---|
| 1 | **ID** Two winding drums | Big thick upright discs, each with two raised rims and a groove between them, a circle of round holes through the face (eight is a guess) | Dark brown-black iron or tarred wood, worn lighter rims | Side by side on one axle, the highest part; 0.6 P across |
| 2 | **ID** Coil of rope | Thick spool, about ten turns side by side | Light copper-brown rope | On the axle between the drums; 0.2 P across |
| 3 | Axle | Thick round bar, its ends stick out of the frames | Grey iron | From front to back through both drums |
| 4 | **ID** Two winding frames | Each one two short massive square posts with one heavy beam across, like a low gate | Almost black wood; a pale metal strap or pin on each post | One before the front drum, one behind the back drum; 0.5 P high |
| 5 | **ID** Four post shoes | Wide square sleeves round the foot of each post, upper edge cut in a V on the corner | TEAM COLOUR, flat | On the platform; 0.15 P. The fourth one is hidden (guess) |
| 6 | Hanging rope | One straight rope | Light brown | From the coil down through both floors into the shaft |
| 7 | **ID** Upper platform | Square plank floor with a square hole in the middle, thick edge board that sticks out over the posts | Warm orange-brown planks | 0.92 P above the ground, 1 P wide |
| 8 | Upper railing | Four thin flat boards one above the other, six posts a side | Dark grey-brown wood | All round the platform edge; 0.17 P high |
| 9 | **ID** Trough | Short open chute: grey bottom, two wooden side boards | Grey metal or worn wood, red-brown boards | Sticks out at the left side of the platform, almost level, over the tip of the heap |
| 10 | **ID** Spoil heap | Smooth steep cone of loose earth and gravel, rounded tip | Dark red-brown, a little violet | On the ground at the left, touching the tower; 0.88 P wide, 0.75 P high |
| 11 | Corner posts | Four heavy square timbers that lean inwards | Dark red-brown wood | From the ground to the platform; 0.09 P thick |
| 12 | Post feet | The lowest third is thicker, clad in boards | Same wood, darker | All posts (seen on two) |
| 13 | Split board | One lighter board with long cracks and a ragged lower end, nailed upright | Yellow-brown wood | Outside of the front right post, from the ground up to 0.65 P |
| 14 | X brace | Two flat beams crossed | Plain red-brown wood | Front; one on the back too (seen through the hole). Left and right are open |
| 15 | Lower floor | Plank floor with a square hole | Orange-brown planks | 0.1 P above the ground |
| 16 | Shaft | Black square hole in the ground | Black | Under the hole of the lower floor |
| 17 | Lower railing | Like the upper one, a little lower | Dark grey-brown wood | All round the lower floor |
| 18 | **ID** Cart | Open box, 0.5 x 0.27 P, dark metal strip under the rim | Red-brown planks | On the ground before the left half of the front, turned: tongue forwards and to the right |
| 19 | **ID** Rim of the cart | Flat band round the upper edge | TEAM COLOUR (grey in the portrait) | All four edges |
| 20 | **ID** Gold | Heaped lumps, rounded and curved | Bright yellow gold, orange shadows | Fills the cart to over the rim |
| 21 | Wheels of the cart | Four small solid discs, no spokes, dark hub | Brown wood, dark iron | Two on each side |
| 22 | Tongue | Short wooden bar with a dark cross grip at its end | Light brown wood, dark iron | At the right front end of the cart |
| 23 | Barrels | Small round bulging kegs without visible hoops, one larger and one smaller in each pair | Brown wood | Two at the front near the front right corner, two at the right side near its rear end; 0.14 P |

At a glance it is six things: the **two big drums with the rope coil between them** on their
**black frames with coloured shoes**, the **open timber tower with its railed platform**, the
**cone of spoil under the trough**, and the **cart with a coloured rim full of gold**.

Levels 2 and 3 keep all this and push new storeys in under the platform, each one wider;
the heap grows and one more cart comes with each level. So level 1 stands alone.

The four mines in WBC2 share the cart with the coloured rim and the small barrels; each has
its own big shape: gold a timber tower with drums, stone a cut rock, metal a brick furnace,
crystal a standing stone among crystals. The colour in the cart tells what it gives.

Not there: people, door, roof, walls, flag, emblem, rails, lantern, tools.

Guesses: number of holes in the drums; the material of the drums and of the trough; all of
the back; the fourth shoe; the braces of the left and right sides (none drawn).

# Levels 2 and 3 (BRG1, BRG2)

Same sources, enlarged by `make_original.py`: `level-2.png`, `level-2-game.png`, `level-3.png`,
`level-3-game.png` and `levels-game.png`, the three at one scale. The winding gear (parts 1 to 5),
its platform (7, 8) and the cart (18 to 22) have the same size at every level: they give the
scale. Heights and widths below are measured against them; `scale/levels.py` follows them.

| | Level 1 | Level 2 | Level 3 |
|---|---|---|---|
| Railed decks above the ground floor | 1 | 2 | 3 |
| Tops of the decks | 4.05 m | 3.7 and 7.3 m | 2.9, 6.4 and 10.1 m |
| Width of the decks, from below | 4.4 m | 5.3, 4.4 m | 6.0, 5.2, 4.4 m |
| Top of the drums | 7.2 m | 10.4 m | 13.2 m |
| Heap | 3.3 m high | 4.7 m, wider | 5.1 m, wider still |
| Carts full of gold | 1 | 2 | 3 |
| Pairs of barrels | 2 | 3 | 3 |
| Ladders | none | none | 1 in use, spare ones beside it |

## Level 2, new against level 1

| # | Part | Shape | Place |
|---|---|---|---|
| 24 | **ID** Second storey | A wider railed deck like part 7, with the same thick edge and a square hole; the four corner posts go on through it, leaning in | Under the platform of level 1, which now is the top |
| 25 | X brace on each storey | Two flat beams crossed | Front and back, both storeys; left and right open |
| 26 | **ID** Two carts | As parts 18 to 22, both full of gold | Side by side before the front, backs to the tower, tongues away from it, turned a little apart |
| 27 | Trough from the top deck | As part 9, much higher | Left side of the TOP deck |
| 28 | Bigger heap | As part 10 | Same place, 1.4 times as high |
| 29 | Bigger shaft | Black, fills most of the ground floor | Ground |
| 30 | Gap in the lower railing | A way in | Middle of the RIGHT side of the ground floor |
| 31 | Third pair of barrels | A larger and a smaller keg | One pair at the front right corner, one before the gap, one at the rear end of the right side |

Gone: the split board (13).

## Level 3, new against level 2

| # | Part | Shape | Place |
|---|---|---|---|
| 32 | **ID** Third storey | One more and still wider railed deck, low above the ground | Under the two decks of level 2 |
| 33 | Open ground storey | No X brace; the braces stay on the two storeys above | All round |
| 34 | **ID** Three carts | As before | In a fan before the front, the last one past the front right corner |
| 35 | Trough from the MIDDLE deck | As part 9 | Left side; the heap ends just under it |
| 36 | **ID** Ladder | Light wood, about ten rungs | Right side, from the ground to a gap in the railing of the lowest deck |
| 37 | Spare ladders | Two or three short ladders on top of each other, uneven ends | Right side, leaning on the lowest deck near the front right corner |
| 38 | Gap in the lower railing | Middle of the FRONT side | Ground floor |

Guesses: the back of both; what the spare ladders are (a net of crossed light sticks in the
sprite); a grey strip inside the lower storeys of level 3, taken for a brace in shade.

At a glance: count the railed decks and the carts, one, two or three. Our own parts of VC02
(struts, stone feet, bucket, prop, gusset plates) go on at every level. We keep the front
railing open at the carts at every level, as VC02 has it.
