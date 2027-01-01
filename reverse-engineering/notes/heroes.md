# Heroes (WBC2)

`scripts/parse_heroes.py` → `extracted/hero-classes.json`,
`hero-races.json`, `hero-abilities.json`, `hero-skills.json`, `items.json`.

## Sources

- `transcribed/heroes-card.json`: **hand transcription** of the scanned
  `reference card.pdf` (no text layer). Versioned because it cannot be
  regenerated. Checked against `Skills.cfg`: all 116 ability names match
  (card "The 10 Circles" = game "The Tenth Circle").
- `English/Skills.cfg`: class, skill, stat and ability descriptions.
- `System.xcr/Item.cfg`: 24 treasure items (type, power, value) + item sets.
- Manual pages: `Levels`, `Training`, `Command`, `Morale`, `Race_Bonuses`
  (in `extracted/manuals-text/Battlecry_II_Appendix/`).

## Model

- 4 stats (STR, DEX, INT, CHA); race sets the starting values (card stars,
  each race totals 20).
- 10 skills derived from pairs of stats (Combat = STR+STR, ...).
- Level 2: profession (Warrior / Rogue / Priest / Wizard, +1 to one stat).
- Level 3: one of 20 classes (stat bonus, allowed races, casting bonus).
- Level 4+: ability points (5–15 per level) to buy stats (cost depends on
  primary / secondary / other for the class, up to class caps), skills,
  special abilities (3 per race + 4 per class) and spells.
- Training skill gives bonus APs (13+ → +1 … 99+ → +7).

## Confirmed in the program (T250)

- Skill formulas (`0x543aa0`): the reference card is right. Command = 2 CHA,
  Merchant = INT + CHA; the PDF manual is wrong for both.
- Hits (`0x434e10`) = 100 + 20 a point of Health up to 30, +10 to 50, +5 to 100.
  Damage = 5 + STR + Combat skill. The hero `.arm` records are placeholders.
- Class armor: table `0x61b198`; without a class 1 in all.
- Seen in play, level 1 Dwarf: combat 12, 300 hits, speed 8, damage 23 +1,
  view 10. This matches card stars 6/4/5/5 as the starting attributes. The +1
  and the view (the program sets 8) are unexplained.
- Skill tables: conversion `0x619a40` (`0x406d70` uses the skill 6 row, 45 s,
  below 6), recovery `0x6198b0`, mana `0x619594`, mana time `0x619720`, casting
  bonus `0x619400`, merchant `0x619f78`, unit start XP `0x619268`, hero XP %
  `0x619de8`, ability points `0x619c58`, XP a level `0x619178`.
- Command radius `0x51d070`, army limit bonus `0x51d190`, morale aura
  `0x527d60`, generals and conversion `0x51a250`, hero XP `0x4502f0`.
- The recovery of the whole army follows the hero's Health skill (`0x512360`
  passes the hero to `0x51d280`).
- Artifact sets (`0x4082f0`, id / 3): 0 Sirian XP x2, 3 Snake assassination
  +10, 4 Dwarven garrison bonus x3, 5 Elvenkind mana +3 levels, 6 Vampiric life
  drain, 7 Elcor recovery +3 levels and no poison or disease.
- Worn slots (`0x557c80`, item type to slot): 0 helm or crown, 1 armor or necklace, 2 sword or staff, 3 shield or
  banner, 4 and 5 ring or gem, 6 boots; 7 to 10 are the backpack. So a banner takes the hand of the shield, and an
  armor the place of a necklace.
- `Item.cfg` has 24 artifacts and no ring among them, because two rings can be worn. Its text gives the Flame set
  immunity to fire damage and the Ice set immunity to magic damage: in the program at `0x51c6c9` and `0x51c8bd`, in the
  armor of the hero.
- 16 more names are in the program for the events of scenarios (`0x4a79a0`): Gandy's Staff, Sirian's Armor, The Banner of
  Rage, Boots of Speed, Darksword, Dragonblade, Helm of Command, Liche's Crown, Orcish Banner, Ring of Grak, Ring of
  Life, Selentine Crown, Shield of Light, Spear of Ankh, Sword of Light, Sword of Thalas.
- Any other item is made at random: a type and up to three skill bonuses, with a name from them.
- A worn bonus is added by `0x408380(side, skill)`, called once for each of the ten skills and for spells (11). So
  Health makes him recover faster but adds no hits, and Training adds no experience after the match.
- Items come from: treasure of the map `0x574760`, the backpack of a fallen hero `0x517cc0` (not of a computer killed by
  a computer), the spells `0x564860`, quests, and for a computer `0x424c80`. Random items `0x43a2c0`; an artifact that a
  hero in the match holds does not come again `0x43ae90`.
- Rules in words: `content/mechanics-map/heroes.json`; values: `content/mechanics/hero-items.json`.

## Open

- Whether the hero of a computer ever wears or picks up an item: `0x424c80` only fills his backpack.
- Whether Cancel in the choice of a spell that makes items gives the mana back.
- Resistance seems to add armor to a hero (`0x51c757` to `0x51c8b9`); not in our game.
- The +1 beside a new hero's damage.
