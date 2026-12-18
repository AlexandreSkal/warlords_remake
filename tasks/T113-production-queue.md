---
id: T113
title: Unlimited recruit queue and repeating production cycles
status: done
implementer: claude
reviewer: claude
branch: claude/T113-production-queue
depends_on: [T112]
area: [gameplay]
scope: [simulation/**, bridge/**, game/**]
validation: [unit, manual]
critics: [critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session). Recruiting stops at five queued units (`site.queued() >= 5` in
`simulation/world.hpp`). The owner wants to queue as many as he likes, and a
WBC2-style repeat: mark White Mage, Red Mage and Black Mage as repeating and
the building keeps producing White, Red, Black, White, Red, Black...

## Requirements

1. Look up how WBC2 repeat/continuous production works (decompiled code,
   Help/cfg text or a scripted session); record it in reverse-engineering/notes.
2. Remove the five-unit cap (keep a sane technical limit, documented).
3. Repeat toggle per unit type in a building; repeating types are produced in
   the order they were marked, cycling while resources allow; the queue panel
   shows the cycle. Payment keeps the current rule (say which in the report).
4. Click and key coverage in game/economy_test.gd (AGENTS.md rule).

## Acceptance checks

- [x] Test: queue 12 units in one building.
- [x] Test: White, Red, Black on repeat come out W, R, B, W, R, B.
- [x] Test: turning repeat off stops after the current unit.

## Implementer report

Claude, 2026-12-18, branch `claude/T113-production-queue`, commits `458abe4`
(simulation) and `fa8b719` (bridge, game, notes, README).

WBC2 (notes in `reverse-engineering/notes/gameplay.md`, "Production queue
and Continuous Production"): Continuous Production is one checkbox per
building (Game.txt [0623]-[0625] "When a unit has finished building it is
added back onto the rear of the current queue"; drawn by `0x4cfbc0`, flag byte
`+0x17c` flipped by `0x4cda90` button 0x36). The queue shows six units and a
counter for the rest; a unit is paid "at the instant that a unit starts
production"; right-click on a queued picture removes it (Hot_Keys.txt). No
modifier-click exists, so the owner's per-type repeat was built as asked.

Behaviour:
- Simulation: cap of five replaced by `World::max_queue` = 99 (technical
  limit, documented in simulation/README.md). `unqueue(id, index)` removes a
  unit and refunds its full price; removing the first restarts the next.
  `toggle_repeat(id, role)` marks/clears a type; `repeating(id)` lists marks
  in order. When a building's queue runs empty (same tick the last unit
  leaves) it trains the next marked type, cycling in mark order. Units queued
  by hand go first. Short of resources it waits for that type (order kept); a
  type it can no longer train (lost requirement, second unique) is skipped.
  Clearing a mark stops after the unit under way. Conversion clears the cycle.
- Payment: unchanged rule, paid when a unit joins the queue. A hand-queued
  unit is paid at queue time, so a long queue is refused once resources run
  out and holds all its cost up front (refunded on removal). A repeating unit
  joins the queue only as it starts, so it is paid at start.
- Game: Ctrl + recruit F key or Ctrl + click toggles repeat (status "X on
  repeat" / "X off repeat · Stops after the unit under way"); recruit buttons
  show "×N" queued and a loop icon (drawn texture) when repeating. Under the
  buttons a queue row: six slots (first with progress %), "+N", and "Repeat
  White Mage → Red Mage → Black Mage". Right-click a slot or Backspace (last
  unit) removes with price back. Badge says "Repeat waits for resources" when
  idle for want of them. Panel details "Queue N" instead of "Q N/5".
- Bridge: `unqueue`, `toggle_repeat`, `production`, `repeating`, `max_queue`.
- Red AI unchanged (does not use repeat); its tests pass.
- Known effect: while a building repeats, its queue is rarely empty, so
  Upgrade and research there wait until repeat is cleared (same rule as a
  queue today).

Tests (red first):
- `simulation/human_base_test.cpp` `long_queue`: 12 Pikemen queued and all
  trained, up to 99 then refused, unqueue refunds, removing the first restarts
  it. `repeat_cycle`: W, R, B marked -> W, R, B, W, R, B; hand-queued Black
  goes after the White under way and before Red; all marks off -> only the Red
  under way comes out; types marked while the first is under way follow it
  (failed first: W, W, R..., fixed); short of crystal/gold the cycle waits
  and keeps its order. `queue` no longer expects the cap of five.
- `game/economy_test.gd` `exercise_production`, key and click passes,
  advancing the simulation: 12 Pikemen by F1/button, "Pikeman ×12", six slots
  and "+6" inside the panel; one removed by right-click on a slot (click) or
  Backspace (key) with 40 metal back; 11 come out. Ctrl+F1-F3 / Ctrl+click
  mark White, Red, Black; loop icons and the cycle line shown; six mages come
  out W, R, B, W, R, B; Ctrl again clears them, only the White under way
  follows and the queue empties.

Results: `make -C simulation test` passed; `game/verify.sh` (worktree)
"Simulation and desktop checks passed", no ERROR lines.
Critic checklists (gameplay, UI): no blocking point found; the upgrade/research
wait above and full refund on removal are design choices for the owner.

## Review

Claude coordinator review: simulation tests and game/verify.sh rerun on pc-gamer, green. Merged. No independent reviewer ran.
