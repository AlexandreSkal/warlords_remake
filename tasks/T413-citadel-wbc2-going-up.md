---
id: T413
title: Construction of the clay Citadel (Original, WBC2), and its upgrades to levels 2 to 5
status: review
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

- [x] `verify_going_up.py` passes for every level: empty ground, the approved stages and light model for level 1; the approved
  model of the level below at 0 and that of the level at 1 for the others; no jumps; the same picture in both directions.
- [x] Films in the game camera, with only Dwarven Smiths and one crane; a second film of each stops and runs backwards.
- [x] Everything in the Hub as review; `node hub/server/art-cli.js validate` reports no problems.
- [ ] The owner accepts them; then mark `animation`.

## Implementer report

- `animation/construction`, `level-2-upgrade`, `level-3-upgrade`, `level-4-upgrade`, `level-5-upgrade`: each v001 (VA01 of its
  slot), as review, with two films, a sheet of moments, the GLB with the hours of every piece and its JSON.
- `verify_going_up.py <level>` passes for the five levels, also on the GLB files: approved models corner by corner within
  2 cm (the clay in the tub is that of stage 1 throughout), the same picture both ways, the load clear of what is under it.
- Limits set here, not by a document: a piece moves less than 1.0 m from frame to frame at level 1 and 1.3 m in the
  upgrades, where the tub on the swinging crane is the fastest thing.
- Most triangles at once: 18,741; 20,315; 24,251; 20,473; 20,661. Over the 15,000 of a finished building, only while it is
  built, as with the Armory (25,768).
- New against the approved pictures: scaffolds beside the gate after stage 2; in the upgrades all scaffolds, a longer jib
  at levels 4 and 5, boards over open towers.
- Old domes leave plate by plate and new ones come from the ground: old iron is not used again.
- Checked by eye, not measured: Smiths may pass through each other, poles or ladders for a moment.
- No model changed, so no level above needs to be redone.
- Six GLB files of T401 (`model/body`, `light`, `stage-1`, `stage-2`, `level-2`, `level-2-light`) were missing from the media
  folder; copied back from its `.trash` after comparing their sha256 with `art.json`.
- Rendered in Blender (Eevee) on the meadow of the approved pictures. Not in Unreal.

## Review

Self-review by Claude on frames of all ten films; no independent reviewer ran.
