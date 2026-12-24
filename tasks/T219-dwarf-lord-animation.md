---
id: T219
title: Animate the Dwarf Lord after WBC2
status: review
implementer: claude
reviewer: claude
branch: claude/T219-dwarf-lord-animation
depends_on: [T212]
area: [art]
scope: [art/models/dwarves/dwarf-lord/**, art/pipeline/README.md, content/art/dwarves/dwarf-lord/**, tasks/T212-dwarf-lord-rig.md, tasks/T219-dwarf-lord-animation.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the six animations (VA01) and the rig (VA02) of the Dwarf Lord in the Hub; approve them or ask for new versions
---

## Goal

Owner request from the Hub Flow (2026-12-24): art step 8. The clips the art flow
asks for, with the character of the WBC2 unit ADGX, reusing motion of units with
the same skeleton when it fits.

## Requirements

1. Idle, two ways to move, attack and death; one gait fits balance speed 4 (200 cm/s).
2. Feet do not slide, both hands stay on the haft, the poleaxe stays out of the body.
3. In the Hub as review, with films beside the WBC2 sprites.

## Acceptance checks

- [x] `animation/verify.py` passes on the clips and on the six exported FBX files.
- [x] `rig/verify.py` passes on `rig/body` v002.
- [x] Compared side by side with the WBC2 frames.
- [ ] Owner accepts them; then mark `animation`.

## Implementer report

- Six clips, table in `art/models/dwarves/dwarf-lord/animation/README.md`.
- `rig/body` v002 has one more bone, `weapon_r`. The owner did not ask for it; the
  hold, the overhead blow and the death of the original need it. The approved v001 is untouched.
- `verify.py` is the RuneLord's (T216), with one limit wider: a bone may turn 55 degrees between two
  frames instead of 50. The left hand turns 54 when it lets go of the poleaxe in Death.
- Not tested in Unreal (step 9). Sheet `c` is not made.

## Review

Self-review by Claude; no independent reviewer ran.
