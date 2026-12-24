---
id: T172
title: Animate the Dwarf Runner after WBC2
status: review
implementer: claude
reviewer: claude
branch: claude/T172-dwarf-runner-animation
depends_on: [T168, T169]
area: [art]
scope: [art/models/dwarves/dwarf-runner/**, content/art/dwarves/dwarf-runner/**, reverse-engineering/notes/sprites.md, tasks/T169-dwarf-runner-rig.md, tasks/T172-dwarf-runner-animation.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch the five clips and rig/body v002 (closed fists) of the Dwarf Runner in the Hub.
---

## Goal

Owner (2026-12-23): approve the skeleton and go on to the animation; find how
this unit moves and attacks in WBC2 and replicate it.

## Requirements

1. Art step 8: idle, walk, attack and death on the shared skeleton, in place.
2. Same poses in the same order as the WBC2 sheets of ADSX.
3. Feet do not slide; satchel and rope stay on him.

## Implementer report

- Run, Attack, Idle, IdleStretch and Death; see
  `art/models/dwarves/dwarf-runner/animation/README.md`.
- The open hands were closed into fists in the mesh (rig/body v002).
- `rig/verify.py` and `animation/verify.py` pass, the exported FBX included.
  The checks found knees 20 cm in the ground in Death and limbs spinning 180
  degrees for one frame in three clips; both are fixed.
- The timing is ours: the WBC2 frame duration was not found.
- Comparison videos with the WBC2 sprites are only in the media folder.
- Not imported in Unreal yet (step 9).

## Review

Checked by the implementer only; no independent reviewer ran.
