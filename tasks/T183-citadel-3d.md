---
id: T183
title: Dwarf Citadel level 1 in 3D, with its construction stages and animation
status: review
implementer: claude
reviewer: claude
branch: claude/T183-citadel-3d
depends_on: [T173]
area: [art]
scope: [art/models/dwarves/citadel/**, art/concepts/dwarves/citadel/**, content/art/dwarves/citadel/**, PROGRESS.md, AGENTS.md, tasks/T183-citadel-3d.md, tasks/T173-citadel-concept-and-stages.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the light model, the two stages and the construction film in the Hub; approve or say what to change.
---

## Goal

Owner (2026-12-23), after approving the concept, sides and stages: "pode
refazer os lados dos estágios e começar o 3D".

## Requirements

1. High detail model from the approved four sides.
2. Light finished model within the building limits, bricks kept.
3. Stages 1 and 2 cut from the same walls, orderly site, one medieval crane.
4. Construction animation from empty ground to finished.

## Acceptance checks

- [x] `art/models/dwarves/citadel/verify.py` passes.
- [x] Models, stages and film are in the Hub with honest verdicts.
- [ ] Owner approves.

Not in this task: Unreal (step 8), banners and barrels, work clips for dwarves.

## Implementer report

- `model/body`, `model/light`, `model/stage-1`, `model/stage-2` v001 and
  `animation/construction` v003, all in review. How it is made and the counts:
  `art/models/dwarves/citadel/README.md`.
- `verify.py`: all checks pass (width, height of each stage, nothing of the
  site left at the end, no brick laid on air, one crane per stage).
- Tripo: one run, HD v3.5 multiview with 4K picture (reference price 30 + 20 +
  5 credits; the account's real charge was not checked).
- Known flaws: domes fly without the crane; no work clips for the dwarves; the
  body stands out more to the front than in the concept picture; two brick
  seams beside the gate tower.
- No independent reviewer ran. Unreal is step 8, after the owner approves.
