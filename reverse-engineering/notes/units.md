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
| 0xd0, 0x108, 0x10a | weapon, material and death sound: see "Sounds of a fight" in `sounds.md` | from the code |
| 0x05 (byte) | movement kind: land, air, naval, amphibious (cost tables at `0x616730`) | T250, from code |
| 0x26 | View number, 0 to 18 (see gameplay.md, "Sight and fog") | T250, matches all manual classes |
| 0x39 (byte) | size in cells for walking, 1 to 3 (`0x42aaa0`, `0x429fc0`) | T250, from code |

Not yet mapped: army points,
building skill, abilities, and the rest of the record (kept in `raw`).
Training time is not in `.arm` (check `.bui` next).

## Manual vs game

Most mismatches are small (patch rebalancing not reflected in the manual).
Game data supplies the primary stats. The parser groups files by internal
code. It prefers the file whose lowercase stem equals the code, keeps the
other files' decoded fields in `raw_by_file` (known cases: AHHX, AUHX,
AWHX), and lists every source in `files`. It prints any differences in decoded fields with both
source filenames.

Faction membership comes from unit entries in `Building.cfg`'s
`[PRODUCTION]` and `[DEPENDENCIES]` sections. The production headers
supply the names for the faction letters. Elemental shrine (`BTEL`)
availability is global, so it does not assign elemental ownership,
including through dependency entries. For example, `AAEW` (Water Elemental)
has no faction membership, `AABX` (Engineer) belongs to Dark Dwarves, and
`ASCA` (Catapult) belongs to Humans, Dwarves, Minotaurs, and Dark Dwarves.

Manual rows match a configured faction and a normalized name. Normalization
handles case, whitespace, faction prefixes such as Dwarf and Dwarven, and
the Sorceror/Sorcerer spelling. Allies, Fliers, and Unlockable use the name
across all factions. If several rows or units share a key, exact hit points
can resolve a unique pair. The parser reports unresolved ties with the
candidate codes and original row indices. `AHDX` is the configured Humans
Knight; `AHJX` is absent from the faction tables.

A unit can have one matched row per manual group in `manual_by_race`. Each
entry has the original manual name and the flattened `manual_index` from
`units.json`. The Hub verifies index, name, and group before hiding a row
from the unmatched table.
Feedback on a matched manual row targets `manual_by_race.<group>` of its
unit; the server accepts it only if `units.json[manual_index]` has the
same name and group (T029). A titan row without hits is reported as
`no hits`, not as an ambiguous tie.

### Unmatched rows in the reference snapshot

The real data gives 140 of 144 matched manual rows (T014, 2026-12-09).

- **Titans (12 rows).** Manual rows with `Type: Titan` match their
  faction's `AT?X` record by faction membership and hits, plus combat,
  speed and damage when the manual has them. A pair is kept only when
  each side is the only candidate for the other: Tempest, Balora, Grond,
  Kargoth, King Khalid, Forestmaster, King Lunarion, Sirian, Skull of
  Sartek (`ATMX`), Gornak Elfeater, Lord Bane, and Ironbark.
- **Still unmatched (4 rows):** Succubus, Salamander, Minotaur Shaman,
  and Halberdier. Candidates from stats, not verified in code: Horned
  Skull (`AMMX`) for Minotaur Shaman, Hydra (`AVDX`) for Salamander,
  Daemon Queen (`AVIX`) for Succubus.

Unit records without a manual row include eight generic hero records,
six naval records, four animals, Sheep, Eye of Oros, Soul, and the
unconfigured Knight (`AHJX`).

## Mechanics in the manual

`extracted/manuals-text/Battlecry_II_Appendix/` has the combat tables:
`Melee_Combat.txt` (hit chance by combat-skill difference: Death Blow ×4,
Critical ×2, Good ×1, Marginal ×½, Miss = 1), `Missile_Combat.txt`,
`Armor.txt`, `Morale.txt`, `Levels.txt`, `Race_Bonuses.txt`.
