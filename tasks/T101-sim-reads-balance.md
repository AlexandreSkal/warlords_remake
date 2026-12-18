---
id: T101
title: The simulation reads unit values from the Balance files
status: done
implementer: claude
reviewer: claude
branch: claude/T101-sim-reads-balance
depends_on: [T100, T104]
area: [simulation, gameplay]
scope: [simulation/**, bridge/**, game/**]
validation: [unit]
critics: [critic-architecture, critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session, refined with the owner in Q1-Q24). Changing a unit in the Hub changes the game: no hard-coded unit numbers.

## Context

- Values are hard-coded today, e.g. `simulation/human_combat.hpp`.
- Files: `content/balance/units/*.json` with `format`/`version` (T099).

## Requirements

1. Load hits, damage, combat, speed, armor, costs and the supported rules
   for the prototype units from the Balance files at match start.
2. Reject unknown formats or versions with a clear error; keep fixed-point
   determinism.
3. Mark the mechanics the simulation now applies as `implemented`.

## Acceptance checks

- [x] Test: changing Knight hits in a fixture file changes the simulated Knight.
- [x] Test: an unknown version is refused.
- [x] `make -C simulation test` and `game/verify.sh` pass.

## Implementer report

Claude, 2026-12-18 (manual session), branch `claude/T101-sim-reads-balance`.

What the simulation reads now (`simulation/balance.hpp`, `load_catalog`):

- For the 21 prototype roles (Humans with Hero and Peasant, which red also
  uses, Sirian = `titan-human`, the six temple creatures): hits, damage,
  combat, speed (through the new `movement-speed` table), range (missile
  tiles of 75 hundredths, 0 = melee 210), view (new `sight` table), damage
  type, armor, cost and build time (recruit price and ticks, every building
  that trains the role). Tags `flier`, `cavalry`; rules `splash-damage`,
  `fear-effect` (terror only), `ignore-armor` (pure damage),
  `damage-multiplier` (vs-tag cavalry), `allowed-targets` (air).
- Mechanics: `conversion` (radius, radius-per-command, new base-command,
  palace-radius, time, palace-time), new `repair` (seconds-per-hit),
  `splash-damage` radius, `fear-effect` duration.
- Format, version and id are checked per file; a missing file, unknown
  format or version fails with the file named. Numbers round half up to
  thousandths once, then integer scaling (times: 8 ticks per 3 s, rounded
  down like `compressed()`).
- World keeps a `Catalog` (`simulation/catalog.hpp`) across resets.
  `load_scene(text, play, catalog)`. Without one the built-in values apply
  (standalone tests). The bridge stages `content/balance/units` and
  `content/mechanics` in `game/bin/content` and reads them at every
  `reset()`; `recruits()` shows loaded prices. `bridge/profile.json` adds
  FileAccess.

Differences found and choices (for the owner):

1. Human hero: file had the raw record (20 hits, combat 2, damage 10,
   piercing, speed 6). Game uses the observed level 1 hero: file set to
   300/10/21 slashing, speed 11 (pace 13).
2. Dragon range 2 (150, shorter than melee reach) vs game 300: file set to 4.
3. Daemon: file tagged `flier`, game never flew it: tag removed, noted in
   the file. WBC2 Daemons fly; owner to decide.
4. Elementals cause Terror in the game, the files had no rule: added
   `fear-effect` terror. Archon (awe) and Daemon (chaos) stay without terror.
5. Catapult cannot strike fliers in the game: added `allowed-targets`
   air false.
6. Conversion time: game 75 reference s (200 ticks), WBC2 table gives 33 s
   at Conversion 10. Kept 75 as the `time` default.
7. Changed in the game (the hard-coded values were guesses, T094): Archon
   pace 15 -> 16, Daemon 13 -> 14, Earth Elemental 8 -> 9 (one speed table
   cannot keep both these and the Human paces), Fire Elemental sight
   8 -> 9 cells (file says short).

Everything else loaded from the files equals the previous built-in values
(checked by a one-off comparison program over the catalog).

Tests: `simulation/balance_test.cpp` (`make -C simulation balance`), with
fixture `simulation/fixtures/knight-500-hits.json`. Red first: the test did
not compile without `balance.hpp`; the version check was also mutated
(accepting version 2) and the test failed at the version assertion.
Results: `make -C simulation test` passed; `game/verify.sh` passed
("Simulation and desktop checks passed"); `node hub/server/schema/cli.js`
0 errors; hub `npm test` 151/151.

Gaps: attack period (20 ticks), missile tile, melee reach, mine income and
levels (not in the catalog), building sight, tower support, garrison size,
spells and research effects stay constants. The conversion time table and
`speed-penalty` of fear are not used. Damage multipliers against good/evil
are not applied (no unit has those tags). Hub edits reach the game after
`bridge/build.sh` (or copying the folders) and a reset.

## Review

Claude coordinator review: simulation tests, game/verify.sh and hub npm test rerun on pc-gamer, green. Merged. No independent reviewer ran. Owner points: Daemon flier tag, conversion time 75 s vs WBC2 33 s, Hub edits reach the game after bridge/build.sh.
