---
id: T318
title: Light Citadel, foundation and half-built stage from the approved high detail model
status: review
implementer: claude
reviewer: claude
branch: claude/T318-citadel-light-stages
depends_on: [T317]
area: [art]
scope: [art/models/dwarves/citadel/**, content/art/dwarves/citadel/**, PROGRESS.md, tasks/T317-citadel-closer-joints.md, tasks/T318-citadel-light-stages.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/light, model/stage-1 and model/stage-2 v004 (VA04) in the Hub and approve or leave a note
---

## Goal

Owner (2026-12-24, Hub button "make the 3D model"): the high detail model, the light one within the limits of
the standard, and stages 1 and 2 cut from the light one so that the walls line up, with scaffolding and crane.

The owner had approved `model/body` v006 (VA06) just before, so no new Tripo run: the light model comes from it.
The light model and stages in the Hub were still those of the old clay Citadel.

## Acceptance checks

- [x] `fortress/verify_light.py` passes: under 15,000 triangles, walls of the stages on those of the finished
  building, walls that end on a course of stones.
- [x] `model/body` v006 unchanged: `high_shape.py` still builds the same points, bit by bit.
- [x] One material, one picture set of 4096 px for the three models.
- [x] One crane, scaffolding, stock in rows, as in the approved stages.
- [ ] The owner approves.
