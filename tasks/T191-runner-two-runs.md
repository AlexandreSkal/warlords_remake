---
id: T191
title: Two runs for the Dwarf Runner, one at his balance speed
status: review
implementer: claude
reviewer: claude
branch: claude/T191-runner-two-runs
depends_on: [T172, T177, T189]
area: [art]
scope: [art/models/dwarves/**, art/pipeline/**, content/art/**, hub/test/**, unreal/units/**, unreal/scripts/ue/gpu_units.py, tasks/**, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve animation/walk v002 and animation/sprint v001 of the Dwarf Runner in the Hub.
---

## Goal

Owner (2026-12-23): make the two runs of the Runner. The speed rule (T189)
flagged him: one clip of 237 cm/s for the 400 he needs.

## Implementer report

- Sprint: Quaternius `Jog_Fwd_Loop`, 20 frames, 400 cm/s. Run: 100STYLE
  `Angry_FR` with the shoulders of `SwingShoulders_FR`, 14 frames; it replaces
  the run keyed after WBC2, which stays in the Hub as `walk` v001.
- The captured-motion code of the Infantry moved to
  `art/pipeline/tools/captured.py`; the Infantry clips came out identical.
- `gpu_units.py` measures the ground speed at the ball of the foot, because
  the ankle turns over it in a run: Run 244, Sprint 411, Infantry 80 and 208.
- `verify.py` passes for all seven clips. In a sprint a foot stands for only 3
  of 20 steps, so the check asks for 15%, and legs may move 30 cm a frame.
- In the game 20 of 20 Runners move at 400 cm/s. The Hub test no longer has
  an exception: every unit is inside the standard.

## Review

Checked by the implementer only; no independent reviewer ran.
