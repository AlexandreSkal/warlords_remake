---
id: T210
title: Dwarf Lord in 3D, high detail and light models
status: in_progress
implementer: claude
reviewer: claude
branch: claude/T210-dwarf-lord-3d
depends_on: [T209]
area: [art]
scope: [content/art/dwarves/dwarf-lord/**, art/models/dwarves/dwarf-lord/light/**, tasks/T204-dwarf-lord-views.md, tasks/T209-dwarf-lord-poleaxe.md, tasks/T210-dwarf-lord-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: none
owner_action: none
---

## Goal

Owner request from the Hub Flow (2026-12-24): from the approved views, the
high detail models in Tripo (art step 5), then the light model inside the
unit standard (art step 6).

## Acceptance checks

- [ ] High detail body, helm and poleaxe, checked from four sides.
- [ ] Light set of the same shape, at most 6,000 triangles together.
- [ ] `verify.py` passes; the light set looks the same at game size.
- [ ] Everything in the Hub as review.
- [ ] Owner accepts them; then mark `tripo` and `light`.
