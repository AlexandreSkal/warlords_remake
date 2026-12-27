---
id: T508
title: Animate the Catapult after WBC2, rolling, throwing and falling apart
status: review
implementer: claude
reviewer: claude
branch: claude/T508-catapult-animation
depends_on: [T502]
area: [art]
scope: [art/models/dwarves/asca/animation/**, content/art/dwarves/asca/**, tasks/T502-catapult-rig.md, tasks/T508-catapult-animation.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the five clips (VA01) in the Hub; start the next stage or ask for a new version
---

## Goal

Owner request from the Hub Flow (2026-12-27): art step 8, with the character of the
WBC2 movement and clips of units with the same skeleton reused when they fit.

## Acceptance checks

- [x] Idle, two ways to move, attack and death, in place; Run fits the balance speed 3 (286 cm/s).
- [x] Wheels stay on the ground and turn as fast as the machine rolls.
- [x] Arm, counterweight and sling cut nothing in Idle, Walk, Run and Attack.
- [x] `animation/verify.py` passes on the blend and on the five exported FBX.
- [x] Compared with the WBC2 sheets side by side.
- [x] Five clips in the Hub as review.
- [ ] Owner accepts them; then mark `animation`.

## Implementer report

- Idle, Walk, Run, Attack and Death, `animation/*` v001 (all VA01). Details in
  `art/models/dwarves/asca/animation/README.md`.
- No clip was reused: no other unit has this skeleton. The scripts come from the Battering Ram (T433).
- Ours, not in WBC2: the sway in Idle, the rattle, the recoil, the winch and levers, and the wreck.
- In the wreck the arm lies partly inside beams and planks; it hardly shows from the game camera.
- Seen as still frames and sheets, not in Unreal.
- Step `animation` is left unmarked for the owner's approval.

## Review

Self-review by Claude; no independent reviewer ran.
