---
id: T612
title: Smaller head for the Axe Woman
status: done
implementer: claude
reviewer: claude
branch: claude/T612-axe-woman-head
depends_on: [T609]
area: [art]
scope: [content/art/dwarves/dwarf-hero-axe-woman/**, art/models/dwarves/dwarf-hero-axe-woman/**, tasks/T609-axe-woman-animation.md, tasks/T612-axe-woman-head.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request in the chat (2026-12-28): before Unreal, make her head a little smaller, in proportion with the dwarfs already made.

## Acceptance checks

- [x] About 5.2 heads tall, as `style.json` says, compared in one picture with eight other dwarfs (4.4 before).
- [x] Nothing that the larger hair hid shows on the shoulders.
- [x] `rig/verify.py` and `animation/verify.py` pass, FBX included; the five clips made again on the new body.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [x] Owner accepted head, skeleton and clips in the chat (2026-12-28).

## Implementer report

`small_head()` in `rig/join.py`; notes in `rig/README.md`. She is 1.44 m tall now, 1.50 before; the body did not change. Not seen in Unreal.

## Review

Self-review by Claude, by eye and both `verify.py`; no independent reviewer ran.
