---
id: T203
title: Dwarf Crossbow in 3D, high detail and light models
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T203-dwarf-crossbow-3d
depends_on: [T198]
area: [art]
scope: [content/art/dwarves/dwarf-crossbow/**, art/models/dwarves/dwarf-crossbow/light/**, tasks/T198-dwarf-crossbow-views.md, tasks/T203-dwarf-crossbow-3d.md, PROGRESS.md]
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

- [ ] High detail body, hat, quiver and crossbow, checked from four sides.
- [ ] Light set of the same shape, at most 6,000 triangles together.
- [ ] `verify.py` passes; the light set looks the same at game size.
- [ ] Everything in the Hub as review.
