# Building data (WBC2)

`scripts/parse_buildings.py` → `extracted/buildings.json` (192 records) and
`extracted/tech-tree.json` (12 races, what each race builds per tier).

## Sources

- `GameData.xcr/*.bui`: 200-byte stat records (9 more are 1700-byte legacy
  records, loaded by `FUN_00417270` into the table at `DAT_0065621c`, with the
  fields we read at the same offsets). Of these the parser takes four (T240,
  T253): `BMBP` Black Portal, `BMCP` Circle of Power, `BWBR` Wall of
  Thorns, all three summoned by spells, and `BZPY` Pyramid (Ruin). The Pyramid is under
  Quests in `Building.cfg` and stands in two scenarios (On Target, Skull Mountain), but
  `Quest.cfg` has no quest for it and the manual names only the Shrine and the
  Mausoleum. Its picture is whole, not a ruin. Skipped: `BWRA`
  Rampart, `BMFL` Flag, `BAGR` Gravestone, `BAHU` Huts, `BASH` Shipyard.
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

0x2c is the View number (T250; read by `0x4060c0`, keeps rise 10, 13, 13, 16, 19
cells by level).

Unknown: 0x28, the rest of the record (kept in `raw`). Confirming
the medium-confidence fields in code is a next step.

## Upgrade levels in the Hub

Building outputs (`B...`) in `[PRODUCTION]` link a building to its
upgrades. The level counts steps from the chain root, starting at zero.
Upgrades inherit construction races from their ancestors. If two buildings
claim the same upgrade, the extractor warns and keeps the first parent.

The mine variants `BRC0..2`, `BRG0..2`, `BRM0..2`, and `BRS0..2` are
absent from `[PRODUCTION]`. The extractor infers their level from the
trailing digit. Hits rise from 400 to 500 to 600 while armour stays the
same. The three-letter prefix groups them for display. Other building codes
use the production links. The Hub appends a level to a record name only
if that name repeats within its chain or mine group.

## Placing, building, repairing and producing (T250)

Read in the program on 2026-12-24. "Seen" was checked in one Dwarf skirmish.

- **Footprint**: rows of 16-bit masks from 0x40; a set bit is a cell left open
  to walk. The Citadel is 8x8 with a broken front row (seen on the grid).
- **Placement** (`0x430d90`): all solid cells at one height, ground not of type
  3, 5, 6 or 7, passable, free of units and buildings, one cell from the map
  edge. No margin: the wider one of `0x430800` belongs to random maps only.
- **Arrival** (`0x51abc0`, `0x49c2c0`): need, spot and price are checked again
  when the builder arrives; the price is taken then. Seen: an order on a bad
  spot is accepted, the builder walks there, nothing is built or paid.
- **Work** (`0x521890`, `0x521640`): the builder leaves the map; percentage =
  elapsed / duration; hits rise evenly from 1. Seen: 10% to 90% of a 60 s
  Citadel in 48 s at Medium speed, 131 of 500 hits at 26%.
- **Stop**: seen, no refund, the percentage freezes and hits fall by about 1 a
  second. (The code asks for one every 250 ms; the building loop seems to run
  once a second.) Another builder resumes free (`0x51b150`).
- **Ctrl+D** on a site: seen, it falls at once with no refund.
- **Price and time** (`0x407740`): Merchant table at `0x619f78`; build time
  -10% for each Building skill point over 10; Engineering -25%.
- **Repair** (`0x561bc0`, `0x523eb0`, `0x523f60`): price x missing% / 2, at least
  5 of each resource used; double for the fast one. Always 90 s or 45 s,
  whatever is missing. Masonry halves the price.
- **Production** (`0x5237c0` start, `0x521890` tick, `0x522e90` cancel): the
  front item is paid as it starts; no money means it waits. A finished unit
  waits at 100% while the army is full.
- **Titan** (`0x408730`, `0x510c66`): one per side; byte `0x69df72[side]` is set
  when it is made and cleared only at match set-up.
- **Dwarven Brew** (`0x4c8b60`, `0x51e2e0`): 20 gold a unit, 120 s.
- **Not found**: any repair or supply crew unit; what ground types 3, 5, 6 and
  7 are called; whether a tower may be built with no Keep.
