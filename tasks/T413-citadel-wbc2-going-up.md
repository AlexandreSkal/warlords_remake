---
id: T413
title: Construction of the clay Citadel (Original, WBC2), and its upgrades to levels 2 to 5
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T413-citadel-wbc2-going-up
depends_on: [T401]
area: [art]
scope: [content/art/dwarves/citadel-wbc2/**, art/models/dwarves/citadel-wbc2/**, art/models/dwarves/armory/align_places.py, tasks/T401-citadel-wbc2-3d.md, tasks/T413-citadel-wbc2-going-up.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: "Watch the clay Citadel going up in the Hub (Production, Art, dwarves/citadel-wbc2, Animation) and approve or leave a note, from level 1 up."
---

## Goal

Owner request from the Hub Flow (2026-12-25): `animation/construction` for `dwarves/citadel-wbc2`, from empty ground
through the approved stages to the finished level 1, in the game camera, driven by one progress number, so it stops at any
moment and runs backwards. Then `animation/level-2-upgrade` to `level-5-upgrade`: each from the finished level below, on the
same plot, with scaffolds and the crane only where it changes; what stays stands and is in use. Commit level by level.

## Acceptance checks

- [ ] `verify_going_up.py` passes for every level: empty ground, the approved stages and light model for level 1; the approved
  model of the level below at 0 and that of the level at 1 for the others; no jumps; the same picture in both directions.
- [ ] Films in the game camera, with only Dwarven Smiths and one crane; a second film of each stops and runs backwards.
- [ ] Everything in the Hub as review; `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner accepts them; then mark `animation`.

## Implementer report

(Written level by level below.)

## Review

(Self-review; see the end of the report.)
