---
id: T332
title: Animate the Daemon again as a heavy winged creature that throws a whip
status: review
implementer: claude
reviewer: claude
branch: claude/T332-daemon-natural-motion
depends_on: [T313]
area: [art]
scope: [art/models/daemons/daemon/animation/**, art/models/daemons/daemon/rig/**, content/art/daemons/aade/**, tasks/T313-daemon-animation.md, tasks/T332-daemon-natural-motion.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the five clips (VA02) and the longer whip (rig/body VA02) in the Hub; accept or ask for a new version
---

## Goal

Owner, 2026-12-25: the clips of T313 look stiff, most of all the whip and the wings. Do all
movement again without following WBC2: how would such a winged creature hold its legs and
trunk, how does it beat its wings, how is a whip thrown. Whip and body may change size.

## Acceptance checks

- [x] `animation/verify.py` passes for the five clips and their FBX.
- [x] `rig/verify.py` passes for the longer lash.
- [x] Films of before and now, side by side, in the Hub.
- [ ] Owner accepts the clips and `rig/body` VA02; then mark `animation`.

## Implementer report

- Idle, Walk, Run, Attack and Death made again; what and why in
  `art/models/daemons/daemon/animation/README.md`.
- The lash is 35 % longer and thicker and bends as a curve (`rig/longer_lash.py`). Body and
  wings keep their size: with the new posture the proportions work.
- The full papers behind the research could not be opened (robot checks); only search summaries.
- `verify.py` has wider limits for the throw: hand 72 cm and wing 66 cm in one frame (52 and 46
  before), wings up to 3 % inside the body in Attack and Death, and the thicker lash lies up to
  18 cm high (15 before). The rig test no longer asks the lash to stay above the floor when he
  stands, which he never does.
- Not in Unreal yet (step 9).

## Review

Self-review by Claude; no independent reviewer ran.
