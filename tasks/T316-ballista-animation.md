---
id: T316
title: Animate the Ballista after WBC2, rolling, shooting, reloading and falling apart
status: review
implementer: claude
reviewer: claude
branch: claude/T316-ballista-animation
depends_on: [T314]
area: [art]
scope: [art/models/dwarves/ballista/animation/**, content/art/dwarves/ballista/**, tasks/T314-ballista-rig.md, tasks/T316-ballista-animation.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the five clips (VA01) in the Hub; start the next stage or ask for a new version
---

## Goal

Owner request from the Hub Flow (2026-12-24): art step 8, with the character of the
WBC2 movement and clips of units with the same skeleton reused when they fit.

## Acceptance checks

- [x] Idle, two ways to move, attack and death, in place; one way fits the balance speed 3 (150 cm/s).
- [x] Wheels stay on the ground and turn as fast as the machine rolls.
- [x] `animation/verify.py` passes on the blend and on the five exported FBX.
- [x] Compared with the WBC2 sheets side by side.
- [x] Five clips in the Hub as review.
- [ ] Owner accepts them; then mark `animation`.

## Implementer report

- Idle, Walk, Run, Attack and Death, `animation/*` v001 (all VA01). Details in
  `art/models/dwarves/ballista/animation/README.md`.
- No clip was reused: no other unit has this skeleton.
- Ours, not in WBC2: the creak in Idle, the rattle, the visible reload and the wreck.
- The check found the bolt cutting the stock and the rear of the wreck 12 cm in the air; fixed.
  Its spin limit was raised for the Attack only, where the bow springs open in one frame (77 degrees).
- Seen as still frames and sheets, not in Unreal.
- Step `animation` is left unmarked for the owner's approval.

## Review

Self-review by Claude; no independent reviewer ran.
