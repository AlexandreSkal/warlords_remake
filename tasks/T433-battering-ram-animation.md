---
id: T433
title: Animate the Battering Ram after WBC2, rolling, striking and falling apart
status: review
implementer: claude
reviewer: claude
branch: claude/T433-battering-ram-animation
depends_on: [T426]
area: [art]
scope: [art/models/dwarves/asba/animation/**, content/art/dwarves/asba/**, tasks/T426-battering-ram-rig.md, tasks/T433-battering-ram-animation.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the five clips (VA01) in the Hub; start the next stage or ask for a new version
---

## Goal

Owner request from the Hub Flow (2026-12-26): art step 8, with the character of the
WBC2 movement and clips of units with the same skeleton reused when they fit.

## Acceptance checks

- [x] Idle, two ways to move, attack and death, in place; Run fits the balance speed 3 (286 cm/s).
- [x] Wheels stay on the ground and turn as fast as the machine rolls.
- [x] The log swings without touching frames, spikes or wheels.
- [x] `animation/verify.py` passes on the blend and on the five exported FBX.
- [x] Compared with the WBC2 sheets side by side.
- [x] Five clips in the Hub as review.
- [ ] Owner accepts them; then mark `animation`.

## Implementer report

- Idle, Walk, Run, Attack and Death, `animation/*` v001 (all VA01). Details in
  `art/models/dwarves/asba/animation/README.md`.
- No clip was reused: no other unit has this skeleton. The scripts come from the Ballista (T316).
- Ours, not in WBC2: the sway in Idle, the rattle, the rebound and the wreck.
- In the wreck the log lies partly inside beams and posts; not seen from the game camera.
- Seen as still frames and sheets, not in Unreal.
- Step `animation` is left unmarked for the owner's approval.

## Review

Self-review by Claude; no independent reviewer ran.
