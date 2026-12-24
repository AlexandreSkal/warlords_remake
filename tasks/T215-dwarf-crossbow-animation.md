---
id: T215
title: Animate the Dwarf Crossbow after WBC2
status: review
implementer: claude
reviewer: claude
branch: claude/T215-dwarf-crossbow-animation
depends_on: [T207]
area: [art]
scope: [art/models/dwarves/dwarf-crossbow/**, content/art/dwarves/dwarf-crossbow/**, tasks/T207-dwarf-crossbow-rig.md, tasks/T215-dwarf-crossbow-animation.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the six clips (VB01) in the Hub; start the next stage or ask for a new version
---

## Goal

Owner request from the Hub Flow (2026-12-24): art step 8, with the character of the
WBC2 movement and clips of units with the same skeleton reused when they fit.

## Requirements

1. Idle, two ways to move, attack and death on the shared skeleton, in place.
2. One way to move fits the balance speed 4 (200 cm/s).
3. Feet do not slide; the crossbow stays in the hands and out of the body.

## Acceptance checks

- [x] `animation/verify.py` passes on the blend and on the six exported FBX.
- [x] Compared with the WBC2 sheets `f`, `a` and `d` side by side.
- [x] Six clips in the Hub as review.

## Implementer report

- Walk, Jog, Idle, Attack, IdleInspect and Death, `animation/*` v001 (all VB01).
  Details in `art/models/dwarves/dwarf-crossbow/animation/README.md`.
- Walk and Jog reuse the captured motion of the Dwarf Infantry.
- `arm()` in `rig/poses.py` takes the shoulder as an option; `rig/verify.py` still passes.
- Differences from WBC2: aims with both hands; the crossbow does not fly off in death.
- Known limits: the string does not move; no GetUp clip. Not in Unreal yet (step 9).
- Step `animation` is left unmarked for the owner's approval.

## Review

Self-review by Claude; no independent reviewer ran.
