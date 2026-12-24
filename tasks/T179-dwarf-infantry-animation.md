---
id: T179
title: Animate the Dwarf Infantry after WBC2
status: review
implementer: claude
reviewer: claude
branch: claude/T179-dwarf-infantry-animation
depends_on: [T168, T172]
area: [art]
scope: [art/models/dwarves/dwarf-infantry/animation/**, content/art/dwarves/dwarf-infantry/**, reverse-engineering/notes/sprites.md, tasks/T168-dwarf-rig.md, tasks/T179-dwarf-infantry-animation.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch the five clips of the Dwarf Infantry in the Hub (animation/*) and approve or comment.
---

## Goal

Owner (2026-12-23): the rig is approved; animate as was done for the Runner,
with the movements of the WBC2 Dwarf Infantry. Remove the old test animations
from the Hub and keep a small set: idle, walk, attack.

## Requirements

1. Art step 8: idle, walk, attack and death on the shared skeleton, in place.
2. Same poses in the same order as the WBC2 sheets of ADIX.
3. Feet do not slide; axe, shield and body do not cut each other.
4. The old test animations leave the Hub.

## Implementer report

- Walk, Idle, Attack, IdleShield and Death; see
  `art/models/dwarves/dwarf-infantry/animation/README.md`.
- `verify.py` passes, the exported FBX included.
- Nine old slots removed (walk, attack, attack-t2, attack-tripo,
  attack-diagonal, attack-backhand, attack-leap, attack-shield-bash,
  attack-mix). The files are in the trash of the media folder.
- The timing is ours: the WBC2 frame duration was not found.
- In WBC2 the axe, shield and hat fly off in the death; ours stay on him.
- Comparison videos with the WBC2 sprites are only in the media folder.
- Not imported in Unreal yet (step 9).

## Review

Checked by the implementer only; no independent reviewer ran.
