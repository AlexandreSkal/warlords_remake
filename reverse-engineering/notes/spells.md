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

Spell numbers in the manual come from the manual, not from game data; the
in-game spell table in the executable is not located yet.
