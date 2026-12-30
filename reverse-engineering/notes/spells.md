# Spell data (WBC2)

`scripts/parse_spells.py` → `extracted/spells.json` (103 spells, 11 schools).

## Sources

- `English/Spells.txt`: in-game spell id, name, one-line summary, school
  names (Common, Healing, Necromancy, Pyromancy, Nature, Alchemy, Summoning,
  Illusion, Rune, Ice, Chaos).
- `Battlecry II Spells.chm`: per school, a level grid (levels 1–4) and a
  table with mana cost, casting modifier and the effect at Normal, Mastery
  and Grand Mastery.

All 103 in-game spells matched a manual entry (names compared
case-insensitively). Common spells have no level grid, so `level` is null.

Related mechanics: `manuals-text/Battlecry_II_Spells/Casting_Table.txt`
(cast success by hero Casting skill) and `Magery_Table.txt`.

## Confirmed in the program (T250)

- Cost and casting modifier: table `0x6271c0`, 6 bytes a spell (cost, modifier,
  -1). It matches the manual except that the first spell of each sphere is
  easier (Heal Self +5, Summon Sprite +2, the others +4), Sunshine is 0 and
  Drain Mana costs 24 with -3 (manual 12, 0). `spells.json` keeps the manual.
- Hero cast `0x565110`: mana spent on failure too; chance table `0x619210`; no
  casting time or cooldown. Area effects `0x49fa10` (at most 24 targets) and
  `0x4a0c20`.
- Damage step in `0x429aa0`: 0 is x4, 1 is x2, 2 is x1, 3 is half. So Pillar of
  Fire does 160/320/640, not 120/240/480. Drain Mana takes 50/75/125 mana.
- Unit casters `0x421dd0`: fixed cost, never fail. Maximum and start mana are
  the MANA column of `Army.cfg` (RuneLord 100:020). Automatic casting: `0x4f7c00`.
- Strength of units (T662): they cast at Mastery, Drain Mana at normal strength by hand (radius 10 cells, 50 mana) and at Mastery by itself (75).
  Heal Group 100 hits, Ring of Fire 120 within 6 cells, Hand of Ice 30, Resist Fire 2 minutes; the others within 8 cells.
- Mana of the mages, most and start: Red 40/20, White and Black 50/25. A point every 2 s, 0.1 s sooner for each level (`0x511fc0`).
- What a mage casts by himself: counted by `0x4f7760` within 6 cells (7 for the computer), tried in this order. White: Heal Group with a friend who
  lacks more than 40 hits (`0x4f84c0`), then, one time in 8, Cure with one poisoned or diseased (`0x4f8200`). Red: Ring of Fire with 3 points of
  enemies within 4 cells, or any when he has under 40 hits (`0x4f8e40`), then Resist Fire with an enemy of fire damage within 9 (`0x4f8c70`). Black: Drain
  Mana with an enemy who has 20 mana (`0x4f8300`), then, one time in 3, Hand of Ice with 3 points or any when weak (`0x4f8950`). A unit counts
  1 point and 1 more for every 32 hits, so 3 points may be one strong enemy; ours counts heads.
- Rules in words: `content/mechanics-map/magic.json`.
