---
id: T085
title: Eyrie with fliers, and walls
status: done
implementer: codex       # last finding fixed by Claude, 2026-12-16 (owner request)
reviewer: codex
branch: claude/T085-eyrie-walls
depends_on: [T083]
area: [simulation, gameplay]
scope: [game/**, simulation/**, bridge/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 4
attempts: 3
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

Codex completed the handoff on 2026-12-16. Changed bridge/extension.cpp,
game/{economy,economy_test,main,visuals/models}.gd and both READMEs.
Godot first reported missing upgrades(), then failed assertions for airborne
height and three dragged wall sites. Both viewport and keyboard exercises
now pass. Rendered all five models and removed a redundant shadow.
game/verify.sh reported "Simulation and desktop checks passed".

## Review

### Reviewer (Codex) 1

1. simulation/world.hpp:1203 rejects unreachable fliers too late for Shift attacks.
2. simulation/world.hpp:827 and game/economy.gd:364 must check the selected Eyrie level for recruitment feedback.

Optional follow-up: integer wall geometry, cumulative preview costs and building-specific upgrade messages.

Codex revision 1. simulation/eyrie_test.cpp failed on !moving.queue_attack
and on the missing site parameter. Updated simulation/world.hpp,
bridge/extension.cpp and game/economy.gd to reject unreachable targets,
query the focused site and name it in upgrade messages. The focused tests
and game/verify.sh passed.

### Reviewer (Codex) 2

1. simulation/world.hpp:180,627 ignores airborne occupancy when spawning consecutive fliers. Cover recruitment without a rally point and use the correct collision layer.

Optional: add the Eyrie to the Palace level 3 unlock message.

Codex revision 2. The new simulation/eyrie_test.cpp assertion failed because
the Eagle and Pegasus had identical coordinates. simulation/world.hpp now
checks occupancy on the recruit's layer. game/economy.gd lists the Eyrie at
Palace level 3. game/verify.sh passed.

### Reviewer (Codex) 3

1. simulation/world.hpp:477,529. Ground shooters and AI can abandon an airborne target over an obstacle because they route to its exact location. Find a reachable firing position within range and test this case.

Blocked after exceeding two revision attempts. All three earlier findings are fixed. Optional follow-up: ignore airborne units during ground placement, account for cumulative wall costs and use integer wall geometry.

Claude revision 3, 2026-12-16 (owner request, one more attempt allowed).
simulation/eyrie_test.cpp first failed in three new cases: a blue and a red
Squire against an Eagle over a grove, and twelve Squires where the first to
arrive kept the rest out of range. Ground shooters now walk to the first point
within range of a flier (`nav::search` takes a range; `chase()` in
simulation/world.hpp serves both `engage()` and `pursue()`), and look for
another free spot in range when theirs is taken. After a failed search a unit
waits 20 ticks before the next one, because each covers the whole map: with an
unreachable flier the cost fell from 36 to 1.8 ms per tick and unit. A fourth
case, written after that change, covers the attack resuming by itself.
game/verify.sh passed ("Simulation and desktop checks passed"). Not checked on
screen. No independent reviewer ran on this revision yet.

Known limit: around a small grove there is room for about 19 Squires in range;
the others wait behind. T082 also changes
world.hpp, so the second of the two to merge rebases on the other.

### Integration after T082 (Codex)

Reconciled simulation/Makefile, human_combat.hpp, world.hpp and game/economy.gd
to keep both suites, Hero, conversion locks and Eyrie upgrades. The combined
fixture_test.cpp:21 failed at growth.level(2)==5 with only 464 stone. After
the first eight miners, red now accounts for Eyrie stone when assigning more.
The original fixture and full game/verify.sh passed without changing deadlines.

### Reviewer (Codex) 4

Approved a0ac9d3. Clean game/verify.sh and encoding passed. Windowed Godot
showed wall placement, Eyrie recruitment and a Squire moving from -12 to
-4.5 and reducing an Eagle over trees from 5000 to 4976 HP. Follow-ups in T089.
