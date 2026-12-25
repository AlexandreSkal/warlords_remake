---
id: T307
title: Animate the Human Peasant after WBC2
status: review
implementer: claude
reviewer: claude
branch: claude/T307-peasant-animation
depends_on: [T303]
area: [art]
scope: [art/models/humans/peasant/animation/**, content/art/humans/peasant/**, tasks/T303-peasant-rig.md, tasks/T307-peasant-animation.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the six clips (VA01) in the Hub; start the next stage or ask for a new version
---

## Goal

Owner request from the Hub Flow (2026-12-24): art step 8, with the character of the
WBC2 movement and clips of units with the same skeleton reused when they fit.

## Requirements

1. Idle, two ways to move, attack and death on the shared skeleton, in place.
2. One way to move fits the balance speed 8 (400 cm/s).
3. Feet do not slide; the hammer stays in the hand and out of the body.

## Acceptance checks

- [x] `animation/verify.py` passes on the blend and on the six exported FBX.
- [x] Compared with the WBC2 sheets `f`, `a` and `d` side by side.
- [x] Six clips in the Hub as review.
- [ ] Owner accepts them; then mark `animation`.

## Implementer report

- Walk, Run, Idle, Attack, IdleWipe and Death, `animation/*` v001 (all VA01).
  Details in `art/models/humans/peasant/animation/README.md`.
- Run reuses the captured motion of the Dwarf Runner, Walk that of the Runner and the
  Infantry; the solver is that of the Dwarven Smith.
- The attack keeps the low stab of WBC2, with the point of the hammer for the knife.
- `verify.py` comes from the Dwarven Smith. Changed limits: in Run a leg may move 32 cm a
  frame instead of 20 (longer legs at 400 cm/s). Stricter: hammer in the body at most
  1%, forearms 3%, counted as in `rig/verify.py`. In Run the planted foot differs from
  the ground by up to 1.9 cm a frame, just under the limit of 2.
- No clip for building work: same owner decision as for the Dwarven Smith (T217).
- Known limits: no GetUp; not in Unreal yet (step 9).
- Step `animation` is left unmarked for the owner's approval.

## Review

Self-review by Claude; no independent reviewer ran.
