---
id: T456
title: Dwarf Eyrie goes up, and is raised to levels 2 and 3
status: in_progress
implementer: claude
reviewer: claude
branch: claude/T456-eyrie-going-up
depends_on: [T451]
area: [art]
scope: [content/art/dwarves/eyrie/**, art/models/dwarves/eyrie/**, tasks/T451-eyrie-3d.md, tasks/T456-eyrie-going-up.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: none
---

## Goal

Owner request from the Hub Flow (2026-12-26): `animation/construction` of the Dwarf Eyrie, Original (WBC2): from empty
ground to the finished building through the approved stages, in the game camera, driven by one progress number, so it can
stop at any moment and run backwards. In the same run `animation/level-2-upgrade` and `animation/level-3-upgrade`: from
the finished level below, with scaffolding and the crane only where it changes; the rest stands and stays in use.

## Acceptance checks

- [x] Level 1: `verify_going_up.py 1` passes; film, stop and back, moments, GLB and JSON in the Hub as review.
- [ ] Level 2: the same with `verify_going_up.py 2`.
- [ ] Level 3: the same with `verify_going_up.py 3`.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `animation`.
