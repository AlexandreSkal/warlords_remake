---
id: T173
title: Named options, building steps, and the Citadel concept, views and construction stages
status: done
implementer: claude
reviewer: claude
branch: claude/T173-citadel-concept-and-stages
depends_on: [T171]
area: [hub, art]
scope: [hub/**, content/art/building-standard.json, content/art/dwarves/citadel/**, content/AGENTS.md, art/concepts/dwarves/citadel/**, art/pipeline/README.md, AGENTS.md, PROGRESS.md, tasks/T171-dwarf-citadel-concept.md, tasks/T173-citadel-concept-and-stages.md]
validation: [unit, e2e, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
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
- [x] Owner approves the concept.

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

## Owner review 1 (2026-12-23): stages refused

The base concept is good, but the views of the finished base and the stages
lost the brick detail; keep it. The half-built walls ended in a clay texture:
must be bricks. Foundation and half-built need a more organised site, not
chaotic: scaffolding, always one medieval crane, realistic work going on.

Cause: `concept/character` v001 had smoothed the worked wall of option A, and
everything made from it inherited that.

Answer, all v002 and in review: `concept/character` (option A with real brick
courses), `views/body`, `concept/stage-1`, `concept/stage-2` and the draft
`animation/construction`. `construction.py` got the crane, straight stock rows
and walls at two thirds in stage 2. `views/stage-1` and `views/stage-2` are
still the refused v001: they are redrawn once the stage concepts are approved.

## Owner review 2 (2026-12-23): approved

"aprovei tudo, pode refazer os lados dos estágios e começar o 3D". The Hub had
no record of the clicks, so `concept/character`, `views/body`,
`concept/stage-1` and `concept/stage-2` v002 were marked approved from these
words. `views/stage-1` and `views/stage-2` v002 are redrawn in brick. The 3D is
T183.
