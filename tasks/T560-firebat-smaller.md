---
id: T560
title: A smaller Firebat in the Unreal game
status: review
implementer: claude
reviewer: claude
branch: claude/T560-firebat-smaller
depends_on: [T546]
area: [art]
scope: [unreal/units/firebat.json, unreal/scripts/blender/export_light_unit.py, unreal/NOTES.md, content/art/dwarves/aafb/**, content/art/unreal-units.json, art/models/dwarves/aafb/animation/README.md, tasks/T560-firebat-smaller.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled v005 (VA05) of the Firebat in the Hub and say whether the size is right.
---

## Goal

Owner, from the Hub (2026-12-27), about VA03: "faca os morcegos menor". In chat, about VA04 (0.65, span 1.87 m): "menor ainda uns 10%".

## Acceptance checks

- [x] Smaller in the match: 0.585, span 1.69 m instead of 2.88; the Eagle has 2.60
- [x] Same height of flight, speed and frame of the blow; body for clicks and room made smaller with it (radius 36, was 60)
- [x] Inside the standard, audit without a warning
- [x] Selected by a click and sent by a click to attack, in a match
- [x] Pictures and a film of a match in the Hub, in review
- [x] Imported (assets copied from the worktree) and tested in the primary checkout
- [ ] Owner approves `model/assembled` v005; then mark `audit`

## Implementer report

- `size` in the unit's file, read by `export_light_unit.py`; only for fliers. Rig, clips and the approved art are not touched.
- The first import showed the old size: the export had written its FBX under a wrong name. Fixed and measured again in Unreal.
- WBC2 draws the Firebat about as wide as its Eagle; smaller is the owner's choice.
- Not filmed: the death, whose clip is the same. Still no fire, that is the VFX track.

## Validation results

Unreal mesh 168.8 cm wide (VA04 187.5) (was 288.5), 5,026 triangles, 288 points far away, 18 bones. In the worktree: `Warlords.Game.Combat`
passes, 344 of 344 Hub tests.

In the primary checkout after the merge of VA04: built, 185 of 185 `Warlords.Game`, 344 of 344 Hub tests, a Firebat selected by a click in a match.
After the merge of VA05: the same 185 and 344 pass. The click in a match and the audit of VA05 ran only in the worktree, with the same
assets byte for byte, because the owner's game was open; its row in `unreal-units.json` did not change.

## Review

Self-review by Claude; no independent reviewer ran.
