---
id: T506
title: Join the Dragon and give it a skeleton of its own
status: review
implementer: claude
reviewer: claude
branch: claude/T506-dragon-rig
depends_on: [T505]
area: [art]
scope: [art/models/dwarves/aadr/rig/**, content/art/dwarves/aadr/**, art/pipeline/README.md, tasks/T505-dragon-3d.md, tasks/T506-dragon-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve model/assembled and rig/body of the Dragon in the Hub, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-27): art step 7. The light body and wings in one
mesh with one texture set, with bones.

## Acceptance checks

- [x] One mesh, one material, at most 6,000 triangles, 2048 px colour.
- [x] `root` on top, at most 35 bones; wings, neck, jaw, tail and four legs can move.
- [x] Every part where the accepted light model has it.
- [x] `verify.py` passes on the blend and on the exported FBX; no wing cuts body or legs in the test poses.
- [x] Six poses looked at from the game camera, mouth and wing roots also close up.
- [x] `model/assembled` and `rig/body` in the Hub as review.
- [ ] Owner accepts them; then mark `blender`.

## Implementer report

- 5,992 triangles, one material, 34 bones. No Tripo credits. `verify.py` passes.
- Change from the request: not the shared skeleton. It is a humanoid one and a dragon has four legs and two wings,
  as with the Eagle (T351). Parts that are the same keep the shared names.
- Added: the mouth opens. The light model had it closed and the attack is a breath of fire. 32 triangles more.
- `verify.py` allows twice the stretch of the Eagle (16 cm), as the span is twice as large; the most measured is 14.6 cm, in `fallen`.
- Known: no tongue or teeth inside the mouth; the wings do not fold against the body. The poses are tests, the
  clips are step 8. Not seen in Unreal.

## Review

Self-review by Claude, by eye and with `verify.py`; no independent reviewer ran.
