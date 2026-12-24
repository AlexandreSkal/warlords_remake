---
id: T210
title: Dwarf Lord in 3D, high detail and light models
status: review
implementer: claude
reviewer: claude
branch: claude/T210-dwarf-lord-3d
depends_on: [T209]
area: [art]
scope: [content/art/dwarves/dwarf-lord/**, art/models/dwarves/dwarf-lord/light/**, tasks/T204-dwarf-lord-views.md, tasks/T209-dwarf-lord-poleaxe.md, tasks/T210-dwarf-lord-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the light model of the Dwarf Lord in the Hub (model/light) and go on to the rig, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-24): from the approved views, the
high detail models in Tripo (art step 5), then the light model inside the
unit standard (art step 6).

## Acceptance checks

- [x] High detail body, helm and poleaxe, checked from four sides.
- [x] Light set of the same shape, at most 6,000 triangles together.
- [x] `verify.py` passes; the light set looks the same at game size.
- [x] Everything in the Hub as review.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Three Tripo multiview runs, one take each, about 105 credits by the reference
  table (45 + 2 x 30). No Smart Low Poly run: the light body is reduced from the
  high model, as in T203.
- High detail: body 980k triangles, helm 497k, poleaxe 495k.
- Light set: body 5,000, helm 604, poleaxe 312 = 5,916 triangles. `verify.py`
  passes; the body has no open edges.
- Corrected against the pictures: blue stains on the mail skirt, wet face, blue
  of the horsehair.
- Helm and poleaxe are only placed; the fit, the grip and one texture belong to
  step 7. Steps `tripo` and `light` are left for the owner's approval.

## Review

Self-review by Claude; no independent reviewer ran.
