# Dwarf Armory: what the WBC2 original shows (BAAR)

Sources, decoded with `reverse-engineering/scripts/rle_sprite.py` (`make_original.py` enlarges
them): `BAAR.RLE` (finished, 232 x 205), `BAARz.RLE` (three construction stages), `BAARi.RLE`
(portrait, door frame in its neutral cream). One view only, turned 45 degrees: the door side
looks to the lower left. **There is no picture of the back.** WBC2 gives the Armory no levels
of its own, so level 1 is the whole building; room to grow means the free corners of its cells.

Plan, read from the sprite and the first construction stage: a round building with four equal
sides. At each corner stands a big pillar; over the middle of each side hangs a small turret;
at the foot of each side is a half height buttress, and on the front the door takes its place.

Metres are ours: 11.6 m across two opposite pillars, to stay in the 6 x 6 cells (12 m); the rest
follows the sprite. Whole building 12 m high, more than eight dwarves (1.40 m).

**ID** marks the details that identify it.

| # | Part | Shape | Colour and material | Place and size |
|---|---|---|---|---|
| 1 | **ID** Main dome | One huge smooth half ball, no ribs, spike or plates | Dark polished iron, broad white shine, specks of orange-brown rust in the middle | Covers the whole top; 6.1 m wide, 2.8 m high |
| 2 | Joint | Thin black shadow | Black | Under the dome |
| 3 | Rim | Thin raised ring, rough | Pale tan, the lightest line of the wall | Top edge of the wall |
| 4 | **ID** Balls of the upper turrets | Smooth half ball, as wide as the turret, thin pale tan ring under it | Iron as 1, white shine, a little rust | Four; their tops are level with the top of the dome or a little above |
| 5 | **ID** Upper turrets | Round shafts half sunk in wall and dome; the lower end tapers to a point and melts into the wall (no bracket) | Smoother and darker brown than the wall | One over the middle of each side; 1.5 m wide, 5 m high |
| 6 | Windows of the upper turrets | Tall almond, thick raised frame round a black slot | Frame orange copper | Two on each turret, one above the other, facing outwards; 0.85 m high |
| 7 | **ID** Main wall | Round, much wider at the bottom | Ochre-brown clay or rough stone in irregular, wavy, nearly level layers, deep creases; no blocks | 8 m wide below, 6.2 m above; top at 8.9 m |
| 8 | Rows of windows | As 6 | As 6 | Four side by side on each side of the building, above the door; 1 m high |
| 9 | **ID** Balls of the corner pillars | As 4, larger, thin pale ring under it | As 4 | 1.9 m wide, at half the height of the building |
| 10 | **ID** Corner pillars | Thick round pillars, wider below, leaning in against the wall | Brown | Four, at the corners; 2.4 m wide at the foot, 5.9 m high without the ball |
| 11 | Pillar window | As 6 | As 6 | One on each pillar, facing outwards, near the top |
| 12 | Pillar seam | Level line; the lower part is a little thicker | Upper third darker and smooth, lower part paler and grainy | At two thirds of the pillar |
| 13 | Skirt | Sloping foot of the wall in flat panels, spreading outwards | Paler, smoother brown than the wall | All around between the pillars; 2.2 m high |
| 14 | Half buttresses | Rounded half cone, leaning on the wall | As 12, grainy | One in the middle of each side but the front; 2.4 m high (seen on one side, two more in the first stage) |
| 15 | **ID** Door frame | About 14 thick rough blocks: two sides leaning in a little, flat arch with slanted shoulders | **Team colour**; cream stone in the portrait | On the front, leaning back with the wall; 2.4 m wide, 2.9 m high |
| 16 | Door | Tall closed double door of upright planks | Very dark brown wood | In the frame |
| 17 | Two skulls | Small pale skulls side by side, with jaw, like door knockers | Bone | Middle of the door |
| 18 | Ramp | Broad slab with three or four soft worn steps, like waves; solid sides | Pale sand-coloured stone, the brightest large surface | From the door down to the ground; 2.3 m wide, 0.85 m high |
| 19 | **ID** Weapon racks | Two low rails below, one rail above, a row of upright spears or blades with dark points | Dark wood, dark iron | Two: one in front of each pillar beside the door, parallel to the front; 1.9 m long, 2.3 m high with the points |

What identifies it, first to last: the big bare **iron dome**; the **eight small iron balls**, four
high and four at half height, on turrets and on leaning corner pillars; the wide brown **layered
wall** that narrows upwards; the **door frame in the team colour** with its pale ramp; the
**weapon racks**; the orange **almond windows**.

Not there: banner, flag, anvil, chimney, smoke, battlement, tiles, visible bricks, crates.

Guesses: the back is like the right side (buttress, no door, no rack); the fourth pillar and the
turret behind are like the others (their balls show); 17 is read as skulls, it is 6 pixels wide;
the arms in 19 are read as spears; the wall is clay or layered stone (the stages show thick, plain
brown walls); 13 may be the lowest layer of the wall.

## How the three options were made (T362)

The prompts (`option-prompt.txt` + `option-<a|b|c>.txt`) say for every part keep, adapt or replace.
Codex and Antigravity had no image quota, so `solid/armory.py` builds the same three lists as
Blender solids, on the measures of `scale/blockout.py`; `solid/render_all.sh` renders every picture.

## Final concept (T366)

`character/character.py` refines option A on the same solid. The 19 parts were checked again: all there.

## Sides and stages (T376)

`stages/stages.py` takes the solid of VA02 apart; `stages/render_all.sh` renders everything and runs
`check_sides.py`. What is under work is the finished surface cut at a height, so nothing moves.
The buttresses [14] now reach the ground: in VA02 their outer edge hung 7 cm above it.

| Stage | There | WBC2 (`BAARz.RLE`) |
|---|---|---|
| 1, foundation | Hollow clay foot 1.3 m high, stumps of the four pillars and three buttresses, ramp and threshold; two pillars in round moulds, planks over the other two | First stage, lower: there the pillars are already half high |
| 2, half built | Foot, buttresses, pillars without balls, wall open at 6 m, rows of windows, blue door frame on its centering, half an upper floor, three bays of scaffold, two shutters, gangway | Second stage, with the frame and windows of the third |

The weapon racks [19] are loose props: out of the four sides, alone in `views/body` `racks.png`.
The crane, the stock and the Smiths are only in the concepts, outside the 12 m of cells.
