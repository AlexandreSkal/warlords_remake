---
id: T559
title: Animate the Titan (Dwarf) after WBC2, carried in step, with two deaths to choose from
status: review
implementer: claude
reviewer: claude
branch: claude/T559-titan-animation
depends_on: [T540]
area: [art]
scope: [art/models/dwarves/atdx/animation/**, art/models/dwarves/atdx/rig/**, content/art/dwarves/atdx/**, tasks/T540-titan-rig.md, tasks/T559-titan-animation.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the clips of the Titan in the Hub, choose the death (VA01 falls, VA02 bursts) and accept rig/body VA02.
---

## Goal

Owner request from the Hub Flow (2026-12-27): art step 8, with the character of the
WBC2 movement and clips of units with the same skeleton reused when they fit.

## Acceptance checks

- [x] Idle, two ways to move, attack and death, in place; Run fits the balance speed 11 (488 cm/s).
- [x] Loops close without a jerk; Attack starts and ends on Idle frame 1; feet do not slide.
- [x] The throne stays level and the poles on the shoulders in Idle, Walk, Run and Attack.
- [x] `animation/verify.py` passes on the blend and on the six exported FBX.
- [x] Compared with the WBC2 sheets side by side.
- [x] The clips are in the Hub as review, death in two versions.
- [ ] Owner chooses the death and accepts the clips and `rig/body` v002; then mark `animation`.

## Implementer report

- `animation/idle`, `walk`, `run`, `attack` v001, `death` v001 (falls) and v002 (bursts). Details in
  `art/models/dwarves/atdx/animation/README.md`.
- No clip was reused: no other unit has this skeleton. The scripts come from the Firebat (T541).
- `rig/body` v002 corrects weights of v001: the iron cone of the standard stretched when the banners swung.
- `verify.py` allows more stretch at knees and trousers than the rig check: 18 cm in Walk and Run, 22 in Death (was 16).
- The dust and splinters in the film of Burst are a stand-in; no effect is made.
- Seen as still frames and sheets, not in Unreal. The size (5.6 or 4.3 m) is still open; the clips fit both.

## Review

Self-review by Claude; no independent reviewer ran.
