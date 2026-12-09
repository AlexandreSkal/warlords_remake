# Building data (WBC2)

`scripts/parse_buildings.py` → `extracted/buildings.json` (188 records) and
`extracted/tech-tree.json` (12 races, what each race builds per tier).

## Sources

- `GameData.xcr/*.bui`: 200-byte stat records (9 more are 1700-byte legacy
  records, loaded by `FUN_00417270` into the table at `DAT_0065621c`; skipped).
- `System.xcr/Building.cfg`: race availability, tiers (`[CONSTRUCTION]`),
  what each building produces and requires (`[PRODUCTION]`), unit
  dependencies (`[DEPENDENCIES]`), cost overrides (`[RULES]`).
- `English/Help.cfg`: name, description and requirement text for every code.

Code prefixes: `A` unit, `B` building, `P` improvement (researched upgrade).

## `.bui` record (u16 LE; same layout as `.arm` shifted by +6)

| Offset | Field | Confidence |
|---|---|---|
| 0x00 | char[4] code | certain |
| 0x05 | char[] name | certain |
| 0x1a | build time (s) | high (upgrade chains rise, walls 15) |
| 0x1c / 0x1e / 0x20 / 0x22 | cost gold / metal / crystal / stone | high (matches race resources) |
| 0x24 | combat | medium (unit layout) |
| 0x26 | speed (towers only) | medium |
| 0x2a | hits | high (rises per upgrade level) |
| 0x2e…0x36 | armor piercing / crushing / slashing / fire / magic | high |
| 0x38 | damage | high (towers only) |
| 0x3a | damage type (0 P, 1 C, 2 S, 3 F, 4 M) | medium |
| 0x3c | missile range | medium (12 on towers) |
| 0x3e / 0x3f | footprint width / height in tiles | medium (walls 2x2, towers 3x3) |

Unknown: 0x28, 0x2c, the rest of the record (kept in `raw`). Confirming
the medium-confidence fields in code is a next step.
