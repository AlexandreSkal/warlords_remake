---
id: T196
title: Calm walk for the Dwarf Runner, head up
status: review
implementer: claude
reviewer: claude
branch: claude/T196-runner-walk
depends_on: [T191]
area: [art]
scope: [art/models/dwarves/dwarf-runner/**, art/pipeline/**, content/art/dwarves/dwarf-runner/**, unreal/units/dwarf-runner.json, unreal/WarlordsSpike/Source/**, tasks/**, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve animation/walk v003 of the Dwarf Runner in the Hub.
---

## Goal

Owner (2026-12-24): the fast run is approved. The walk is not: the neck is too
far down and stiff, and the movement is hurried. Slow it down and correct the head.

## Implementer report

- Cause: v002 was a captured angry run, and heads captured in 100STYLE lean 18 to
  45 degrees too far forward on our skeleton. The old clip leaned 37 to 41.
- v003 is a captured walk (100STYLE `Proud_FW`, shoulders of `SwingShoulders_FW`):
  28 frames a cycle instead of 14, about 80 cm/s instead of 244, head within 4 degrees
  of level. The clip is now called Walk. The arms hang 14 degrees further out, so
  the right hand no longer goes through the satchel.
- `captured.py` has two new options, `head` and `open`. The Infantry clips do not
  use them and came out identical (difference 0.0).
- `verify.py` checks the head; it failed on the old clip and passes on the new one.
- Limit: the walk is far from the 400 cm/s of the run. If the game ever slows him to
  about 180 cm/s, Unreal will play it at twice its speed. A third gait would solve it.

## Review

Checked by the implementer only; no independent reviewer ran.
