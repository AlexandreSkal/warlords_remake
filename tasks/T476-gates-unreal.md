---
id: T476
title: Gates in walls in the Unreal game
status: blocked
implementer: codex
reviewer: codex
branch: codex/T476-gates-unreal
depends_on: []
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, content/mechanics/**, content/mechanics-map/**]
validation: [unit, manual]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Say when to start it (backlog)
---

## Goal

Owner, 2026-12-26: what the Godot prototype had and Unreal does not becomes a
task. A wall can have a gate that opens to its own side and can be locked.

## Context

- Rule and values: `content/mechanics/gate.json`, card `construction/gates`:
  4 cells long and 1 deep, 80 gold, 160 stone, 50 s (owner, T114 and T118).
- Unreal has only single wall pieces of 2x2 cells, with no click and drag and no
  sections (card `construction/walls`). The gate of the prototype replaced
  one-cell walls: 4x1 does not fit pieces two cells deep. Ask the owner about
  the size before building it.
- Units walk on a nav mesh that is the same for both sides; a gate open to one
  side only needs its own answer there. T071 and T118 had crowds stuck in
  narrow gates.
- Art: no gate has a concept yet; a plain block stands in.
- Prototype: `simulation/gate_test.cpp`, `game/economy.gd`; T114, T118.
- Read the prototype with `git show godot-final:<file>`; it is a reference, not
  code to copy (T144, T473).

## Requirements

1. Builders place a gate on free cells, turned with R, or over their own
   straight wall, where it turns with the wall; a bend refuses it.
2. Finished, it opens to units of its side, several side by side, and is a wall
   to all others, who can attack it. Destroyed, it leaves a gap.
3. Its owner locks and opens it by button and key (L). A locked gate closes
   once nobody of its side stands in it.
4. The computer's units do not get stuck at gates, its own or the enemy's.

## Acceptance checks

- [ ] Tests: own unit passes, enemy does not, locked stops both, destroyed opens.
- [ ] Test: a group of 20 crosses without getting stuck.
- [ ] Build, turn and lock by click and by key in `Game/Hud/WarScreenTest.cpp`.
- [ ] Values come from `content/`; the cards of the mechanics map get their new
  `unreal` state in the same commit.
- [ ] `unreal/scripts/build_and_test.sh Warlords.Game` passes.

## Implementer report

## Review
