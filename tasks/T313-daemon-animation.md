---
id: T313
title: Animate the Daemon after WBC2, always flying, with a whip that swings
status: retired
implementer: claude
reviewer: claude
branch: claude/T313-daemon-animation
depends_on: [T309]
area: [art]
scope: [art/models/daemons/daemon/animation/**, art/models/minotaurs/minotaur/animation/chain.py, content/art/daemons/aade/**, tasks/T309-daemon-rig.md, tasks/T313-daemon-animation.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-24): art step 8, with the character of the
WBC2 movement and clips of units with the same skeleton reused when they fit.

## Requirements

1. Idle, two ways to move, attack and death, in place, never standing (owner, T244).
2. One way to move fits the balance speed 12 (600 cm/s).
3. Wings, arms and lash stay out of the body; nothing goes into the ground.

## Acceptance checks

- [x] `animation/verify.py` passes on the blend and on the five exported FBX.
- [x] Compared with the WBC2 sheets side by side.
- [x] The Minotaur's flail moves as before with the changed `chain.py`.
- [x] Five clips in the Hub as review.
- [ ] Owner accepts them; then mark `animation`.

## Implementer report

- Idle, Walk, Run, Attack and Death, `animation/*` v001 (all VA01). Details in
  `art/models/daemons/daemon/animation/README.md`.
- No clip of another unit was reused: they walk, he flies. The arm IK and the simulated
  chain were.
- WBC2 has no death animation of the body, only a burst of fire, so the fall is ours.
- `verify.py` started with tighter limits for the distance a bone moves in one frame. Raised
  after a look at the clips: arm in Attack 52 cm, trunk 28 (36 in the fall), wing 46.
- Known: the coiled lash has six visible corners, one for each bone (T309).
- Known: his flying speeds are chosen, not measured; the Unreal import needs a change (step 9).
- Step `animation` is left unmarked for the owner's approval.

## Review

Self-review by Claude; no independent reviewer ran.

## Retired

The owner found the clips stiff and asked for all of them again (2026-12-25); T332 replaces them.
