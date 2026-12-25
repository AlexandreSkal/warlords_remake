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
