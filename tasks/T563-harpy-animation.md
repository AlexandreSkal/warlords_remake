---
id: T563
title: Animate the Harpy after WBC2, with a fall for her death
status: review
implementer: claude
reviewer: claude
branch: claude/T563-harpy-animation
depends_on: [T561]
area: [art]
scope: [art/models/dwarves/aaha/animation/**, art/pipeline/README.md, content/art/dwarves/aaha/**, tasks/T563-harpy-animation.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the five clips of the Harpy in the Hub (VA01 of each) and choose her death, the fall (VA01) or a burst as in WBC2.
---

## Goal

Owner request in chat (2026-12-27), after approving the rig: art step 8, with the character of the WBC2 movement.

## Acceptance checks

- [x] Idle, two ways to move, attack and death, in place; Run fits the balance speed 9 (444 cm/s).
- [x] Loops close without a jerk; Attack starts and ends on Idle frame 1.
- [x] In the attack the wings are high before the kick and beat down after it, as in WBC2.
- [x] `animation/verify.py` passes on the blend and on the five exported FBX: no wing or hand cuts the body on any frame.
- [x] Idle, Run and Attack compared with the WBC2 sheets side by side.
- [x] The clips are in the Hub as review.
- [ ] Owner accepts the clips and chooses the death; then mark `animation`.

## Implementer report

- `animation/idle`, `walk`, `run`, `attack` and `death`, each v001. Details in `art/models/dwarves/aaha/animation/README.md`.
- Ours, not in WBC2: Walk, the drop of the attack and the fall. WBC2 only shows a burst; that clip is not made.
- Seen as still frames and sheets, not played, and not in Unreal.

## Review

Self-review by Claude; no independent reviewer ran.
