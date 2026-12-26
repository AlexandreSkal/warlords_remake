# Dwarf Mortar: what the WBC2 original shows (BWMO)

Sources, decoded with `reverse-engineering/scripts/rle_sprite.py` (`make_original.py` enlarges
them): `BWMO.RLE` (finished), `BWMOz.RLE` (three construction stages, which show the barrel bare and the
frame empty), `BWMOi.RLE` (portrait, seen lower and more from the side; its band is copper instead of team
colour). One view only. **There is no picture of the back.** No levels. It is a building that shoots
(range 16, crushing), 125 gold and 125 stone, and needs the Furnace of level 3.

It is a machine, not a house: a fat kettle-shaped barrel that stands upright between two long beams, with a
furnace behind it. The front ends of the beams point to the lower left, the furnace is at the upper right.

Metres are ours, at the scale of the Armory sprite (14.8 pixels a metre): 6.4 x 6.4 m on the ground with the
machine turned 45 degrees, 5.3 m high, barrel 3.4 m wide. Cells: 4 x 3 (8 x 6 m). A dwarf is 2.24 m (T420).

**ID** marks the details that identify it.

| # | Part | Shape | Colour and material | Place and size |
|---|---|---|---|---|
| 1 | **ID** Mouth | Thick round lip around a wide black hole that looks straight up | Dark, almost black iron | Top of the barrel; 2.3 m wide outside, 1.7 m inside |
| 2 | **ID** Spikes | Twelve straight thin cones, pointing outwards all around the lip, those in front a little down | Pale worn steel; dark in the shade at the front | Even distances; 0.55 m long |
| 3 | **ID** Brass mantle | Smooth sheet around the neck, lower edge a zigzag of large points | Yellow brass, darker at the left, bright shine at the right, spots of tarnish | From the lip down to the band; about ten points around, three to four seen |
| 4 | **ID** Team band | Broad zigzag band, both edges parallel to the points of the mantle, touching it | **Team colour** (copper in the portrait) | Under the mantle, all around; 0.65 m high |
| 5 | **ID** Barrel | One smooth egg, widest below the middle, narrower to the mouth; no ribs, no seams | Bare dark grey iron with a soft shine | 3.4 m wide, 3.3 m from hoop to lip |
| 6 | Hoop | Thin line around the barrel | Yellow brass | Where egg and bowl meet, below the axle |
| 7 | Rivets | Small round heads, one row above and one below the hoop | Pale steel | About 24 in each row |
| 8 | Bowl | Round bottom, hangs free between the beams | Very dark brown-black | Below the hoop |
| 9 | **ID** Two trunnions | Short thick horizontal drums with a stepped round cap: a large disc and a smaller one on it | Dark grey iron, pale edges | One at each side of the barrel, at its widest; 1.1 m across |
| 10 | Two brackets | Upright blocks, a little wider at the foot, that carry the trunnions; pale bolts on top, seen only in the first stage | Dark grey iron plates | On the beams, near their front ends |
| 11 | **ID** Two beams | Long heavy square timbers, parallel; thickest at the bracket, then a slight bend and straight to the back | Orange-brown new wood with clear grain | Left and right of the barrel; 5.3 m long, 0.8 m thick |
| 12 | Front ends | A square block, then a notch with a lower piece of wood, then the full beam | Same wood | First 0.85 m of each beam |
| 13 | Axle ends | Short thick round disc | Dark grey iron | Outer face of each beam, below the bracket; 0.8 m across |
| 14 | Knob on the beam | Small round head | Copper | On top of the near beam, right behind the bracket |
| 15 | **ID** Furnace | Upright box; at the back end a lower shoulder with a slope | Dark red-brown, painted wood or leather over iron | Between the beams, close behind the barrel; 1.7 m long and 0.35 m of shoulder, 1.6 m wide, 2.4 m high |
| 16 | Grate | Flat plate with rows of round holes that glow | Grey iron, orange glow | Covers most of the top of the furnace; about five by four holes |
| 17 | Large knobs | Two round heads | Shiny copper | On the top, at the back end beside the grate |
| 18 | **ID** Three hoses | Thick ribbed pipes, bent at the top, hanging down side by side | Black to dark grey, ribbed; shine on the bends | On the side of the furnace over the near beam; 0.35 m thick |
| 19 | Collars | Short round collars where the hoses leave the box | Brass and copper | At the upper edge of the furnace, one each |

What identifies it, first to last: the **egg barrel with a mouth full of spikes** (1, 2, 5); the
**two zigzags**, brass over team colour (3, 4); the **round trunnions** (9) on **two long beams** (11); the
**furnace with three black hoses** (15, 18).

Not there: clay walls, dome, windows, door, wheels, smoke, crew, bombs, banner, emblem, base plate. So the
clay of the style `wbc2` has no place in option A: bare iron with a little rust, orange copper and blue paint tie
it to the base.

Guesses: the back (the furnace with its sloping shoulder in front, the barrel above it, no door); the same
three hoses on the hidden side; 7 has equal rows all around; 8 is a rounded bowl; 14 may be a bolt; 15 may be the
bellows; whether the barrel turns on its trunnions (in WBC2 it never moves).

## How the options were made (T465)

`make_option.sh` draws an option with Codex from `option-prompt.txt` + `option-<a|b|c>.txt`. The prompts
say `KEEP`, `ADAPT` or `REPLACE` for each number of this list. Scale guide: `scale/blockout.py`, whose view
of 44 degrees was laid beside the sprite; `modern-*.png` is the guide of option C (barrel leaning 14 degrees to the
front, three bombs on a sleeper).
`fix_option.sh` corrects a drawn option (`fix-prompt.txt` + `option-*-fix.txt`). The image tool did not keep the size of
the dwarves against the machine from words, so `layout_option.sh` lays the machine of the sheet over the guide and
has that collage painted (`layout-prompt.txt`): this gave the right size at the first try.

## Sides and stages (T471)

`stages/stages.py` takes the solid of VA02 apart; `stages/render_all.sh` renders everything and runs
`check_sides.py`. A part is there or not, so nothing moves from one stage to the next.

| Stage | There | WBC2 (`BWMOz.RLE`) |
|---|---|---|
| 1, foundation | Both beams with axle ends and knobs, both brackets with an open seat, the bowl with its hoop, a bed of rammed clay inside it, the case of the furnace up to 0.55 m | First stage; there the brackets are square blocks with bolts on top and the furnace has not begun |
| 2, half built | The bare barrel with its trunnions, neck open; the case of the furnace up to 2.24 m, open | Second stage; the furnace of the third stage has begun, without lid, grate and hoses |

New are only the insides that the finished machine hides. The brackets are cut out for the drum and for the barrel,
which runs through them in VA02: the same pieces can serve a barrel that moves.
In stage 1 the barrel waits beside the machine; in stage 2 the crane holds the mouth with its spikes, and band, mantle, lid
with grate and knobs, and the six hoses wait on the ground. Timber: a crib under the bowl, two spreaders between the beams, stakes
(stage 1), a trestle at the far beam that grows, a low one at the furnace and two ladders (stage 2).
Crane, stock and Smiths are only in the concepts. The Smiths have the size of the match (T420): 2.24 m.
