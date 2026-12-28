---
id: T580
title: Test of one style for all pictures on the cards
status: review
implementer: claude
reviewer: codex
branch: claude/T580-card-style-test
depends_on: [T533, T553]
area: [art]
scope: [art/concepts/ui/card-style/**, content/art/ui/card-pictures/**, PROGRESS.md, tasks/**]
validation: [manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Choose one of the four styles of the card pictures at /production/art/ui/card-pictures.
---

## Goal

The owner (2026-12-27): the pictures of upgrades and units do not go together; a test where all speak the same language, one
like the Citadel. The message was cut there, so the other two options are the agent's.

## Acceptance checks

- [x] Four options, each with the whole page of the Citadel and of the Armory, seen in a real match.
- [x] The pictures of the game did not change.

## Implementer report

A: painted like the picture of the next level of the Citadel. B: painted, sober. C: 3D models, as the units are.
How: `art/concepts/ui/card-style/README.md`. After the choice: all 26 upgrades (A, B and C) and all units and buildings (A and B) are to be made.

D, asked for by the owner after seeing the first three: six units painted like the upgrades, the place behind by class. The upgrades stay.

## Review

No independent critic ran.
