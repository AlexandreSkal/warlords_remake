# Dwarf Tower: what the WBC2 original shows (BWTD)

Sources, all decoded with `reverse-engineering/scripts/rle_sprite.py`:
`BWTD.RLE` (finished, 184 x 173), `BWTDz.RLE` (three construction stages),
`BWTDi.RLE` and `icons/buildings/BWTD.png` (portrait, without team colour).
The picture is one view from the front, about 30 degrees from above. **There is
no picture of the back.** The tower has no levels in WBC2.

Metres are ours: the foot is set to 4.2 m so that the widest ring stays inside
the 3 x 3 cells (6 m). Everything else follows the proportions of the sprite.
Whole tower: 11.5 m high, 4.9 m at its widest, about 2.7 times as high as its foot is wide.

From top to bottom. **ID** marks the details that identify it.

| # | Part | Shape | Colour and material | Place and size |
|---|---|---|---|---|
| 1 | **ID** Dome | Smooth bare ball, a little more than a half sphere, no spike, no rim, no ribs | Dark polished iron, one white highlight, a few brown rust stains at the upper left | Covers the whole top, as wide as the wall under it; 3.4 m wide, 1.9 m high |
| 2 | Shadow line | Thin dark joint | Black | Where dome meets wall |
| 3 | Upper drum | Round wall, a little wider at the bottom | Rough grainy ochre-brown, like rammed clay or coarse stone; no visible blocks | 3.4 to 3.7 m wide, 2.2 m high |
| 4 | **ID** Upper windows | Tall narrow almonds, pointed at both ends, a thick raised frame round a black slot | Frame bright orange copper; slot black | One ring of 8 at equal distances (3 in front, 2 seen from the side; the 3 behind are a guess), right above the brackets; 1.0 x 0.45 m |
| 5 | **ID** Upper bracket ring | Separate broad upright posts with narrow dark gaps (a gap is about a fifth of a post), leaning a little outwards like a crown, wider than the wall; open behind | Brown, a little darker than the wall and just as warm, vertical grain (wood is a guess) | About 24 around (7 clear in front); 1.0 m high, ring 4.4 m wide |
| 6 | Caps of the upper brackets | One small square block on each post, narrower than the post | The same brown, a little paler | About 0.34 m on a post 0.48 m wide, on the top end of each post |
| 7 | **ID** Upper team band | Smooth flat hoop, slightly proud of the wall | Team colour (tan in the portrait) | Right under the brackets, all around; 0.5 m high |
| 8 | Middle drum | Round wall, wider at the bottom | As 3 | 3.8 to 4.0 m wide; 1.0 m of bare wall between band and windows |
| 9 | **ID** Lower windows | As 4, a little larger | As 4 | Ring of 8, straight under the upper ones; 1.2 x 0.5 m |
| 10 | **ID** Lower bracket ring | As 5, the widest part of the tower | As 5 | About 24; 1.2 m high, ring 4.9 m wide |
| 11 | Caps of the lower brackets | As 6 | As 6 | As 6 |
| 12 | **ID** Lower team band | As 7 | As 7 | Right under the lower brackets; 0.55 m high |
| 13 | Foot | Plain round wall, almost straight | As 3, a little darker | 4.2 m wide, 1.5 m high; stands straight on the ground, no plinth, no steps |

Six details identify it: the bare iron **dome**; the **two equal storeys** one on
the other, narrower upwards; the two **crowns of leaning brackets with pale
caps**; the two rings of **orange almond windows**; the two **bands in the team
colour**, one under each crown; the bare round **brown wall**.

Not there: door, banner, flag, emblem, ladder, stairs, weapon, archer, battlement
on the roof, props on the ground.

Guesses: the back is like the front; the gaps between the brackets are open down to
the band; brackets are wood, bands are painted metal, walls are clay (the stages in
`BWTDz` show a thick hollow brown wall and pale cut blocks lying at the foot).

## Round 2 (T339, 2026-12-25)

The owner did not accept VA01, VB01 and VC01 and asked for a concept closer to the
Citadel VA02 (ochre clay, blue iron ring) or VA06 (granite, ribbed iron domes, slate).
VA01 beside the enlarged sprite showed what had been lost:

- Parts 5 and 10: the posts were too narrow and too far apart, so the crowns looked like
  a fence; in the original they are broad and nearly touch.
- Parts 6 and 11: the blocks were as wide as the posts or wider; they are small.
- Colour: posts and blocks were grey-brown; the original is one family of warm browns.

`scale/blockout.py` had the same error in posts and blocks and is corrected (posts 0.48 m,
blocks 0.34 m). `modern-*.png` is the guide of option C, with slate skirts and a stair
turret; it reaches 2.95 m from the middle, inside the 3 x 3 cells. Prompts: `round-2/`.
Citadel look: VA02 for option A, VA06 for B and C.

## Final concept (T340, 2026-12-25)

The owner picked VA02. `character/tower.py` is the solid with materials, all 13 parts;
the numbers in its comments are those of the table. Bands are 0.55 and 0.50 m high again.
