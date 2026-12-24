---
id: T166
title: Light game model of the Dwarf Runner
status: review
implementer: claude
reviewer: claude
branch: claude/T166-dwarf-runner-light-model
depends_on: [T164, T165]
area: [art]
scope: [art/models/dwarves/dwarf-runner/light/**, art/models/dwarves/dwarf-infantry/light/verify.py, content/art/dwarves/dwarf-runner/**, tasks/T164-dwarf-runner-high-models.md, tasks/T166-dwarf-runner-light-model.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Review model/light v001 of the Dwarf Runner in the Hub.
---

## Goal

Owner (2026-12-23): the high models are approved, make the light version.

## Requirements

1. Art step 6 (`light`): body, satchel and rope with the same shape, at most
   6,000 triangles together (`content/art/unit-standard.json`).
2. The detail of the high models is baked into the textures.
3. The defects noted in T164 are corrected: shirt blue, eyebrow, neck.
4. Joining, one texture, rig and the fit on the belt belong to step 7.

## Implementer report

- 5,477 triangles: body 4,637, rope 464, satchel 376. One Tripo Smart Low
  Poly run for the body, about 40 credits; the rest is built by script.
- `verify.py` passes; it now takes the piece names as arguments.
- At game size the light and high bodies look the same
  (`light-game-size.png`: high, light, light with gear, light Infantry).

## Review

Checked by the implementer only; no independent reviewer ran.
