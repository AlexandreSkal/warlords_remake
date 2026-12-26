# Catapult: what the WBC2 original shows (ASCA)

Sources: the portrait `humans/catapult-portrait.png` (seen from the front right; its two caps are dark iron,
without a team colour) and the 8 directions of `Asca.rle` at 9x, both from `reverse-engineering/extracted/`;
`ASCAf.RLE` for the shot. Humans, Dwarves, Minotaurs and Dark Dwarves use the same picture. It is really a
**trebuchet**: a counterweight throws, not a spring. The front is the end of the **counterweight**: the arm
swings over it and the shot flies that way. Nobody drives it: it has **no crew**.

Sizes are in wheel diameters (D), measured on the sprite. Ours: D = 0.70 m, the scale of WBC2 against the
Ballista, so the chassis is 3.1 m long, 3.7 m with the sling, 2.7 m wide over the hubs and 2.6 m high at the
caps. `scale/blockout.py` follows these numbers; its views were laid beside six directions of the sprite and match.

From top to bottom and from front to back. **ID** marks the details that identify it.

| # | Part | Shape | Colour and material | Place and size |
|---|---|---|---|---|
| 1 | **ID** Two tower caps | Thick block like a helmet: wider in the middle, narrower on top, four large round bolts on the outer side | TEAM COLOUR all over (dark iron in the portrait), grey bolts | On top of each tower, the highest part; 0.55 D high, 0.6 D long |
| 2 | **ID** Throwing arm | One straight square beam, not thick | Orange-brown wood in the rear half | Along the middle, over the axle; at rest almost level, a little lower behind; 4.3 D long, 3.2 D of it behind the axle |
| 3 | Iron of the arm | Long riveted plates on all sides, one row of rivets | Dark grey iron | From the front end to 1.2 D behind the axle |
| 4 | Tip of the arm | Iron shoe with rivets, a small raised hook on top, a ring below | Dark grey iron | Rear end; 0.5 D long |
| 5 | Cord of the sling | Thin straight cord | Dark brown | From the ring down; 0.5 D |
| 6 | **ID** Sling | Teardrop pouch, narrow above, round below, open on its rear side | Pale straw-yellow leather or cloth (guess) with darker spots | Hangs freely behind the machine; 1.4 D high, 0.66 D wide |
| 7 | **ID** Ball | Smooth round shot | Polished dark grey iron | In the lower half of the pouch, seen in its opening; 0.55 D |
| 8 | Main axle | Round beam from tower to tower with two iron collars beside the arm | Orange-brown wood, dark iron | 3 D over the ground |
| 9 | Axle ends | Thick round iron disc with a wooden end in its middle | Dark iron, orange-brown wood | Outside of each tower, right under the cap; 0.5 D |
| 10 | Hinge of the counterweight | Thick iron cross pin with round wooden ends, two short iron hangers | Dark iron, wood | Under the front end of the arm |
| 11 | **ID** Counterweight | Box as wide as the space between the towers; from the side a triangle on top and a half round belly below | Orange-brown wood | Hangs at the front end of the arm, in front of the axle, over the open chassis; 1.3 D wide, 1.35 D long, 1 D high |
| 12 | Iron of the counterweight | Riveted bands along every edge and one straight band across each side, where triangle and belly meet; a round wooden peg with an iron ring at the top of the triangle | Dark grey iron | Both sides alike |
| 13 | **ID** Stones | Rough grey-white stones filling the box | Pale grey stone | Seen in an iron frame in the sloping front face |
| 14 | **ID** Two towers | A narrow post on top that opens downwards into four raking planks with gaps, like a fan; flat seen from the front, 0.27 D thick | Dark brown wood, darker than the rest | One on each side beam, a little before the middle; 0.45 D wide on top, 1.7 D at the foot |
| 15 | Bands of the towers | Two thin iron bands with bolts at the corners | Dark iron | One where the planks part, one 0.5 D higher |
| 16 | **ID** Half-moon plates | Thick iron plate, straight below and half round above, edge raised, rivets along the edge; in its middle a relief of a boss and four arcs, like a cross in a ring (guess) | Black iron | Outside of both side beams at the foot of the tower, between the wheels; 1.75 D long, 0.9 D high |
| 17 | Winch roller | Round roller in two smooth pale halves with a small gap in the middle, iron rings, wooden ends | Pale grey-beige: bare worn wood or rope wound tightly (guess) | Across the machine behind the towers, on the side beams |
| 18 | Ends of the winch | Thick iron disc with a wooden end, in an iron bearing; one upright pin like a lever at each side | Dark iron, wood | Over the side beams; pin 0.65 D high |
| 19 | Side beams | Two long square beams, open frame between them | Orange-brown wood | Whole length, at the height of the wheel tops |
| 20 | Cross beams | Three square beams with large gaps, the ground seen through them | Orange-brown wood | Between the towers |
| 21 | End beams | One thick beam at each end, bare on top | Bright orange-brown wood | Front and rear |
| 22 | **ID** Armoured ends | Iron plates over the outer side of the end beams, three or four rows of large round rivets; the lower edge bends outwards like a plough | Grey iron | Front and rear alike, between the wheels; 0.9 D high |
| 23 | Corner plates | Taller, thicker iron plate over each of the four corners, two columns of rivets, top folded over the beam | Grey iron | Both ends of each armoured end; 0.5 D wide |
| 24 | Rings | Thick iron ring in an eye | Grey iron | Three: on both rear corner plates and on the LEFT front one (right side of a picture seen from the front) |
| 25 | **ID** Four wheels | Very wide like drums, all of one size | Smooth grey steel tread | At the four corners, outside the beams; tread 0.55 D wide |
| 26 | Wheel faces | Solid wooden disc of three planks in an iron rim with about twelve studs | Orange-brown wood, dark iron | Outside of each wheel |
| 27 | Hubs | Round iron hub with a flat pin across it, pointed at both ends | Grey iron | Middle of each wheel |

They come down to six at a glance: the **long arm with the yellow teardrop sling and its iron ball**, the
**round-bellied counterweight full of stones** between the towers, the **two fan-shaped towers with coloured
caps**, the **half-moon iron plates**, the **riveted plough ends** and the **drum wheels**.

The shot (`ASCAf.RLE`): the counterweight falls, the arm turns over the axle, the sling flies out at the top
and goes on to the front; towers, winch and chassis stay still. Arm, counterweight (it swings on its hinge) and
sling move apart. In WBC2 it can also pick up and throw cows.

Not there: crew, seat, shield, flag, emblem of a race, draught pole, spokes, spare balls, ladder.

Guesses: the material of the sling and of the roller; the relief on the half-moons; the number of planks in a
tower (three to five in the pictures); the ring missing at the right front corner; the underside.

The prompts of the options are `option-prompt.txt` with `option-<a|b|c>.txt`: they say `KEEP`, `ADAPT` or
`REPLACE` for each number of this list. `make_option.sh` sends them; `fix_option.sh` corrects a picture and keeps its scale.
