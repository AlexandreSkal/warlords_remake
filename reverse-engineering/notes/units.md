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
Two names collide (`Knight`, `Daemon`): another record with the same name
overrides the human unit; resolve by code. Game data wins over the manual.

Unmatched records (50): heroes, titans, ships, animals, and spelling
variants (`Dwarf Infantry` vs `Infantry`).

## Mechanics in the manual

`extracted/manuals-text/Battlecry_II_Appendix/` has the combat tables:
`Melee_Combat.txt` (hit chance by combat-skill difference: Death Blow ×4,
Critical ×2, Good ×1, Marginal ×½, Miss = 1), `Missile_Combat.txt`,
`Armor.txt`, `Morale.txt`, `Levels.txt`, `Race_Bonuses.txt`.
