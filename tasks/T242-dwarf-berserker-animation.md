---
id: T242
title: Animate the Dwarf Berserker after WBC2
status: review
implementer: claude
reviewer: claude
branch: claude/T242-dwarf-berserker-animation
depends_on: [T228]
area: [art]
scope: [art/models/dwarves/dwarf-berserker/animation/**, content/art/dwarves/dwarf-berserker/**, tasks/T228-dwarf-berserker-rig.md, tasks/T242-dwarf-berserker-animation.md, PROGRESS.md]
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
2. One way to move fits the balance speed 2 (100 cm/s).
3. Feet do not slide; the blades stay out of the body, hands straight with the forearms.

## Acceptance checks

- [x] `animation/verify.py` passes on the blend and on the six exported FBX.
- [x] Compared with the WBC2 sheets `f`, `a` and `d` side by side, and with `w` by eye.
- [x] Six clips in the Hub as review.
- [ ] Owner accepts them; then mark `animation`.

## Implementer report

- Walk, Jog, Idle, Attack, IdleClash and Death, `animation/*` v001 (all VA01).
  Details in `art/models/dwarves/dwarf-berserker/animation/README.md`.
- Walk and Jog reuse the captured motion of the Dwarf Infantry; arms and bend are keyed.
- `verify.py` comes from the Dwarven Smith with its limits; shoulder plates and hanging
  cloth are left out of the blade and ground checks.
- Known limits: the attack takes 1.8 s, over the 1.0 to 1.4 s of the pipeline, because
  WBC2 has three cuts in it. No GetUp. Not in Unreal yet (step 9).
- Step `animation` is left unmarked for the owner's approval.

## Review

Self-review by Claude; no independent reviewer ran.
