---
id: T510
title: Animate the Dragon after WBC2, flying, breathing fire and falling
status: review
implementer: claude
reviewer: claude
branch: claude/T510-dragon-animation
depends_on: [T506]
area: [art]
scope: [art/models/dwarves/aadr/animation/**, content/art/dwarves/aadr/**, tasks/T506-dragon-rig.md, tasks/T510-dragon-animation.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the five clips (VA01) in the Hub, above all the fall in Death; start the next stage or ask for a new version
---

## Goal

Owner request from the Hub Flow (2026-12-27): art step 8, with the character of the
WBC2 movement and clips of units with the same skeleton reused when they fit.

## Acceptance checks

- [x] Idle, two ways to move, attack and death, in place; Run fits the balance speed 14 (571 cm/s).
- [x] Loops close without a jerk; Attack starts and ends on Idle frame 1.
- [x] The mouth is open and the head points down at the enemy while the fire lasts.
- [x] No wing cuts body or legs on any frame of any clip.
- [x] `animation/verify.py` passes on the blend and on the five exported FBX.
- [x] Compared with the WBC2 sheets side by side.
- [x] Five clips in the Hub as review.
- [ ] Owner accepts them; then mark `animation`.

## Implementer report

- Idle, Walk, Run, Attack and Death, `animation/*` v001 (all VA01). Details in
  `art/models/dwarves/aadr/animation/README.md`.
- No clip was reused: no other unit has this skeleton. The scripts come from the Eagle (T355).
- Ours, not in WBC2: Walk, the open mouth and sweep of the head, and the whole fall (WBC2 shows a cloud of pieces).
- The fire is an effect for Unreal; frames 18 to 32 are marked for it, the hit is 21.
- Seen as still frames and sheets, not in Unreal.
- Step `animation` is left unmarked for the owner's approval.

## Review

Self-review by Claude; no independent reviewer ran.
