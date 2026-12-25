---
id: T309
title: Join the Daemon and give him the shared skeleton, wings and whip with bones
status: review
implementer: claude
reviewer: claude
branch: claude/T309-daemon-rig
depends_on: [T306]
area: [art]
scope: [art/models/daemons/daemon/rig/**, content/art/daemons/aade/**, tasks/T306-daemon-closer-wings.md, tasks/T309-daemon-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled and rig/body (VA01) in the Hub; start the animation or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-24): art step 7. Body, wings and whip in
one mesh with one texture set, on the shared humanoid skeleton.

## Acceptance checks

- [x] One mesh, one material, at most 6,000 triangles, 2048 px colour.
- [x] The shared skeleton, no fingers, at most 35 bones; wings and lash can move.
- [x] The whip closed in the right hand; the wings where the owner accepted them.
- [x] `verify.py` passes on the blend and on the exported FBX.
- [x] Bent in six poses, four of them flying, and looked at from the game camera.
- [x] `model/assembled` and `rig/body` in the Hub as review.
- [ ] Owner accepts them.

## Implementer report

- 5,995 triangles, 35 bones (23 shared, 6 wings, 6 lash), one material. No Tripo credits.
- The first beat pose pushed the shoulder through the wing skin and the check let it
  pass at 1.4%. The check now looks closer to the root and allows 0.3%, and the
  poses beat from the wrist.
- Known: the coiled lash is a loop with six visible corners, one for each bone.
  The poses are tests, the clips are step 8. Not in Unreal yet (step 9).

## Review

Self-review by Claude; no independent reviewer ran.
