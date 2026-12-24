---
id: T245
title: Citadel levels 3 and 4 told apart
status: review
implementer: claude
reviewer: claude
branch: claude/T245-citadel-levels-3-4
depends_on: [T236]
area: [art]
scope: [art/concepts/dwarves/citadel/fortress/**, content/art/dwarves/citadel/**, PROGRESS.md, tasks/T236-citadel-fortress.md, tasks/T245-citadel-levels-3-4.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the five levels in blocks, VA02 of concept/levels, and approve or leave a note
---

## Goal

Owner (2026-12-24, Hub button on `concept/levels` v001): levels 1 and 2 are fine,
3 and 4 are too alike, 5 is fine but should follow if 3 and 4 change.

## Level plan (replaces the one in T236)

| Level | Outline | What changes |
|---|---|---|
| 1, 2 | as v001 | nothing |
| 3 | wide and low | wide side towers below the keep's roof, back tower, crown of eight iron posts with balls; wall, gate and open ways as in level 2 |
| 4 | tall, great domes | great dome over the whole keep, side towers above its roof, outer, back and gate towers higher, front ways closed as walls, higher wall |
| 5 | central tower | base of level 4, the dome lifted on a tall drum with a spire, highest wall |

## Acceptance checks

- [x] Levels 1 and 2 keep their shapes; the footprint is the same in all five.
- [x] Levels 3 and 4 differ in outline at game distance.
- [x] Level 5 grows from the new level 4 and fits the picture.
- [x] v002 in the Hub, in review, based on v001.
- [ ] The owner approves.

## Implementer report

`levels.py` changed; new `sheet.sh` renders the five and makes the sheet, with
readable labels (those of v001 were empty boxes). The camera moved out from 50 to
57 m of ground, for all levels, to fit level 5. No independent reviewer ran.

## Review

Waits for the owner.
