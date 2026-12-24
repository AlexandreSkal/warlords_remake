---
id: T162
title: High detail models of the Dwarf Infantry body, hat, axe and shield
status: review
implementer: claude
reviewer: claude
branch: claude/T162-dwarf-high-models
depends_on: [T154, T155]
area: [art]
scope: [content/art/dwarves/dwarf-infantry/**, tasks/T162-dwarf-high-models.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Review model/body, model/helmet, model/axe and model/shield (latest versions) and views/axe-t2 v002 in the Hub.
---

## Goal

Owner (2026-12-23): start the 3D of the new Dwarf Infantry with the body and,
in parallel, the hat, the tier-1 axe and the shield.

## Requirements

1. Art step 5 (`tripo`): one high detail model per piece from its approved
   four views. It is only the source of the detail, never in the game.
2. Each model has a sheet of its four sides next to the 3D file in the Hub.
3. Check each one against its views: side, back, shield curve and grip.
4. Tier 2, the light model, bake and rig are later steps.

## Implementer report

- Four Tripo multiview runs, about 135 credits by the reference table: body
  HD v3.5 (45), hat, axe and shield HD v3.1 (30 each). One take each.
- Body v005: 996k triangles. Hat v002 485k, axe v002 499k, shield v002 496k.
- Checked from four sides and close up: face, both hands, coat hem, hat
  inside, axe edge, shield curve and back.
- Hat is soft_fail: Tripo closed the inside almost to the brim. Hollow it in
  Blender before fitting it on the head. Its texture is redder than the
  concept (77/51/34 against 66/52/43); correct it in the bake.
- Shield depth is 14.4% of the height, not the 12% of the views.
- `views/axe-t2` v001 had left and right swapped; v002 fixes the names. Use
  v002 for the tier-2 model.

## Review

Checked by the implementer only; no independent reviewer ran. Step `tripo`
is not marked yet: it waits for the owner's answer.
