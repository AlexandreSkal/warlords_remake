# Firebat: what the WBC2 original shows (AAFB)

Sources, enlarged by `make_original.py`: the portrait (diving to the lower left) and the sprites
`AAFB.RLE` (flight, 8 directions), `AAFBf.RLE` (attack), `AAFBd.RLE` (death). A red bat with a
fat striped body. **No rider, no saddle, no armour, and no legs are ever seen.** In WBC2 the Dark
Dwarves and the Daemons train it; the Dwarves do not (the owner opened it for them in the Hub).

Sizes are parts of the span (S), measured on the sprite. The Eagle spans 114 pixels there and
2.6 m in our game; the Firebat spans 116, so S = 2.6 m. From front to back; **ID** identifies it.

| # | Part | Shape | Colour and material | Place and size |
|---|---|---|---|---|
| 1 | Muzzle | Short, blunt wedge, narrower than the skull | Brightest red of the head | Front of the head; 0.04 S |
| 2 | Mouth | A dark line below the muzzle; opens to spit | Dark | Under the muzzle |
| 3 | Skull | Small, wedge-shaped, widest at the ears | Red, mottled with black | 0.06 S wide, 0.1 S long with the muzzle |
| 4 | Eyes | Small dark patches | Almost black | Sides of the skull, behind the muzzle |
| 5 | **ID** Ears | Two, large, narrow, pointed, spread outward and up like horns | Red front, black edge | Back corners of the skull; 0.05 S long |
| 6 | Neck | Short, thick, a little narrower than the skull | Dark red, black patches, black below | Between skull and wing roots; 0.04 S |
| 7 | **ID** Body | Fat smooth egg, widest behind the wing roots, blunt round rear end | Bright red | 0.25 S long, 0.14 S wide; hangs behind the wings |
| 8 | **ID** Back stripe | One long spindle, pointed at both ends | **Team colour** (green in the game; red in the portrait) | Middle of the back, from the wing roots to near the rear end; 0.025 S wide |
| 9 | Red bands of the back | One plain band on each side of the back stripe | Bright red | 0.02 S wide each |
| 10 | **ID** Black stripes | Two curved lines that follow the egg from the shoulders to the rear end, one each side | Black | Between back and flanks; 0.015 S wide |
| 11 | Flanks | Bulging panels outside the black stripes, uneven outer edge | Darker red, a little orange in the portrait | Both sides |
| 12 | Belly | Only its edge is seen | Black | Below |
| 13 | Rear end | Rounded, with a tiny dark point; no tail | Black point | 0.01 S |
| 14 | **ID** Wing arm | One thick straight bone along the whole front edge, a slight bend at the wrist | Black | From the shoulder to the tip; 0.02 S thick |
| 15 | **ID** Wing skin | One sheet of bat skin | Bright red, mottled with black, darker at the bones and near the tip | Behind the arm; each wing 0.43 S long, 0.17 S deep at the finger |
| 16 | **ID** Finger bone | **One** thick straight bone, square to the arm, from the wrist to the longest point of the rear edge | Black | Half way along the wing |
| 17 | **ID** Rear edge | Deep hollow scallops between three points: a small one near the body, the longest at the finger, a small one in the outer half | Red with a thin black rim | Whole rear edge |
| 18 | Wrist claw | One short thumb, bent, pointing forward | Red with a dark root | Where the finger meets the arm; 0.04 S |
| 19 | Wing tip | The bare arm runs on past the skin in a long thin point | Black | Last 0.05 S |

At a glance: **all red and black**, **fat striped egg of a body with the team stripe on its back**,
**horn-like ears**, **scalloped wings with a black arm and one black finger bone**.

Movement: always in the air; wings from a high U to a low V. In the attack the head reaches forward
and spits a small ball of fire, orange and red, a little smaller than the head (frames 5 and 6 of 16).
In death it bursts in a ball of fire and embers. The fire is an effect, not a part of the body.

Guesses: the skin of the body is smooth or has very short fur; the eyes; teeth; the belly and the
underside of the wings, taken as the same colours, darker; legs, never seen, taken as two tiny feet
folded flat against the belly, or none.
