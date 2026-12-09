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

### Unmatched rows in the reference snapshot

The supplied unit-code, manual-name, and config exports yield 128 of 144
matched rows (108 faction/name and 20 special-group/name), covering 107 of
144 distinct unit codes. There are 16 unmatched manual rows and 37 units
without manual rows. The name exports have no hit points. The snapshot has
no unresolved candidate collision that needs them.

- Twelve named manual entries have `Type: Titan` and stats equal to
  their factions' `AT?X` records:
  Tempest, Balora, Grond, Kargoth, King Khalid, Forestmaster, King Lunarion,
  Sirian, Skull of Sartek, Gornak Elfeater, Lord Bane, and Ironbark.
- Succubus, Salamander, Minotaur Shaman, and Halberdier are also absent under
  their normalized names. The exports supply no verified aliases for these
  rows.

Of the 37 unmatched unit records, 16 have faction assignments and 21 have
none in the supplied config snapshot. The assigned records include all 12
faction titans, Sheep, Horned Skull, Hydra, and Daemon Queen. The others
include eight generic hero records, six naval records, four animals, Eye
of Oros, Soul, and the unconfigured Knight (`AHJX`).

Horned Skull (`AMMX`) is the candidate for Minotaur Shaman. Skull of
Sartek is the candidate for the faction titan `ATMX`. The stats also
suggest Salamander / Hydra (`AVDX`) and Succubus / Daemon Queen (`AVIX`).
The current matching code leaves all of these candidate pairs, including
the other faction titan pairs, unverified.

## Mechanics in the manual

`extracted/manuals-text/Battlecry_II_Appendix/` has the combat tables:
`Melee_Combat.txt` (hit chance by combat-skill difference: Death Blow ×4,
Critical ×2, Good ×1, Marginal ×½, Miss = 1), `Missile_Combat.txt`,
`Armor.txt`, `Morale.txt`, `Levels.txt`, `Race_Bonuses.txt`.
