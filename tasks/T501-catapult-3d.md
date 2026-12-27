---
id: T501
title: Catapult in 3D, high detail and light models
status: review
implementer: claude
reviewer: claude
branch: claude/T501-catapult-3d
depends_on: [T494]
area: [art]
scope: [content/art/dwarves/asca/**, art/models/dwarves/asca/light/**, tasks/T501-catapult-3d.md, tasks/T494-catapult-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve the high detail and light models of the Catapult in the Hub, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): from the approved views, the high detail models in Tripo (art step 5),
then the light model inside the unit standard (art step 6).

## Acceptance checks

- [x] High detail model of the seven parts.
- [x] Light set of the same shape, at most 6,000 triangles with four wheels.
- [x] `verify.py` passes; the light set looks the same at game size.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Change from the request: no model is from Tripo. The high detail is the exact Blender solid of the approved views,
  as for the Ballista (T311) and the Battering Ram (T404). Tripo's file server still answers 403 (one old export tried).
  Nothing was generated, no credit spent.
- Light set 5,956 triangles: chassis 1,454, arm 481, counterweight 811, sling 526, ball 144, winch 532, four wheels of 502.
  The stones are the ones of the high model, each reduced on its own.
- Known up close: wheels, ball, sling and rings slightly angular, the cord straight with its twist painted.
- Still open from T486: blue only on the two caps, or also a blue winding on the arm (VB01).
- Pivots and notes for step 7 in `art/models/dwarves/asca/light/README.md`. Not seen in Unreal.

## Review

Self-review by Claude, by eye beside the high model and with `verify.py`; no independent reviewer ran.
