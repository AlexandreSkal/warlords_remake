---
id: T227
title: Dwarf Berserker in 3D, high detail and light models
status: in_progress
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
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-24): from the approved views, the
high detail models in Tripo (art step 5), then the light model inside the
unit standard (art step 6).

## Acceptance checks

- [ ] High detail body, helmet and blade, checked from four sides.
- [ ] Light set of the same shape, two blades, at most 6,000 triangles together.
- [ ] `verify.py` passes; the light set looks the same at game size.
- [ ] Everything in the Hub as review.
- [ ] Owner accepts them; then mark `tripo` and `light`.
