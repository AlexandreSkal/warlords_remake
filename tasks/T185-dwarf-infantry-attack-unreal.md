---
id: T185
title: Dwarf Infantry natural attack, and the unit in Unreal
status: review
implementer: claude
reviewer: claude
branch: claude/T185-dwarf-infantry-attack-unreal
depends_on: [T177, T180, T182]
area: [art]
scope: [art/models/dwarves/dwarf-infantry/animation/**, art/pipeline/mocap/**, art/pipeline/tools/mocap.py, content/art/**, unreal/units/dwarf-infantry.json, unreal/scripts/**, unreal/NOTES.md, tasks/**, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Open L_TerrainLook in Unreal, press Play, move the Dwarf Infantry and try keys 1 and 2. Approve or comment, and decide the walking speed.
---

## Goal

Owner (2026-12-23): the attack is a bit stiff, make the movement more natural,
and go ahead and generate the unit in Unreal.

## Requirements

1. Attack with natural body movement, gear in hand, feet planted in the blow.
2. Art step 9: import, far versions, drawn on the GPU, inside the standard.

## Implementer report

- Attack v002: body and axe arm from Quaternius `OverhandThrow`, wrist and
  shield arm keyed. Hit on frame 19 of 38.
- GetUp v001 from `LayToIdle`: Unreal's test key 2 needs it.
- `verify.py` passes for all six clips, the FBX included.
- Unreal: 5,784 / 2,601 / 1,041 / 317 triangles, 550 far vertices (limit 600).
  Placed beside the Runners in L_TerrainLook. `check_light_unit.py` and
  `check_test_keys.py` pass for it, and the keys still pass for the Runner.
- The Walk clip covers 77 cm/s and the unit moves at 200 (balance speed 4), so
  its legs move 2.6 times faster than in the Hub film. Not changed here.
- The old sources of T134 were moved to
  `SourceArt/DwarfInfantry-old-T134` (not in git).

## Review

Checked by the implementer only; no independent reviewer ran.
