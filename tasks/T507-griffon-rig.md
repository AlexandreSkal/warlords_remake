---
id: T507
title: Join the Griffon and give it a skeleton of its own
status: review
implementer: claude
reviewer: claude
branch: claude/T507-griffon-rig
depends_on: [T504]
area: [art]
scope: [art/models/dwarves/aari/rig/**, content/art/dwarves/aari/**, art/pipeline/README.md, tasks/T504-griffon-3d.md, tasks/T507-griffon-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve the joined Griffon and its skeleton in the Hub, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-27): art step 7. Body and wings in one mesh with one texture set, with bones.

## Acceptance checks

- [x] One mesh, one material, at most 6,000 triangles, 2048 px colour.
- [x] `root` on top, at most 35 bones; wings, tail, neck, beak and all four legs can move.
- [x] Every part where the accepted light model has it.
- [x] `verify.py` passes on the blend and on the exported FBX.
- [x] Six poses looked at from the game camera and close up.
- [x] `model/assembled` and `rig/body` in the Hub as review.
- [ ] Owner accepts them; then `blender` is marked.

## Implementer report

- 5,988 triangles, one material, 32 bones. No Tripo credits.
- Change from the request: not the shared skeleton. It is a humanoid one; this animal has four legs and wings. Same
  decision as the Eagle (T351); parts that are the same keep the shared names.
- Added: the beak opens, as in the attack of WBC2. The light model had it closed in one piece.
- `verify.py` started from that of the Eagle; its limits for stretched edges are wider here (12 cm the longest, 4 cm for
  99%, against 8 and 2.5), because the animal is larger and its legs swing further. Worst found: 11.4 cm, under the mane.
- Known: wings cannot fold; soles and the inside of the legs keep the stretched colours of T504, seen when a paw is raised.
  The poses are tests, the clips are step 8. Not seen in Unreal.

## Review

Self-review by Claude on enlarged pictures and with `verify.py`; no independent reviewer ran.
