---
id: T639
title: Which units need effects, checked in WBC2
status: review
implementer: claude
reviewer: claude
branch: claude/T639-wbc2-vfx-survey
depends_on: [T611]
area: [data, docs]
scope: [reverse-engineering/notes/effects.md, reverse-engineering/README.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: say whether the order at the end of reverse-engineering/notes/effects.md is right
---

## Goal

The owner asked (2026-12-29) to see every unit that needs visual effects, checked in the original game with
REA, before more effects are made. No effect is made here.

## Requirements

1. Every kind of shot, spell and state of a unit in WBC2, with who uses it.
2. What our game shows already, and what is missing for the units in it.
3. An order to make them in.

## Acceptance checks

- [x] Every sprite in SHOOT of `Army.cfg` is in the table.
- [x] The spells come from the program, not only from the manual.
- [ ] The owner agrees with the order.

## Result

`reverse-engineering/notes/effects.md`. Read from the program and from decoded sprites; nothing was
watched in a match. Not reviewed by an independent critic.
