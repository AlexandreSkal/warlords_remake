---
id: T189
title: Two ways to move for every unit, checked against its balance speed
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T189-unit-gaits
depends_on: [T153, T177, T185]
area: [art, hub]
scope: [art/models/dwarves/dwarf-infantry/animation/**, art/pipeline/**, content/art/**, content/AGENTS.md, hub/**, unreal/units/**, unreal/scripts/**, unreal/WarlordsSpike/Source/**, unreal/NOTES.md, tasks/**, AGENTS.md, PROGRESS.md]
validation: [unit, e2e, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve animation/jog v001 of the Dwarf Infantry in the Hub, and decide whether the Dwarf Runner gets a faster run and a walk.
---

## Goal

Owner (2026-12-23): approves the attack of the Dwarf Infantry and asks for the
jog. New rule: from the balance speed of a unit, check that its animation
fits; when it does not, warn the owner (a button to check) and try to make a
clip for that speed. Bonuses raise the speed in the game, so every unit has
at least two ways to move; more later.

## Requirements

1. A Jog clip for the Dwarf Infantry near 200 cm/s (balance speed 4).
2. The rule and its numbers in `content/art/unit-standard.json`.
3. The Hub warns when a unit's clips do not fit its balance speed or it has
   fewer than two, and has a button that checks all units again.
4. Unreal plays the clip that fits the unit's present speed.

## Acceptance checks

- [ ] Hub tests that failed before the change and pass after it.
- [ ] Unreal tests of the choice between the two clips.
- [ ] The Infantry's feet follow the ground at 200 cm/s in the game.
