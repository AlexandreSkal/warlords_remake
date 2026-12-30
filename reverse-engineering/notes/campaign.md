# Campaign map (Etheria)

Extracted by `scripts/parse_campaign.py` (T097). Shown in the Hub at
`/world/etheria`.

## Files

- `Data/Etheria.cmp`: 67 provinces, one 0x104C-byte record each, loaded by
  FUN_00578000. A saved campaign stores the same records.
- `Data/Etheria.prv`: 800x600 province index map, one byte per pixel, stored
  column by column (index = x * 600 + y). 255 is sea or border.
- `English/Etheria.cfg`: `CAMP_PROVNAME_nnn`, `CAMP_PROVDESC_nnn`, and per
  battle `CAMP_SCENRULk_nnn` (rules) and `CAMP_SCENVICk_nnn` (victory).
- `English/Text/Camp_BG_on.bmp` (Text.xcr): the 800x600 map art.

## Record layout (offsets confirmed in code)

| Offset | Type | Meaning | Evidence |
|---|---|---|---|
| 0x000 | char[64] | name | FUN_00578000 |
| 0x040 | char[] | description | FUN_00578000 |
| 0x140 | short x, y | label position on the 800x600 map | FUN_005791e0 |
| 0x144 | short | owner race, -1 neutral; capitals only in the template | FUN_005786d0, FUN_00578770 |
| 0x146 | short | 1 for a race capital | data |
| 0x14A | short | race at the start of the campaign | data (matches capitals) |
| 0x158 | short[8] | neighbouring provinces | FUN_00578830 |
| 0x168 | short | number of neighbours | FUN_00578830 |
| 0x424 + k*0x3B4 | char[] | battle k rules text | FUN_00578000 |
| 0x4A4 + k*0x3B4 | char[] | battle k victory text | FUN_00578000 |
| 0x1040 | short | tribute in crowns, summed per owner | FUN_00578970 |
| 0x1042 | short | bonus type, Game.txt [0683 + type] | FUN_00578c30 (type 11) |
| 0x1044 | int | bonus value; Army.cfg unit index for type 11 | FUN_00578c30 |
| 0x1048 | short | unknown, 30 on capitals, 2 to 60 elsewhere | FUN_005789b0 |

Race order: Humans, Dwarves, Undead, Barbarians, Minotaurs, Orcs, High
Elves, Wood Elves, Dark Elves, Fey, Dark Dwarves, Daemons (Army.cfg).
A capital has bonus type 0 and leads to "Allows you to lead the <race>"
(Game.txt [0794 + race]); that mapping is inferred from the data.

## What the map draws, and the turn of the others

- `FUN_00578ee0` lists the marks: a province with an owner gets `CampaignBanners` (12 races), a capital `CampaignCitadels` in the colour of
  its owner, both from the owner at 0x144, so a neutral province has none. The chosen province gets `CampaignSword`, 8 frames of a turning
  sword. Every province that is not the player's but has a neighbour that is gets `CampaignSparkle`: stars of 8 frames, growing and
  shrinking, spread over its whole area with different phases.
- `FUN_00598da0`: each other race attacks with a chance of 150 / races + 5 in 100, and 65 more for the race with most provinces
  (`FUN_005787d0` counts them). It picks a neighbour that is not the player's, and draws again up to twice when somebody holds it.
  Whether a capital can fall this way was not checked.

## Open points

- 0x1048 and the byte flags at 0x14C-0x157 and 0x16C-0x1D0 are not decoded.
- Bonus types 4-7 print no amount in Game.txt; their size is not known.
- Unknown how the "race at the start" differs from inhabitants: Frost Tribes
  is described as Barbarian but starts under the Dark Dwarves.
