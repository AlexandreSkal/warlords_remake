---
id: T539
title: Titan (Dwarf), fourth light model with detailed shoulder pads and a wider throne
status: review
implementer: claude
reviewer: claude
branch: claude/T539-titan-pauldrons
depends_on: [T528]
area: [art]
scope: [content/art/dwarves/atdx/**, art/models/dwarves/atdx/light/**, tasks/T528-titan-hammer-arm.md, tasks/T539-titan-pauldrons.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Accept the light model of the Titan (model/light VA04) in the Hub, and choose its size (the bearers at 1.40 m or the group at 5.6 m).
---

## Goal

Owner request from the Hub (2026-12-27), a new `model/light` from v003: "Faca as ombreiras do titan mais detalhadas. Se
precisar aumentar a largura do trono pode para os bracos terem especo melhor". Nothing else changes.

## Acceptance checks

- [x] The shoulder pads read as leather armour, not as bare skin, close up and at game size.
- [x] The arms and pads have room between the arms of the throne; discs, rivets and horns keep their shape.
- [x] Pose of the arms and the hammer as in v003; the hammer cuts neither throne nor helmet.
- [x] At most 6,000 triangles; `verify.py` passes; `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts it.

## Implementer report

- New piece `pads` (`make_pads.py`, 296 triangles the pair): cap of tan hide in six sewn panels, steel plate with a gold head on
  top, dark hem with gold rivets and a steel edge, over a second layer of dark leather with worked chevrons. This is more than
  the approved concept shows (smooth domes with a hem); colours still go from tan to dark brown.
- The king is 900 triangles (was 1,200): what pads and helmet hide was removed. What is left of the old domes is darker leather.
- Throne 34 cm wider (1.32 to 1.66 m); poles and bearers moved out with it. The approved views and `model/throne` keep the old width.
- Not seen in Unreal.

## Review

Self-review by Claude, by eye against v003 and the concept, with `verify.py` and a mesh overlap check; no independent reviewer ran.
