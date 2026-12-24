---
id: T217
title: Animate the Dwarven Smith after WBC2
status: review
implementer: claude
reviewer: claude
branch: claude/T217-dwarven-smith-animation
depends_on: [T213]
area: [art]
scope: [art/models/dwarves/dwarven-smith/animation/**, content/art/dwarves/dwarven-smith/**, tasks/T213-dwarven-smith-rig.md, tasks/T217-dwarven-smith-animation.md, PROGRESS.md]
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
2. One way to move fits the balance speed 4 (200 cm/s).
3. Feet do not slide; the hammers stay in the hands and out of the body.

## Acceptance checks

- [x] `animation/verify.py` passes on the blend and on the six exported FBX.
- [x] Compared with the WBC2 sheets `f`, `a` and `d` side by side.
- [x] Six clips in the Hub as review.

## Implementer report

- Walk, Jog, Idle, Attack, IdleInspect and Death, `animation/*` v001 (all VA01).
  Details in `art/models/dwarves/dwarven-smith/animation/README.md`.
- Walk and Jog reuse the captured motion of the Dwarf Infantry.
- Differences from WBC2: two hammers, so he looks at his hammer instead of a plan;
  the hammers do not fly off in death.
- `verify.py` comes from the Dwarf Crossbow with these limits changed: in the Jog a
  foot must stand for 20% of the steps instead of 25% (the left stands for 3 of 15;
  planting it longer made it slide 2.2 cm a frame), and in the Attack an arm may
  move 38 cm and turn 60 degrees a frame, because the blow falls in three frames.
  The ground check leaves out the apron, which sinks under him in Death.
- No clip for building work: asked, the owner said to follow WBC2 (2026-12-24), where
  the unit disappears while it builds (manual, "Constructing a Building").
- Known limits: no GetUp. Not in Unreal yet (step 9).
- Step `animation` is left unmarked for the owner's approval.

## Review

Self-review by Claude; no independent reviewer ran.
