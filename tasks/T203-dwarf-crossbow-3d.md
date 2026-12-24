---
id: T203
title: Dwarf Crossbow in 3D, high detail and light models
status: review
implementer: claude
reviewer: claude
branch: claude/T203-dwarf-crossbow-3d
depends_on: [T198]
area: [art]
scope: [content/art/dwarves/dwarf-crossbow/**, art/models/dwarves/dwarf-crossbow/light/**, art/pipeline/README.md, tasks/T198-dwarf-crossbow-views.md, tasks/T203-dwarf-crossbow-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/light and the four high detail models (VB01) in the Hub; start the next stage or ask for a new version
---

## Goal

Owner request from the Hub Flow (2026-12-24): from the approved views, the
high detail models in Tripo (art step 5), then the light model inside the
unit standard (art step 6).

## Acceptance checks

- [x] High detail body, hat, quiver and crossbow, checked from four sides.
- [x] Light set of the same shape, at most 6,000 triangles together.
- [x] `verify.py` passes; the light set looks the same at game size.
- [x] Everything in the Hub as review.

## Implementer report

- Tripo: four multiview runs, one take each, and one Smart Low Poly run for the
  body, about 175 credits by the reference table (45 + 3 x 30 + 40).
- The Smart Low Poly body was rejected: 5,492 triangles, 307 open edges, slipped
  textures on knife and shirt. The light body is reduced from the high model.
- Light set: body 4,699, hat 462, quiver 370, crossbow 324 = 5,855 triangles.
  `verify.py` passes. The body has no open edges; three edges join more than
  two faces, to look at in step 7.
- Corrected against the pictures: hat less blue, wool lighter, no shiny forehead,
  middle of the quiver filled with bolts.
- Hat, quiver and crossbow are only placed; the fit, the grip and one texture
  belong to step 7. Steps `tripo` and `light` are left for the owner's approval.

## Review

Self-review by Claude; no independent reviewer ran.
