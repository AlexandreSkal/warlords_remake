---
id: T527
title: Join the Firebat and give it a skeleton of its own
status: review
implementer: claude
reviewer: claude
branch: claude/T527-firebat-rig
depends_on: [T523]
area: [art]
scope: [art/models/dwarves/aafb/rig/**, content/art/dwarves/aafb/**, art/pipeline/README.md, tasks/T523-firebat-3d.md, tasks/T527-firebat-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Accept the joined model and the rig of the Firebat in the Hub, or ask for changes.
---

## Goal

Owner request from the Hub Flow (2026-12-27): art step 7. The light body and wings in one mesh with one texture set, with bones.

## Acceptance checks

- [x] One mesh, one material, at most 6,000 triangles, 2048 px colour.
- [x] `root` on top, at most 35 bones; wings, ears, neck and jaw can move.
- [x] Every part where the accepted light model has it, but for the skin beside the body, pulled in to close the gap.
- [x] `verify.py` passes on the blend and on the exported FBX.
- [x] Six poses looked at from the game camera, mouth and wing roots also close up.
- [x] `model/assembled` and `rig/body` in the Hub as review.
- [ ] Owner accepts them; then mark `blender`.

## Implementer report

- 5,026 triangles, one material, 18 bones. No Tripo credits. `verify.py` passes.
- Change from the request: not the shared skeleton. It is a humanoid one and this bat has two wings and no legs, as with the
  Eagle (T351) and the Dragon (T506). Parts that are the same keep the shared names.
- Added: the mouth opens, for the ball of fire of its attack; the gap between skin and body is closed.
- Most stretch 7.4 cm, at the rear corner of the skin with the wings up; limits 8 cm and 3 cm for 99%, where the Eagle has 8 and 2.5.
- Known: no tongue or teeth; wings do not fold. The poses are tests, the clips are step 8. Not seen in Unreal.
- Still open from T516: in WBC2 and in our balance it belongs to the Dark Dwarves and the Daemons.

## Review

Self-review by Claude, by eye and with `verify.py`; no independent reviewer ran.
