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

## Magic of the heroes in the program (T730)

- Skill with a spell (`0x565110`, `0x513200`): modifier + skill of the sphere + Magery bonus (only with a base of 1 or more) + 10 for each
  research that gave this spell. Common spells use the best sphere, 6 at least (`0x434e10`). Chance `0x619210`: 10 at 0 and 1, and below 0.
- Mana `0x619590`, seconds for a point `0x619720`, bonus of Magery `0x619400`, each for Magery 0 to 99. A hero starts a battle with one point
  for each level; the start options 2 and 3 give half of the most.
- Learning (`0x542b20`, `0x542e90`): prices 1 1 1 1 2 2 2 4 4 6. The first four are free to buy, the fifth needs 1 and 2, the sixth 2 and 3,
  the seventh 3 and 4, the eighth 5 and 6, the ninth 6 and 7, the tenth 8 and 9. A point of sphere skill costs the points bought + 1.
- Spell Research and Arcane Research (`0x432c50`): a spell flagged in `0x61aad0` (levels 1 and 2) or `0x61ab38` (3 and 4), each as likely; +10
  skill in it; one he knows gets better. Without a living hero the research is lost.
- Hero of a computer (`0x424e80`): the first spell of his class, then spell i + 1 while a die of i + 1 sides, plus 2, stays below his level. From
  level 6 the sphere of his race with 5; Mastery from 9, Grand Mastery from 16.
- Abilities: casting `0x543aa0`; Mastery is a count for the whole hero (`0x69bf80`, abilities 0x25 and 0x26), used only in the spheres of his
  class. Meditation halves the seconds for a point (`0x511fc0`). Touch of Purity adds 50 to Heal Self, Heal Group, Sunshine and Major Healing
  only (`0x56be00`, `0x56c330`, `0x56c470`, `0x56c750`). Daemonlord: 4 Combat and 2 Speed while he lives (`0x512a20`, `0x5134c0`).
- With start option 2 mana also returns as with 10 more Magery (`0x511fc0`).
- Different from the manual: Ice Armor 2/3/4, Calm four times the radius at Grand Mastery. Scare, Awe, Poison Cloud and Chaos Plague throw no
  dice against Resistance, they only spare who is immune.
- Morphs (`0x568d40` on) throw one number for all bodies: -N to N without 0. Morph Tower chooses one of Combat 3/6/8, Speed 2/3/4, hits
  100/200/300 and damage 10/15/20.
- Not known: which units count as extra-planar (Banish), and whether Morph Health also gives the present hits it adds.
