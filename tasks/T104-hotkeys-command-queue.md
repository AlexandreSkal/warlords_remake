---
id: T104
title: Actions on F1-F9, mixed groups and a Shift queue for every command
status: done
implementer: claude
reviewer: claude
branch: claude/T104-hotkeys-command-queue
depends_on: [T103]
area: [gameplay]
scope: [simulation/**, bridge/**, game/**]
validation: [unit, manual]
critics: [critic-ui, critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session, refined with the owner in Q1-Q24). Keys are easy to memorize: digits select control groups, F keys run the
actions of whatever is selected, and every command can be chained.

## Context

- Control groups use 1-9 today (T074) and stay there.
- Recruitment uses 2-5 (T066) and spells use Q and Z (T096): both move.
- Shift queues build, move, gather and attack (T078).

## Requirements

1. Every action of the selection uses F1-F9: recruit, upgrade and research
   in buildings; spells, conversion and abilities on units.
2. A mixed group shows the actions of every type at once, grouped by type,
   numbered F1, F2... in order; one unit of that type casts (the closest to
   the target with enough mana). Tab pages past nine actions.
3. Every command can be queued with Shift: move, attack, build, convert,
   spells, abilities, repair, gather. Example: Shift held, right-click a
   point, F-key a spell, right-click another point: the unit walks, casts,
   then walks on.
4. Update `game/economy_test.gd` click and key coverage for every action.

## Acceptance checks

- [x] Test: F1 recruits from a selected building; 1 selects a group.
- [x] Test: mixed White and Red Mage group lists both spell sets.
- [x] Test: move, spell, move queued with Shift run in order.

## Implementer report

Claude, 2026-12-18. Commits `dc2627e` (simulation) and `c0ca700` (bridge,
game, README).

Key map (game/README.md "Key map (T104)"):
- 1-9 control groups (Ctrl save, Shift add, double press centres), now also
  with a building selected. F1-F9 run the actions shown on the panel, each
  button shows its F key; Tab (or the "Tab Page n/m" button) turns the page
  past nine. Letters stay for generic orders: T attack mine, G/F stances, L/C
  formations, period idle Peasant, Esc, Enter. Q, Z, O, U, V, N, P, the
  building letters and digit recruits are gone.
- Buildings: recruits, Upgrade, Convert (Palace), studies, Market pair and
  sale (Shift sells 500), Unload all, seats. Palace: F1 Peasant, F2 Upgrade,
  F3 Convert, F4+ research.
- Units: types in the order Hero, Peasant, White, Red, Black Mage; each
  action listed once. Peasant: F1 Palace ... F9 Tower, Tab: Eyrie, Wall,
  Repair. Hero: F1 Convert, then the menu and Repair. Mages: their spells.

Behaviour:
- A spell key makes one mage of its type cast, the closest to the cursor with
  the mana (`World::cast_one`); the others keep their orders. Before, every
  selected mage cast.
- Shift queues spells (`queue_cast`: cast where the orders ahead end) and the
  Hero's conversion (`queue_convert_here`) on top of the T078 commands. A
  queued spell nobody can cast is skipped. The Hero's Convert button stays
  usable while Shift is held, even with nothing in reach now.
- Repair (new): Peasants and the Hero mend a damaged, finished building of
  their own, free, 1 HP per 2 ticks each (10/s, `repair_ticks`, a guess).
  By the Repair action then a click, or right-click with Peasants selected
  (the Hero repairs by the command only, so Hero + army right-clicking a tower
  still garrisons); Shift queues it (`repair_group`, `queue_repair`,
  `Command::Repair`). Bar hides when full (T103).
- Unit actions moved into the grid; T Attack mine joined the stance row, which
  now always shows with units selected.

Tests (failing first, then passing):
- `simulation/queue_test.cpp`: move_cast_move, a_spell_without_mana_is_skipped,
  one_caster_of_the_type, move_convert_move, repair_a_building,
  move_repair_move. First failure: missing `queue_cast`/`cast_one`.
- `game/economy_test.gd` (click and key): `exercise_mixed` (Peasant + White +
  2 Red Mages: two pages, order, Tab; one Red Mage casts), `exercise_queue`
  (move, Shift+F1 Ring of Fire, move; move, Shift+F1 Convert, move),
  `exercise_repair` (Tab, F3, click; right-click; bar hides; no cost).
  All earlier key paths moved to F keys deliberately (economy, base, research,
  trade, heal, spells, conversion, temples, tower, wall). `groups_test.gd`:
  digit recalls at a barracks, F1 recruits, F2 upgrades the Palace.
  `waypoints_test.gd`: F2/F3 for Barracks/Smithy.
- `make -C simulation test` and `game/verify.sh`: "Simulation and desktop
  checks passed".

Gaps and decisions for the owner:
- No targeted spells or other unit abilities exist yet, so "pick its target"
  is not needed; spells are cast around the caster. The spell target for
  "closest caster" is the cursor (key or click).
- The Peasant menu needs two pages (12 actions); Repair is on page 2 but
  right-click covers the common case. Palace keeps F2 Upgrade at maximum level
  so numbers do not shift.
- Repair rate and price (free) are guesses; red AI does not repair.
- No visual check on a display was made; layout is covered by the click
  tests at 960x540.

## Review

Claude coordinator review: simulation tests and game/verify.sh rerun on pc-gamer, green. Merged. No independent reviewer ran.
