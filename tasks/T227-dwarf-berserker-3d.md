---
id: T227
title: Dwarf Berserker in 3D, high detail and light models
status: review
implementer: claude
reviewer: claude
branch: claude/T227-dwarf-berserker-3d
depends_on: [T222]
area: [art]
scope: [content/art/dwarves/dwarf-berserker/**, art/models/dwarves/dwarf-berserker/light/**, art/pipeline/README.md, tasks/T222-dwarf-berserker-views.md, tasks/T227-dwarf-berserker-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the light Dwarf Berserker (model/light VA01) in the Hub and go on to join and rig, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-24): from the approved views, the
high detail models in Tripo (art step 5), then the light model inside the
unit standard (art step 6).

## Acceptance checks

- [x] High detail body, helmet and blade, checked from four sides.
- [x] Light set of the same shape, two blades, at most 6,000 triangles together.
- [x] `verify.py` passes; the light set looks the same at game size.
- [x] Everything in the Hub as review.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Tripo: three multiview runs, one take each, about 105 credits by the reference
  table (45 + 30 + 30). The body is reduced from the high model by script.
- High detail: body 994k triangles, helmet 499k, blade 499k.
- Light set: body 5,040, helmet 410, two blades of 244 = 5,938 triangles;
  `verify.py` passes; the body has no open edges, one edge has more than two faces.
- Ours: no head in the light body, the closed helmet hides it; the blade is 1.45
  times thicker front to back than in its views, or the forearm does not fit.
- Known: up close fists, rivets and spikes are angular, and the muddy part of the
  cloth has faint blotches. Neither shows at game size.
- Grip, join, one texture and rig belong to step 7; sizes and weights in
  `art/models/dwarves/dwarf-berserker/light/README.md`.

## Review

Self-review by Claude; no independent reviewer ran.
