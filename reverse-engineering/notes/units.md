# Unit data (WBC2)

Sources:

1. CHM manual `Battlecry II Units.chm` → `scripts/extract_manuals.py` →
   `extracted/units.json` (15 groups, 144 units, incl. special abilities and
   training time).
2. Game records `GameData.xcr/*.arm` (148 × 332 bytes) →
   `scripts/parse_units.py` → `extracted/units-merged.json` (binary fields +
   manual data + raw hex).

## `.arm` record (u16 little-endian unless noted)

| Offset | Field | Match vs manual |
|---|---|---|
| 0x00 | char[4] code (e.g. `AAAR`) | — |
| 0x06 | char[] name | — |
| 0x1e | combat | 99% |
| 0x20 | speed | 98% |
| 0x24 | hits | 97% |
| 0x28 / 0x2a / 0x2c / 0x2e / 0x30 | armor piercing / crushing / slashing / fire / magic | 99–100% |
| 0x32 | damage | 99% |
| 0x34 (byte) | damage type: 0 piercing, 1 crushing, 2 slashing, 3 fire, 4 magic | 99% |
| 0x36 | missile range (0 = melee) | 96% |
| 0x5e / 0x60 / 0x62 / 0x64 | cost gold / metal / crystal / stone | 95–100% |
| 0xca | setup points | 100% |

Not yet mapped: view range, army points,
building skill, abilities, and the rest of the record (kept in `raw`).
Training time is not in `.arm` (check `.bui` next).

## Manual vs game

Most mismatches are small (patch rebalancing not reflected in the manual).
Game data supplies the primary stats. The parser groups files by internal
code, keeps the first filename in lexicographic order, and lists every
source in `files`. It prints any differences in decoded fields with both
source filenames.

The second letter of the unit code maps to a race via the race headers
and letter slots in `xcr/System/Building.cfg`'s `[CONSTRUCTION]` section.
Manual rows match by race and name after case, whitespace, race prefix,
and known spelling normalization. For a repeated key, exact hit points
must identify a unique row and a unique unit within that key. For example,
the 150-hit Knight row matches `AHDX`. The parser prints every unmatched
manual row and unit.

`manual_index` identifies the original flattened row in `units.json`.
Regenerate `units-merged.json` after extracting a new manual. The Hub uses
the indexes to show only unmatched manual rows and hides the manual entry
when the available manual has no unmatched rows.

## Building upgrades in the Hub

The final digit identifies the upgrade level when a same-name building
with the same code prefix and suffix `0` exists. For example, `BKP2` is
level 2 of `BKP0` and inherits its construction races. Standalone buildings
and base records have level 0. The Hub includes the level in the row label.

## Mechanics in the manual

`extracted/manuals-text/Battlecry_II_Appendix/` has the combat tables:
`Melee_Combat.txt` (hit chance by combat-skill difference: Death Blow ×4,
Critical ×2, Good ×1, Marginal ×½, Miss = 1), `Missile_Combat.txt`,
`Armor.txt`, `Morale.txt`, `Levels.txt`, `Race_Bonuses.txt`.
