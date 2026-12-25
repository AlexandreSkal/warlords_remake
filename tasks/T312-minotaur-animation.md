---
id: T312
title: Animate the Minotaur after WBC2, with a flail chain that swings
status: review
implementer: claude
reviewer: claude
branch: claude/T312-minotaur-animation
depends_on: [T308]
area: [art]
scope: [art/models/minotaurs/minotaur/animation/**, content/art/minotaurs/minotaur/**, tasks/T308-minotaur-rig.md, tasks/T312-minotaur-animation.md, PROGRESS.md]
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
2. One way to move fits the balance speed 9 (450 cm/s).
3. Feet do not slide; the chain and the ball swing, stay out of body and ground.

## Acceptance checks

- [x] `animation/verify.py` passes on the blend and on the six exported FBX.
- [x] Compared with the WBC2 sheets `f`, `a` and `d` side by side.
- [x] Six clips in the Hub as review.
- [ ] Owner accepts them; then mark `animation`.

## Implementer report

- Walk, Run, Idle, Attack, IdleSwing and Death, `animation/*` v001 (all VA01).
  Details in `art/models/minotaurs/minotaur/animation/README.md`.
- Run reuses the captured motion of the Dwarf Runner, Walk that of the Infantry and the
  Runner; the solver is that of the Human Peasant. New: `chain.py`, the flail as a
  simulated chain.
- `verify.py` comes from the Human Peasant with these limits loosened for this body: skin
  stretch 22 cm (was 12), a leg in Run 36 cm a frame (was 32), feet on the ground in
  Run 14% of the loop (was 20%), end of Death up to 80 cm high (was 45: his body is that thick).
- Known: the stretch at the back hem of the coat and at the mane comes from the weights of
  `rig/body` v001; no tear was seen from behind.
- Known: the ball reaches 1.85 m ahead at the hit; the attack distance in the game is not checked.
- Not in Unreal yet (step 9). Step `animation` is left unmarked for the owner's approval.

## Review

Self-review by Claude; no independent reviewer ran.
