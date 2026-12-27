---
id: T561
title: Join the Harpy and put her on the shared skeleton, with wings
status: review
implementer: claude
reviewer: claude
branch: claude/T561-harpy-rig
depends_on: [T542]
area: [art]
scope: [art/models/dwarves/aaha/rig/**, content/art/dwarves/aaha/**, art/pipeline/README.md, tasks/T542-harpy-3d.md, tasks/T561-harpy-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled and rig/body of the Harpy in the Hub (VA01 of each) and approve them, or ask for a new version.
---

## Goal

Owner request from the Hub Flow (2026-12-27): art step 7. The light body and wings in one mesh with one texture set, on the
shared skeleton.

## Acceptance checks

- [x] One mesh, one material, at most 6,000 triangles, 2048 px colour.
- [x] The shared bones unchanged, at most 35 in all; wings, legs and claws can move.
- [x] Every part where the accepted light model has it, but for forearms and hands.
- [x] `verify.py` passes on the blend and on the exported FBX.
- [x] Seven poses looked at from the game camera; face, hands, wing roots and legs also close up.
- [x] `model/assembled` and `rig/body` in the Hub as review; `art-cli.js validate` reports no problems.
- [ ] Owner accepted them.

## Implementer report

- 5,972 triangles, one material, 31 bones: the 23 shared ones and four in each wing. No Tripo credits. `verify.py` passes.
- Changed from the light model: hands turned palm down, claws bent a little to the palm.
- Found by eye and fixed: the thumbs were grey, from a smeared texture; `join.py` now refuses that.
- Most stretch 3.0 cm, at the throat in flight. No wing or hand cuts the body in the seven poses.
- Known: fingers do not move; wings do not fold; clips of other units do not fit her bird legs; 6,841 points in the GLB, more
  than other units; faint ripples on the back of the thigh, only close up. The poses are tests, the clips are step 8. Not seen in Unreal.
- Still open from T519: in WBC2 and in our balance she does not belong to the Dwarves.

## Review

Self-review by Claude, by eye and with `verify.py`; no independent reviewer ran.
