---
id: T087
title: Walking speed and sight of each Human unit
status: done
implementer: codex
reviewer: codex
branch: codex/T087-unit-speed-sight
depends_on: [T082, T085]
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

Units differ in pace and sight as in WBC2. Today all walk at 15 hundredths of a
unit per tick and see 10 world units.

## Context

Reference speed and view, from `units.json` and `units-merged.json`: Peasant 8
Average, Pikeman 9 Average, Squire 12 Average, Mercenary 17 Long, Knight 14
Short, Knight Lord 15 Short, Black and White Mage 8 Average, Red Mage 9 Average,
Sirian 15 Average, Catapult 3 Long, Eagle 12 Extreme, Pegasus 16 Average, Dragon
14 Very Long. How a speed point becomes distance is unknown. The notes of T081
(`reverse-engineering/notes/gameplay.md`) may have measurements. At 1:1 a
Catapult would need four minutes to cross the map, so a compressed scale is fine
if it keeps the order.

## Requirements

1. Speed and sight are part of `Stats`, with the current values as defaults.
2. `advance_units()` and `observe()` use them. The two-way gate planner spaces
   units for a speed of 15 (`16 ticks of headway`), so slower units need more.
3. A group keeps its members' own pace, as in WBC2.

## Acceptance checks

- [x] Simulation tests that failed first: pace, sight and a mixed group.
- [x] `make -C simulation crowd` still passes, also with slow units in a gate.
- [x] `game/verify.sh` passes.

## Implementer report

simulation/vision_test.cpp failed on mixed pace and the short sight boundary.
simulation/crowd_test.cpp stalled at 18/0 with 100 Catapults. Added compressed
speeds (9–18) and sight (9/10/12/14/16) in simulation/human_combat.hpp,
applied them in simulation/world.hpp with speed-based gate spacing and
documented both in simulation/README.md. Updated travel expectations in
simulation/eyrie_test.cpp and game/{scenario,fog,waypoints}_test.gd.
Crowd passed (slow crossing 3827 ticks). Full game/verify.sh passed.

## Review

Approved 573a5dc in a separate read-only Codex review. Clean game/verify.sh
and encoding checks passed. No blocking findings.
