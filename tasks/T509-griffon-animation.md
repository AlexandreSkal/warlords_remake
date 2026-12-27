---
id: T509
title: Animate the Griffon after WBC2, flying, striking with both paws and falling
status: review
implementer: claude
reviewer: claude
branch: claude/T509-griffon-animation
depends_on: [T507]
area: [art]
scope: [art/models/dwarves/aari/animation/**, content/art/dwarves/aari/**, tasks/T507-griffon-rig.md, tasks/T509-griffon-animation.md, PROGRESS.md]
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

- [x] Idle, two ways to move, attack and death, in place; Run fits the balance speed 14 (571 cm/s).
- [x] Attack starts and ends on Idle frame 1; loops close without a jerk.
- [x] Wings stay rooted and never enter the body; the dead Griffon rests on the ground.
- [x] `animation/verify.py` passes for each clip, on the blend and on the exported FBX.
- [x] Attack compared with the WBC2 sheet side by side; the others by eye.
- [x] Five clips in the Hub as review.
- [ ] Owner accepts them; then mark `animation`.

## Implementer report

- `animation/idle`, `walk`, `run`, `attack` and `death`, each v001 (VA01). Details in
  `art/models/dwarves/aari/animation/README.md`.
- No clip was reused: no other unit has this skeleton. The method and scripts come from the Eagle (T355).
- Ours, not in WBC2: the drop in Attack and the whole fall in Death.
- `verify.py` allows faster paws and wing tips in Attack than the Eagle's (55 and 60 cm a frame), looser skin (12 cm,
  as in the rig check) and does not check whether legs or beak cut the body: that was looked at in close-ups.
- Seen as still frames and sheets, not in Unreal.
- Step `animation` is left unmarked for the owner's approval.

## Review

Self-review by Claude; no independent reviewer ran.
