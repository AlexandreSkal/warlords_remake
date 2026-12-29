---
id: T609
title: Animate the Axe Woman
status: review
implementer: claude
reviewer: claude
branch: claude/T609-axe-woman-animation
depends_on: [T606]
area: [art]
scope: [content/art/dwarves/dwarf-hero-axe-woman/**, art/models/dwarves/dwarf-hero-axe-woman/**, tasks/T609-axe-woman-animation.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch the five clips of the Axe Woman in the Hub and approve them, with rig/body and model/assembled v002.
---

## Goal

Owner request in the chat (2026-12-28), after accepting the skeleton: the clips of the Axe Woman (art step 8).

## Acceptance checks

- [x] Idle, Walk, Run, Attack and Death, in place, 24 fps; loops close.
- [x] Feet move with the ground (worst slip 1.7 cm a frame, in Run); both hands stay on their hafts and the right one does not slide in the blow.
- [x] Two ways to move; Run fits the balance speed (plays at 1.01 for 421 cm/s).
- [x] The FBX files give the same poses as the source (`animation/verify.py` passes).
- [x] The rig changed for the clips passes its own `rig/verify.py`.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepted the clips.

## Implementer report

How: `art/models/dwarves/dwarf-hero-axe-woman/animation/README.md`. The clips showed two faults of the rig, mended in `rig/body` and
`model/assembled` v002: hair joined to the shoulder cap, and boots tearing when she kneels. Not seen in Unreal.

## Review

Self-review by Claude, by eye and both `verify.py`; no independent reviewer ran.
