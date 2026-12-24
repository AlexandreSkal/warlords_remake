---
id: T173
title: Named options, building steps, and the Citadel concept, views and construction stages
status: review
implementer: claude
reviewer: claude
branch: claude/T173-citadel-concept-and-stages
depends_on: [T171]
area: [hub, art]
scope: [hub/**, content/art/building-standard.json, content/art/dwarves/citadel/**, content/AGENTS.md, art/concepts/dwarves/citadel/**, art/pipeline/README.md, AGENTS.md, PROGRESS.md, tasks/T171-dwarf-citadel-concept.md, tasks/T173-citadel-concept-and-stages.md]
validation: [unit, e2e, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Approve concept/character of the Citadel in the Hub and say if the construction stages are right; then the 3D starts.
---

## Goal

Owner (2026-12-23): chose option A, "Barro e Ferro", the closest to the
original; the measured size (14 m wide, level 5 about 43 % of the screen) is
fine. Options must have names (A Barro e Ferro, B Pedreira, C Fornalha Antiga),
also in the comparisons. Then views of the four sides, at least three
construction stages (start, after some time, finished) and a construction
animation, filling Views, Model and Animation of the pipeline.

## Requirements

1. A slot can have a title; every list, comparison and the genealogy shows it.
2. Buildings follow their own steps, without T-pose, gear or rig.
3. Art compare takes our own buildings.
4. Citadel: `concept/character`, `views/body`, `concept/stage-1` and `-2`,
   `views/stage-1` and `-2`, and a draft of `animation/construction`.

## Acceptance checks

- [x] Tests failed before the change and pass after it.
- [x] The pictures are in the main Hub, in review, with honest verdicts.
- [ ] Owner approves the concept.

## Implementer report

- Hub part merged first (143d20b): option names, building steps, Art compare.
- Citadel pictures, all v001 and in review: `views/body`, `concept/stage-1`
  (Fundação), `concept/stage-2` (Meia obra), `views/stage-1`, `views/stage-2`,
  and the draft `animation/construction` (plain blocks, 11 s, from
  `scale/construction.py`).
- Known flaws, also in the verdicts: stage 2 walls are too high (near 85 %),
  its back view repeats loose stock, its side view does not match the front in
  small details. The right side is always the mirrored left.
- Plan for the 3D: stages 1 and 2 are cut from the light model of the finished
  building plus one shared scaffolding, so the walls line up; the animation
  follows the build progress.
- No independent reviewer ran. No 3D before the owner approves the concept.
