---
id: T541
title: Animate the Firebat after WBC2, fluttering, spitting fire and dying in two ways
status: review
implementer: claude
reviewer: claude
branch: claude/T541-firebat-animation
depends_on: [T529]
area: [art]
scope: [art/models/dwarves/aafb/animation/**, art/pipeline/README.md, content/art/dwarves/aafb/**, tasks/T529-firebat-slim.md, tasks/T541-firebat-animation.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Accept idle, walk, run and attack of the Firebat in the Hub (each VA01). The death is chosen, VA02.
---

## Goal

Owner request from the Hub Flow (2026-12-27): art step 8, with the character of the
WBC2 movement and clips of units with the same skeleton reused when they fit.

## Acceptance checks

- [x] Idle, two ways to move, attack and death, in place; Run fits the balance speed 14 (571 cm/s).
- [x] Loops close without a jerk; Attack starts and ends on Idle frame 1.
- [x] The mouth is open and the head points down while it spits, with the wings high as in WBC2.
- [x] No wing cuts the body on any frame.
- [x] `animation/verify.py` passes on the blend and on the six exported FBX.
- [x] Idle, Run and Attack compared with the WBC2 sheets side by side.
- [x] The clips are in the Hub as review, death in two versions.
- [x] Owner chooses the death: VA02, bursts in fire (2026-12-27, in chat).
- [ ] Owner accepts the other four clips; then mark `animation`.

## Implementer report

- `animation/idle`, `walk`, `run`, `attack` v001, `death` v001 (falls) and v002 (bursts). Details in
  `art/models/dwarves/aafb/animation/README.md`.
- No clip was reused: no other unit has this skeleton. The scripts come from the Dragon (T510).
- Ours, not in WBC2: Walk, the dive of the attack and the fall.
- In Burst a wing joint may turn up to 45 degrees in a frame (35 in the others): it is thrown open.
- The fire in the films is a stand-in; the real effect is not made.
- Seen as still frames and sheets, not in Unreal. Step `animation` is left unmarked.

## Review

Self-review by Claude; no independent reviewer ran.
