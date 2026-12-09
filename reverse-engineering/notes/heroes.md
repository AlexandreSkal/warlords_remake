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

## Open

- Card vs PDF manual disagree on two skill formulas: Command (CHA+CHA vs
  INT+CHA) and Merchant (INT+CHA vs CHA+CHA). Confirm in code.
- Exact starting stat values behind the card stars.
