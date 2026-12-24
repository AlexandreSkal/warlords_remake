---
id: T165
title: Light game model of the new Dwarf Infantry (tier 1)
status: review
implementer: claude
reviewer: claude
branch: claude/T165-dwarf-light-model
depends_on: [T162]
area: [art]
scope: [art/models/dwarves/dwarf-infantry/light/**, content/art/dwarves/dwarf-infantry/**, tasks/T162-dwarf-high-models.md, tasks/T165-dwarf-light-model.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Review model/light v001 in the Hub.
---

## Goal

Owner (2026-12-23): make the light version. Tier 2 stays out for now.

## Requirements

1. Art step 6 (`light`): body, hat, axe and shield with the same shape, at
   most 6,000 triangles together (`content/art/unit-standard.json`).
2. The detail of the high models is baked into the textures.
3. The hat is open inside and has the colour of its concept.
4. Joining, one texture, rig and final sizes belong to step 7.

## Implementer report

- 5,940 triangles: body 4,830, hat 482, shield 348, axe 280. Tripo Smart Low
  Poly for the body, about 40 credits; the rest is built in Blender by script.
- `light/verify.py` passes. At 120 px high and light bodies look the same.
- Only 60 triangles are left under the limit. If tier 2 needs more, the
  fingers are the first place to save.
- The hat is only placed over the brows; its fit on the head is step 7.

## Review

Checked by the implementer only; no independent reviewer ran.
