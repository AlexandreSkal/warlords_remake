# Dwarf Eyrie: what the WBC2 original shows (BAE0)

Sources, decoded with `reverse-engineering/scripts/rle_sprite.py` (`make_original.py` enlarges them):
`Bae0.rle` (finished, 143 x 154 without its shadow), `BAE0z.RLE` (three construction stages), `BAE0i.RLE`
(portrait, without the team colour), `Bae1.rle` and `Bae2.rle` (levels 2 and 3). One view only. **There is no
picture of the back.** Every race builds this same Eyrie. The Dwarves train the Eagle here, then the
Griffon (level 2) and the Dragon (level 3).

It is not masonry: a **natural crag** with a **giant nest** on it. Nothing is built but the four painted stones.

Metres are ours, at the scale of the Armory sprite (14.8 pixels a metre): crag 5.4 m wide, nest 5.2 m
across, eggs 7.3 m high (more than five dwarves of 1.40 m). The stones stand in the outer cells of the 5 x 3 plot (10 x 6 m).

**ID** marks the details that identify it.

| # | Part | Shape | Colour and material | Place and size |
|---|---|---|---|---|
| 1 | **ID** Six eggs | Smooth eggs standing on end, points up, crowded together | White, pale grey in the shade | In the hole of the nest: one behind and highest, one in the middle, one left, one right, two in front; 0.85 m wide, 1.2 m high, tips above the rim |
| 2 | Spots of the eggs | A few small dots and dashes, on the front left egg one larger | Clear blue | On each egg; not the team colour, the portrait has them too, darker |
| 3 | **ID** Nest | Thick round ring, like a bread ring, smooth outline, no loose ends | Golden straw, orange-tan; brown on the far side and in the hole | On top of the crag; 5.2 m across, ring 1.6 m thick, hole 2.3 m |
| 4 | Strands of the nest | Long fine straws side by side, all run from the hole over the ring and down | Pale gold and brown streaks | All around the ring |
| 5 | Bald patches | Ragged grey spots where the straw is missing | Dark grey rock | Under edge of the ring: a large one front right, small ones front left and at the far left |
| 6 | **ID** Overhang | The nest sits off the middle: hangs free over the crag at the left, nearly flush at the right | - | 1.4 m free at the left |
| 7 | Neck of the crag | Rough upright column, flat upright edge at the right | Dark grey-brown rock | Under the nest; 3.6 m wide, a little right of the middle |
| 8 | Splinter | Thin upright slab standing apart from the neck | As 7 | Right edge, just under the nest; 0.4 m wide |
| 9 | **ID** Crag | Natural rock in thick tilted slabs, lying like folds from upper left to lower right, deep black cracks between them; a step like a shoulder at the left | Grey-brown, warmer and lighter where lit, no green | From the ground to the nest; 5.4 m wide, shoulder at 4 m |
| 10 | Bulge | Rounded hump at the right side | As 9 | Right, at half height |
| 11 | **ID** Dry roots | Tufts of thin strands, narrow above, spreading and hanging down | Rust-brown | About nine: two right under the nest, one below them, one large in the middle, one small beside it, one tiny, two at the left edge, one bushy at the right edge standing out from the rock; 0.4 to 1.3 m long |
| 12 | Foot | Broad smooth lumps with folded cracks; one round boss | Lighter grey-brown than 9 | Front, right half |
| 13 | Fallen boulders | Sharp broken blocks: one upright and pointed, one small, one large and square, one flat | The lightest rock | Around the foot in front: far left, left, middle left, right |
| 14 | **ID** Four standing stones | Rough stones with a point; three round like eggs, the front left one square with a pyramid top and the tallest | Grey-brown rock | Free on the ground in a half ring before the crag: far left, front left, front right, far right; 1.1 m wide, 1.35 to 1.75 m high |
| 15 | **ID** Band of the stones | Narrow stripe right around, just above the middle | **Team colour** (the stones are plain ochre in the portrait) | One on each stone, 0.15 m high |

What identifies it, first to last: the **golden straw ring** with the **six white eggs**; the **dark slabby crag** under
it, with the nest **hanging over at the left**; the hanging **rust-brown roots**; the **four pointed stones with a
band in the team colour**.

Not there: door, window, stairs, ladder, wood, clay wall, iron, dome, banner, fire, smoke, bird, feathers, bones, grass.

Guesses: the back (bare crag to the ground, no stones; a full ring would show one behind the crag); 5 is
read as rock seen through thin straw; 11 may be dry grass or creepers instead of roots.

## Levels

Level 1 is the table above. Levels 2 and 3 are that Eyrie raised on the same plot. Sizes at the same 14.8 pixels a metre,
from `Bae1.rle` (143 x 178) and `Bae2.rle` (144 x 193). The four stones with their bands (14, 15) stand at the very
same pixels at all levels, and the first nest with its six eggs and bald patches (1 to 6) is the same one, only higher.

### Level 2 (`BAE1`)

| # | Part | Shape | Colour and material | Place and size | Against level 1 |
|---|---|---|---|---|---|
| 21 | **ID** Higher nest | As 1 to 6 | As 1 to 6 | 1.6 m higher (24 pixels), at the same place across | raised |
| 22 | **ID** Pointed crag | Tall wedges with flat three-cornered faces side by side; the one at the front left clearest, its point at two thirds of the height; both sides fall in one steep slope from the neck to the ground | Grey-brown rock as 9; the front left face lighter | From the ground to the neck; 6 m wide at the foot | new, in place of the folds of 9, the bulge 10, the foot and boss 12 |
| 23 | **ID** Narrow neck | Folded slabs as 7, pinched in the middle, wider again right under the nest | As 7 | Between the points of 22 and the nest, 2.7 m wide | what is left to see of the crag of level 1 |
| 24 | Splinter | As 8 | As 8 | Right of the neck, now at its foot | raised |
| 25 | **ID** Three large boulders | A flat slab pointing left; a big block with a flat top; a rounded one split by a crack | The right one the palest rock, with rusty specks | Far left; far right, almost at the stone; in front of the middle, between the two front stones | new, in place of the four of 13 |
| 26 | Roots | As 11, thin and pale | As 11 | Six small tufts: under the nest, on the neck, at the point of 22, two in the middle, one at the right | fewer |

New against level 1 at a glance: **a tall pointed crag with a narrow neck**; level 1 is a squat stack of folds.

### Level 3 (`BAE2`)

| # | Part | Shape | Colour and material | Place and size | Against level 2 |
|---|---|---|---|---|---|
| 27 | **ID** Hood | Rough round shell of overlapping plates, open to the front left, like a hand behind the nest | Grey-brown rock as 9, a little lighter | Behind and right of the first nest, coming down between the two nests; 3.9 m wide, about 2.4 m above the ring | new |
| 28 | **ID** Second nest | As 3 to 5, smaller; four bald patches in a row under its front edge | As 3 | Lower, at the front right, in front of the first; 4.3 m across, hangs free over the foot | new |
| 29 | **ID** Its eggs | As 1 and 2; **five**: one behind and highest, one in the middle, one left, one right, one in front | As 1, a little greyer | In the hole of 28 | new |
| 30 | Ledge | A dark lump of rock | As 7 | Under 28, joins it to the neck | new |
| 31 | Roots | As 26 | As 11 | Only two: on the neck, at the point of 22 | fewer |

Crag, boulders and splinter are those of level 2 (the ledge hides the splinter).
New against level 2 at a glance: **two nests and a rock hood**.

Guesses: the back of all levels (at level 2 the same wedges all round; at level 3 the hood stands on a pillar of
rock); the depth of the second nest; five eggs in it, a sixth could hide behind.

## Style

The style `wbc2` speaks of clay walls and iron domes. The original Eyrie has neither, and the style is "the base as
WBC2 draws it": rock stays rock in all three options. Option B ties it to the clay buildings by colour and
by the blue painted iron of the bands.

## How the options were made (T427)

`make_option.sh` draws an option with Codex from `option-prompt.txt` + `option-<a|b|c>.txt`. Use a work folder on the
disk, not `/tmp`. `fix_option.sh` corrected single parts of A and B (`fix-prompt.txt` + `option-<a|b>-fix.txt`).

## The final concept and its levels (T428)

Not drawn but modelled: `character/eyrie.py` builds the solid of each level from option A (VA01) and renders it,
`character/render_level.sh` runs it all, `character/compare_levels.sh` puts the levels side by side. What two levels share is
the same piece with the same seed, so sides, construction stages and the upgrades can come from the same solid.

## Sides and stages (T439)

`stages/stages.py` puts the approved solids of the concepts before four cameras and takes level 1 apart;
`stages/render_all.sh` renders everything and runs `check_sides.py`. Nothing moves from one picture to the next.

| Stage | There | WBC2 (`BAE0z.RLE`) |
|---|---|---|
| 1, foundation | The whole crag with roots and boulders and the four stones with their bands, bare top without nest; ours: raking props, one bay of scaffold at the shoulder, a ladder to the top | First stage: the same crag, no timber |
| 2, half built | The same, and the nest begun as a round pad of straw, 2.5 m across; ours: two high bays with gangways | Second stage: the same pad, no timber |

WBC2 has a third picture, the full nest without eggs: a moment for the construction animation. In stage 2 the six eggs
wait on the ground in two trays of straw, with sheaves for the ring; in stage 1 slabs of rock wait. The crane lifts a slab, then sheaves.
The pad is higher in the middle than the floor of the finished nest: the ring and the eggs press it down.
Crane, stock and Smiths are only in the concepts. The Smiths have the size of the match (T420), 2.24 m in art metres.

Levels 2 and 3 are only raised from the level below, so they have no stages. WBC2 shows one side only: front and the part of the
left and right sides that its camera sees follow it; the backs, the far half of both sides, the pillar under the hood and the depth
of the second nest are guesses.
