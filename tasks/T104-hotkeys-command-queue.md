---
id: T104
title: Actions on F1-F9, mixed groups and a Shift queue for every command
status: todo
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

- [ ] Test: F1 recruits from a selected building; 1 selects a group.
- [ ] Test: mixed White and Red Mage group lists both spell sets.
- [ ] Test: move, spell, move queued with Shift run in order.

## Implementer report

## Review
