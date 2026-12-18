# Age of Empires II DE: reference notes (T116)

Second reference game beside WBC2. Read-only study of the Steam install
on pc-gamer (`~/.local/share/Steam/steamapps/common/AoE2DE`, build
26272505, data file `VER 8.9`). Rebuild: `reverse-engineering/README.md`,
section *Second reference: Age of Empires II DE*.

## What is extracted

| File | Rows | Source |
|---|---|---|
| `extracted/aoe2/units.json` | 446 | type 70 units with an English name that are trained somewhere or sit in a civ tech tree |
| `extracted/aoe2/buildings.json` | 122 | type 80 units built by a villager (or another unit) or in a tech tree |
| `extracted/aoe2/techs.json` | 473 | techs with an English name and a research building or tree node |
| `extracted/aoe2/civs.json` | 62 | `civilizations.json` minus Gaia |

Icons: 96 px PNGs from `widgetui/textures/ingame/{units,buildings,tech}`
(DDS, picked by `icon_id`, file name `NNN_*`) and civ emblems from
`resources/_common/wpfg/resources/civ_emblems`.

## How the data maps

- **Stats** come from Gaia's unit table (civ 0): base values before civ
  bonuses and upgrades. Attack, melee armour, pierce armour, range and
  reload use the *displayed* fields, which match the in-game panel.
  `attacks` and `armors` list every attack/armour class with its amount.
- **Names and help** come from `key-value-strings-utf8.txt` (plus the
  Chronicles file). Help ids in the data file are 79000 above the string
  id (`105083` → `26083`). `(<cost>)` and markup are removed.
- **Age, building and civs** come from `CivTechTrees/<CIV>.json`: one node
  per unit/tech/building with `Age ID` (1 Dark .. 4 Imperial), `Building
  ID` and `Node Status`; `civs` lists every civ whose status is not
  `NotAvailable`. Units and techs outside the tech trees (campaign
  heroes, Chronicles units, age-up techs) have `age: null` and no civs.
- **Building** of a unit is its first train location; `train_time` and
  `build_time` are in game seconds.
- **Class names** (unit class, armour class) are not in the game files;
  they follow Advanced Genie Editor. Unknown armour classes show as
  `class N` (e.g. class 31, the armour-ignoring class).
- **Size** of a building is twice its collision half-size (Archery Range
  3 × 3, Town Center 4 × 4).

## User interface

The in-game HUD is described by `widgetui/*.json` at a 3840x2160 design
size, and every widget names a material whose texture is in
`widgetui/textures/`. `extract_aoe2.py` turns the layout into absolute
boxes (`ui/layout.json`) and draws the panels with their textures into
`ui/hud.png`. Rules found in the files:

- A `ViewPort` puts the corner named by `alignment` (TopLeft ..
  BottomRight, CentreCentre) at `(xorigin, yorigin)` of its parent box; an
  `Anchor` only moves the origin of its children.
- `commandpanel.json` holds both the command grid (`BackgroundLeft`, 5x3
  buttons of 80 px, 94 px apart) and the selection panel
  (`BackgroundRight`), which slides between `xclosed` 1178 and `xopen`
  2404 and is clipped at `xclip` 560. The picture shows it open.
- Panel art exists per civ style (`WEST`, `ASIA`, `MEDI`, `AFRI`, ...);
  the picture uses `WEST`. Panels use `StateNormal` materials; the age
  shield is set at run time and the picture shows the Dark Age one.
- Labels carry sample text in the file (`10000`, `300/300`); the picture
  keeps it. The Town Center commands come from the data file button ids
  (button 1-15, five per row) for the Britons.

Regions shown in the Hub are in `notes/aoe2-ui.json` (hand-written from
`ui/layout.json`; `source: approximate` where the game places widgets at
run time). `test_aoe2.NotesTests` checks them against the layout.

## Not observed

The game was not launched: it needs Steam and a login, and no headless
mode is known. Screenshots the owner should capture to confirm the
layout are listed under `captures` in `notes/aoe2-ui.json` (Town Center
HUD, production queue, group selection, archer stats, minimap buttons,
walls and gates, tech tree, chat).

## Open points

- `dat/hotkeys.json` (default hot keys) is not parsed yet.
- Production-queue and stat-icon positions are runtime; boxes are
  approximate until a screenshot confirms them.
- Civ bonuses (effects) are not applied to unit stats.
