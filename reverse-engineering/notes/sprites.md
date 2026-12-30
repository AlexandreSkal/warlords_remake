# Sprites and icons (WBC2)

`scripts/rle_sprite.py` decodes `.RLE` sprites; `scripts/build_icons.py`
writes `extracted/icons/` and adds an `icon` field to the reference JSON
files, which the Hub shows next to each record. Icons are visual reference
only and stay out of git.

## `.RLE` format (`FUN_00480cd0` → `FUN_00481100`)

| Offset | Meaning |
|---|---|
| 0x0000 | `RL` (no shadow encoding) or `RS` (with shadow runs) |
| 0x0002 | u32 pixel stream size |
| 0x0006 | i16 width, i16 height |
| 0x000a | 8 palettes × 256 RGB565 colours (team colours; palette 0 is neutral) |
| 0x100a | 12 bytes, not decoded (table sizes / flags) |
| 0x1016 | stream: u32 row offsets[height], a second u32 table[height], rows |

Each row runs from its offset to the next one:

| Bytes | Meaning |
|---|---|
| `FF n` | skip n transparent pixels (a row holding only `FF FF` is blank) |
| `FA n` | run of n shadow pixels, only in `RS` files |
| `FB`–`FE` | one lighter shadow pixel each, only in `RS` files |
| other | palette index |

Checked in T135 on every ninth file: rows close exactly on the sheet width,
except blank ones. The alpha per shadow level is our choice. The magic
follows the shadow encoding, not units against buildings.

Some files named `.bmp` are really `RL`/`RS` sprites (`AEIXi.bmp`,
`AEBXi.bmp`), so check the magic, not the extension.

## File naming in `GamePicts.xcr`

`<CODE><suffix>.RLE`, code = unit/building code. Suffix `i` is the interface
sheet (large portrait on top, small buttons below); the top block is used as
the icon. Other suffixes are animation sheets, 8 direction rows each: none =
stand, `w` walk, `f` fight, `d` death, `a` ambient (seen in ADSX, T172;
in ADIX he knocks the axe on the shield, T179), `s` cast (heroes), `c` converts a
building (T608); `z` is not mapped yet.

`GameData/<CODE>.ani` (seen in ADSX, AEIX, ADIX, ADBX) has nine 26-byte
records in the order stand, walk, fight, death, ambient, one never present in the converters, convert, cast, interface (from the
file sizes of the 27 converters, T608): byte 0 present, byte 1
frame count, then u16 values with hotspot x/y and cell width/height. The last
u16 of the fight record looks like the hit frame (ADSX 10, ADIX 8, ADBX 6,
AEIX 5). Milliseconds per frame: not found.

## The converting sheets (T608)

27 units have a sheet `c`, and exactly the same 27 have a voice line `Conversion`; the manual names the generals and the
Phoenix among them. They have the rule `conversion` in `content/balance/units/` (four heroes have no balance sheet). The
sheet has one direction only, facing the player; it begins and ends standing.

| Units | What they do |
|---|---|
| The 12 heroes: AAHX, ABHX, ADHX, AEHX, AFHX, AHHX, AKHX, AMHX, AOHX, AUHX, AVHX, AWHX | lift the standard, wave it to both sides, plant it again |
| Dwarf Lord ADGX | lifts the poleaxe upright and swings it to both sides, 32 frames |
| Reaver ABGX | lays his weapon down, stands up without it, takes it again |
| Blackguard AKGX, Moonguard AEGX | raise the weapon; it glows (AEGX) or he burns (AKGX) |
| Minotaur King AMGX | raises an arm high, then bends down |
| Giant AOGX | lays the mace over his shoulders |
| Bronze Golem AAGX, Banshee AFGX, Vampire AUGX | move or spread their arms, the Vampire his cloak |
| Mages AHGB, AHGR, AHGW, Summoner AVGX, Dryad AWGX | a gesture of magic; sparks on the Dryad |
| Phoenix AAPH | beats its wings among sparks |

Seen in six frames of each, not in motion, but for ADHX and ADGX.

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
    pictures. Cell n of a sheet belongs to entry n of the code table of that race in `Battlecry II.exe`
    (tables in `FUN_004333c0`, sheets loaded by `FUN_004cf420`). `scripts/build_upgrades.py` cuts them into
    `extracted/icons/upgrades/<race>/<CODE>.png` and writes `extracted/upgrades.json`: 372 upgrades of 12 races (T553).
    Steps I, II, III and the levels of a building are one drawing with another number low on the right.
  - Web search found no published WBC2 item icon set.

## Reference sheets for concept art (T135)

`scripts/build_reference_sheets.py` writes one sheet per balance unit to
`extracted/reference-sheets/<race>/` (portrait, first walk frame in 8
directions, facts) and `<id>-portrait.png`, the image to attach to a
generator. Interface sheets keep the portrait above row 144 and the buttons
below. Animation sheets hold 8 direction rows. Known limits: the Air, Fire
and Water Elementals and Soul have no 8 directions, so their frames come out
sliced; a few sheets (mages, Phoenix, Liche, Earth Elemental) show the shadow in magenta.
Use the portrait for those.
