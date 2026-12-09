# Sprites and icons (WBC2)

`scripts/rle_sprite.py` decodes `.RLE` sprites; `scripts/build_icons.py`
writes `extracted/icons/` and adds an `icon` field to the reference JSON
files, which the Hub shows next to each record. Icons are visual reference
only and stay out of git.

## `.RLE` format (`FUN_00480cd0` → `FUN_00481100`)

| Offset | Meaning |
|---|---|
| 0x0000 | `RL` (units) or `RS` (buildings) |
| 0x0002 | u32 pixel stream size |
| 0x0006 | i16 width, i16 height |
| 0x000a | 8 palettes × 256 RGB565 colours (team colours; palette 0 is neutral) |
| 0x100a | 12 bytes, not decoded (table sizes / flags) |
| 0x1016 | stream: u32 row offsets[height], a second u32 table[height], rows |

Rows: `FF FF` ends the row, `FF n` skips n transparent pixels, any other byte
is a palette index. Shadows/alpha are not handled yet.

## File naming in `GamePicts.xcr`

`<CODE><suffix>.RLE`, code = unit/building code. Suffix `i` is the interface
sheet (large portrait on top, small buttons below); the top block is used as
the icon. Other suffixes (`a`, `c`, `d`, `f`, `w`, `z`, none) are animation
sheets, likely attack/death/walk etc. (not mapped yet).

## Other icon sources

- `GlobalPict/SSPSpellSpheres.bmp`: 20 × 46×31 cells, one per hero class
  (Skills.cfg class order); the casting classes give the spell school icons.
- `HeroFaces/*.bmp`: portraits per class and race (magenta = transparent).
  Fighter and Paladin have no own portrait; the profession portraits
  (Warrior, Priest) are used.
- Not found yet: per-spell icons and item icons (`IconList.BMP` has 80
  command/spell icons but no mapping). Findings from T003 (2026-12-08):
  - `War4Gfx.xcg` (game root) is the bitmap table: 700 fixed records of
    132 bytes, `BM_<NAME>` + archive + file. `BM_ICONLIST` is entry 183,
    `BM_SKILLICONS` entry 315.
  - `War4Int.xci` (game root) defines interface images `IM_<NAME>` that cut
    rectangles out of `BM_*` sheets (records of 284 bytes; rect fields not
    decoded yet). `BM_SKILLICONS` is used by 7 images only: the four hero
    attribute icons (`IM_HSEL_SKILL_STRENGTH/DEXTERITY/IQ/CHRISMA`),
    `IM_HERO_MAGIC_SPHERE_ICONS`, `IM_HEROSKILL_ICON`, `IM_HEROSTAT_ICON`.
  - No `IM_*` image references `BM_ICONLIST` or any item sheet: item icons
    do not exist in the game data (items are text-only). `IconList` is
    drawn by code with an index; the index tables are in the executable
    and not mapped yet (needs a Ghidra session on the draw call for
    bitmap 183).
  - `GlobalPict/Powerups<Race>.bmp` (90x90 cells) are building improvement
    pictures, a candidate icon source for buildings' `improvements`.
  - Web search found no published WBC2 item icon set.
