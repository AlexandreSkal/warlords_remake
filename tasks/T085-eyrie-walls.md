---
id: T085
title: Eyrie with fliers, and walls
status: in-progress
implementer: codex       # started by Claude, handed over 2026-12-15
reviewer: codex
branch: claude/T085-eyrie-walls
depends_on: [T083]
area: [simulation, gameplay]
scope: [game/**, simulation/**, bridge/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

The last Human buildings of the reference: the Eyrie with its three levels and
fliers, and walls drawn by dragging.

## Context

- Eyrie (`BAE0..2`): 100 gold + 200 stone at Palace 3, then 300 + 300 at Palace
  4 and 500 + 500 at Palace 5. Humans train the Eagle, the Pegasus (level 2) and
  the Dragon (level 3).
- The manual marks the few land fighters that "can attack fliers", so the others
  cannot. Missiles, towers and fliers can.
- Walls (`BWG0`): 20 gold + 40 stone, 600 hits, 15 seconds, "Click and drag to
  build wall sections".
- The Rampart (`BWRA`) is listed for every race but has no record in the game
  data, so it is left out.

## Acceptance checks

- Fliers cross trees, walls and buildings, and only missiles and fliers hurt them.
- A drag places a closed line of sections that stops land units.
- Every new action has a button and a key, both covered in `economy_test.gd`.

## Implementer report

Handoff, 2026-12-15. Continue on branch `claude/T085-eyrie-walls`, worktree
`../warlords-T085`. The simulation is done and `make -C simulation test` passes;
`simulation/eyrie_test.cpp` was written first and failed to compile without the
feature. The bridge does not compile yet. Left, in order:

1. `bridge/extension.cpp`: `palace_prices()` still reads `palace_levels`, which
   became `human_upgrades` (kind, level, price, ticks, palace). Expose the rows
   per kind. Bind `build_wall(ids, x1, z1, x2, z2, queued)` and `wall_line`.
2. `game/economy.gd`:
   - Palette keys Y (Eyrie) and J (Wall); ten buildings, so five columns.
   - The upgrade button also serves the Eyrie: "U  Eyrie Lv 2", gray with the
     Palace level it needs. `UNLOCKS` messages are for the Palace only.
   - Walls: press, drag, release. Show the sections before the release, green or
     red by `can_build`. A plain click places one section. Shift chains them.
     `handle()` sees only mouse presses today.
3. `game/visuals/`: models for the Eyrie, a wall section (spacing 1.1 world
   units, any angle), Eagle, Pegasus and Dragon. Fliers hover above the ground
   with their shadow below; picking, health bars and missiles must follow. Walls
   need small click bounds, and no label or full health bar, to avoid clutter.
4. Say "Cannot reach fliers" when an attack order is refused for that reason.
5. Tests: extend `exercise_base` in `game/economy_test.gd` (Eyrie, its two
   levels, three fliers, a wall by drag), by button and by key.
6. `game/verify.sh`, a check on screen, both READMEs, `PROGRESS.md`.

Guesses, not reference data: Dragon range 300, and Titans unable to hit fliers.
Red builds an Eyrie but no walls, and never upgrades the Eyrie.

## Review
