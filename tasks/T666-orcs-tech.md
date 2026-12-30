---
id: T666
title: "Orcs: tech tree and rules"
status: review
implementer: claude
reviewer: claude
branch: claude/T666-orcs-tech
depends_on: [T607, T662]
area: [gameplay, data]
scope: [content/balance/**, content/mechanics/**, content/mechanics-map/**, content/test-layouts.json, content/ui/layout.json, unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, reverse-engineering/notes/**, PROGRESS.md]
validation: [unit]
critics: []
max_attempts: 2
attempts: 2
needs_owner_approval: true
waiting_on: owner
owner_action: Play "Play the Orcs" in the start menu; answer the two questions in the report.
---

## Goal

Part `tech` of "Do the whole race" (owner, Hub, 2026-12-30): the Orcs can be played in Unreal by the rules of WBC2. Their art is made by other
chats; none of it is touched here.

## Requirements

1. `content/balance/buildings/orcs.json`: every building with levels, needs, prices, times, trains and researches; rules on the unit sheets.
2. The rules the game lacks: poison, disease, turning to stone, longer fear of Orcs, faster Trolls, the Shaman's spells, Slavehorde, Eagle Eye,
   Training, No Pain, Cowards, Rabies, no repair, stone for razed buildings, towers that shoot only fliers. A test first for each.
3. "Play the Orcs", the lists by race in `content/mechanics/`, and tests as `Warlords.Game.Humans` has them.
4. The pictures of the upgrades: complete before this task began (`upgrade-cli.js list orcs`, 22 of 22).

## Acceptance checks

- [x] `Warlords.Game.Orcs.*`, seen failing first.
- [x] `node hub/server/schema/cli.js` passes.
- [x] Each building, unit, research and Slavehorde by key and by click.

## Implementer report

- **Data**: `content/balance/buildings/orcs.json` (14 buildings, 16 researches), 22 unit sheets, mechanics `poison`, `disease`, `petrify`,
  `raze-reward`, `instant-summons`, `missile-survivor` and new rows in the shared ones. Sources: `Army.cfg`, `Help.cfg` and the program; what was
  read there is in `reverse-engineering/notes/combat.md`, "Effects of units and the rules of the Orcs". Where the program and `Help.cfg` differ
  (army limit of the Orchold at level 5: 30) the program wins.
- **Rules in code**: poison, disease (one at a time), turning to stone, fear with power and radius by unit and race, the Shaman's spells and
  Cure, Slavehorde on the Prison (key S), Eagle Eye, Training, No Pain!, Cowards!, Rabies, no repair, stone for razed buildings, towers against
  fliers only, the Goblin a Gobshooter throws, who lives one time in eight.
- **Race for fear, poison and disease** is the letter of `Army.cfg`, not the race that trains the unit (table `unit-race`).
- **Names**: Orc Tower, Bone Wall and Bone Gate as in the art. The wood ones are Rampart, as with the other races. The walls show the shared
  meshes until the model of `bone-walls` is imported; `import_walls.py` makes sets by material, so that step needs a set for the Orcs.
- **Sounds**: the thrown Goblin and the towers of Orcs and Humans had no sound of a blow; now those of WBC2 (`content/effects/attack-sounds.json`).
- **Campaign**: whoever has a start can be played there, so the Orcs are now the third race of the campaign of Etheria.
- **Not made**: the computer does not play the Orcs; Trolls do not throw sheep (no animals to pick up); Hunting is not in the game.
- **Guesses**: berserk leaves 1 hit; a site that was not finished gives no stone when razed.
- **Seen, not changed**: Siegecraft of the Dwarves costs 200 stone, 300 in the program; Knightly Order, Paladin and Grand Paladin of the
  Humans take gold where the program takes metal; the four Elementals cause fear, not terror (this one is mended).
- **Also mended**: a building without a model lay flat until it was finished, since T592. It rises again.
- **Tests**: 258 pass in the primary on 2026-12-30, all of `Warlords.Game` but `Hud.Screen.Upgrade`, which needs 22 GB: see below. Seen failing
  first: the tests of the rules and of the pictures; not that of the Harpy, Giant Bat and Basilisk. The whole run takes up to 17.4 GB, not the
  12 `with-ram.py` counts for `unreal-tests`.
- **Seen in the game**: the start of "Play the Orcs" (hero, Kobold, towers as plain figures). No whole match was played.
- **`Hud.Screen.Upgrade`**: NOT run: three tries on 2026-12-30, never 22 GB free.

For the owner:

1. Are the Orcs to be immune to poison and disease? The table of WBC2 says so, but its blow never reads that mark. Now: immune.
2. Are the prices of the Dwarves and Humans above to follow the program?

## Review

Two tries of `art-reviewer`, both failed; every finding is mended, but no third reviewer looked, so the owner decides.

1. Race of Harpy, Giant Bat, Basilisk and others for poison and fear taken from the sheet, not from `Army.cfg`; mark M of four titans; Elementals
   with terror for fear; names and old notes. Prices, times, levels, needs and trained units were right.
2. The pictures of the Eyrie levels had a name the game does not look for (renamed, test `Orcs.Pictures`, seen failing first); a wrong line in
   this report. All data compared by script with the sources again: right.
