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

- Level 2 (`BAE1`): the same nest and stones; the crag is 1.6 m taller and much wider at the foot, with sharp triangular
  faces, a narrow neck and new boulders. Hardly any roots.
- Level 3 (`BAE2`): the crag of level 2, a rough round rock hood rising behind the nest at the right, and a
  **second, smaller nest** with five or six eggs, lower, at the front right, hanging free.

So the nest and the four stones stay. The crag grows inside the ring of stones, and the right side,
front and behind, must stay free of anything fixed.

## Style

The style `wbc2` speaks of clay walls and iron domes. The original Eyrie has neither, and the style is "the base as
WBC2 draws it": rock stays rock in all three options. Option B ties it to the clay buildings by colour and
by the blue painted iron of the bands.

## How the options were made (T427)

`make_option.sh` draws an option with Codex from `option-prompt.txt` + `option-<a|b|c>.txt`. Use a work folder on the
disk, not `/tmp`. `fix_option.sh` corrected single parts of A and B (`fix-prompt.txt` + `option-<a|b>-fix.txt`).
